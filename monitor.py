"""Opt-in local, in-memory Gmail monitoring. Generates review items, never sends mail."""
import threading, time, re
from datetime import datetime, timezone
import gmail_integration as gmail
import business

CATEGORIES = ['Sales','Delivery','Technical support','Complaint','Billing','Other']
PRIORITIES = ['Low','Medium','High']
MAX_ITEMS = 200

def now(): return datetime.now(timezone.utc).isoformat()

class Monitor:
    def __init__(self, analyse, interval=60):
        self.analyse = analyse; self.interval = interval
        self.lock = threading.RLock(); self.wake = threading.Event()
        self.running = False; self.generation = 0; self.account = None
        self.model = 'llama3.2:3b'; self.label = 'InboxPilot'; self.since = 0
        self.rows = {}; self.last_scan = None; self.error = ''; self.processing = False
    def snapshot(self):
        with self.lock:
            cfg=business.load()
            return {'running':self.running,'processing':self.processing,'account':self.account,'label':self.label,'model':self.model,'last_scan':self.last_scan,'error':self.error,'rows':[business.enrich(r,cfg) for r in reversed(list(self.rows.values()))], 'interval':self.interval,'limit':MAX_ITEMS}
    def reset(self):
        with self.lock:
            self.running=False; self.generation+=1; self.rows.clear(); self.account=None; self.last_scan=None; self.error=''; self.processing=False; self.wake.set()
    def start(self, data):
        label=data.get('label','InboxPilot'); model=data.get('model','llama3.2:3b')
        if not isinstance(label,str) or not label.strip() or len(label)>100: raise ValueError('Enter an existing Gmail label.')
        if not isinstance(model,str) or not re.fullmatch(r'[\w.:-]{1,100}(?:/[\w.:-]{1,100})?',model): raise ValueError('Enter a valid local model name.')
        with self.lock:
            if self.running: raise ValueError('Monitoring is already running. Pause it to change settings.')
            if self.processing: raise ValueError('Previous scan is stopping. Try again when idle.')
        with gmail._lock:
            status=gmail.status()
            if not status['connected']: raise ValueError('Connect Gmail before enabling monitoring.')
            account=status['account']; labels=gmail.require_service().labels().list(userId='me').execute().get('labels',[])
            label_id=next((l['id'] for l in labels if l['name']==label.strip() and l.get('type')=='user'),None)
            if not label_id: raise ValueError('Create the named custom label in Gmail first, then apply it to customer enquiries.')
        with self.lock:
            if self.running or self.processing: raise ValueError('Monitoring is already running or stopping.')
            if account!=self.account: self.rows.clear()
            # A new explicit start chooses the scan window; previously processed IDs are retained for this session.
            self.account=account; self.label=label.strip(); self.model=model
            self.since=int(time.time())-(86400 if data.get('include_recent') is True else 1)
            self.generation+=1; generation=self.generation; self.running=True; self.error=''; self.processing=True
            self.wake.clear()
            threading.Thread(target=self.loop,args=(generation,account,label_id,model,self.since),daemon=True).start()
        return self.snapshot()
    def pause(self):
        with self.lock:
            self.running=False; self.generation+=1; self.wake.set()
        return self.snapshot()
    def valid(self,generation):
        with self.lock: return self.running and self.generation==generation
    def loop(self,generation,account,label_id,model,since):
        try:
            while self.valid(generation):
                with self.lock: self.processing=True
                try: self.scan(generation,account,label_id,model,since)
                except Exception as e:
                    with self.lock:
                        if self.generation==generation: self.error=str(e) if isinstance(e,ValueError) else 'Scan failed. Check Gmail and Ollama, or pause and reconnect.'
                with self.lock:
                    if self.generation==generation: self.processing=False; self.last_scan=now()
                if not self.valid(generation): break
                self.wake.wait(self.interval); self.wake.clear()
        finally:
            with self.lock:
                # No new thread starts while processing is true, except a reset (disconnect).
                if self.generation==generation or not self.running: self.processing=False
    def scan(self,generation,account,label_id,model,since):
        # Google client is shared across routes. Hold its lock only during Gmail API calls, not LLM inference.
        with gmail._lock:
            if gmail.status()['account']!=account: raise ValueError('Gmail account changed; restart monitoring.')
            api=gmail.require_service(); ids=[]; token=None
            while True:
                args={'userId':'me','labelIds':[label_id,'INBOX'],'q':'after:'+str(since),'maxResults':100}
                if token: args['pageToken']=token
                result=api.messages().list(**args).execute(); ids.extend(x['id'] for x in result.get('messages',[])); token=result.get('nextPageToken')
                if not token or len(ids)>=500: break
        with self.lock:
            if not self.valid(generation): return
            self.error='Scan limited to the latest 500 matching messages.' if token else ''
        for mid in reversed(ids):
            if not self.valid(generation): return
            with self.lock:
                if mid in self.rows: continue
                if len(self.rows)>=MAX_ITEMS:
                    self.error='Session queue limit reached. Export or save reviewed drafts, then clear the session.'; self.running=False; return
            row={'id':mid,'created':now(),'state':'Error','category':'Other','priority':'Low','summary':'','reply':'','seconds':0,'safety_flag':False,'subject':'(Unavailable)','from':'','body':'','to':None,'truncated':False}
            try:
                with gmail._lock:
                    if gmail.status()['account']!=account or not self.valid(generation): return
                    record=gmail.get_record(mid); msg=gmail.decode_raw(record['raw']); view=gmail.message_view(record)
                row.update(view)
                sender=(view.get('to') or '').lower()
                automated=(str(msg.get('Auto-Submitted','no')).lower()!='no' or bool(msg.get('List-Id')) or str(msg.get('Precedence','')).lower() in ('bulk','list','junk') or bool(re.search(r'(^|[._-])(?:no[._-]?reply|mailer-daemon|postmaster)(@|[._-])',sender)) or sender==account.lower())
                if automated or not view['body'] or not view['to']:
                    row.update(state='Skipped',summary='Automated, self-sent, or missing readable text/reply address. Review manually in Gmail.')
                else:
                    result=self.analyse(view['subject'][:200],view['body'],model); row.update(result)
                    if result.get('customer_enquiry',True) or result.get('safety_flag'):
                        row['state']='Needs review'
                    else:
                        row.update(state='Skipped',reply='',summary=result.get('summary','Not identified as a customer enquiry.'))
            except Exception:
                row.update(state='Error',summary='Analysis failed. Check Ollama or Gmail, then retry this message.')
            with self.lock:
                if not self.valid(generation): return
                self.rows[mid]=row
    def edit(self,data):
        mid=data.get('id'); fields={k:data.get(k) for k in ('category','priority','summary','reply')}
        if fields['category'] not in CATEGORIES or fields['priority'] not in PRIORITIES or not isinstance(fields['summary'],str) or len(fields['summary'])>3000 or not isinstance(fields['reply'],str) or len(fields['reply'])>15000: raise ValueError('Invalid review fields.')
        with self.lock:
            if mid not in self.rows: raise ValueError('Message is no longer in the queue.')
            row=self.rows[mid]
            if row.get('state')=='Removed': raise ValueError('Restore the enquiry before editing it.')
            row.update(fields)
            if row.get('safety_flag'): row['priority']='High'
            if row.get('state')!='Draft saved': row['state']='Needs review'
            else: row['state']='Needs review' # edits invalidate the earlier approval
            return dict(row)
    def draft(self,data):
        if data.get('approved') is not True: raise ValueError('Review and approve the reply first.')
        row=self.edit(data)
        if not row.get('to'): raise ValueError('No safe reply address. Reply manually in Gmail.')
        if row.get('truncated') and data.get('full_read') is not True: raise ValueError('Read the complete original in Gmail first.')
        with gmail._lock:
            with self.lock:
                if self.account!=gmail.status()['account'] or row['id'] not in self.rows: raise ValueError('Account changed; reconnect and review again.')
            result=gmail.save_draft(row['id'],row['reply'],row['to'],True)
        with self.lock:
            if row['id'] in self.rows: self.rows[row['id']]['state']='Draft saved'
        return result
    def dispatch(self,action,data):
        if action=='status': return self.snapshot()
        if action=='start': return self.start(data)
        if action=='pause': return self.pause()
        if action=='edit': return self.edit(data)
        if action=='draft': return self.draft(data)
        if action in ('remove','restore'):
            with self.lock:
                row=self.rows.get(data.get('id'))
                if row is None: raise ValueError('Message is no longer in the queue.')
                if action=='remove':
                    if row.get('state')!='Removed':
                        row['previous_state']=row['state']
                        row['state']='Removed'
                elif row.get('state')=='Removed':
                    row['state']=row.pop('previous_state','Needs review')
                return self.snapshot()
        if action=='retry':
            with self.lock:
                if self.rows.get(data.get('id'),{}).get('state')!='Error': raise ValueError('Only failed messages can be retried.')
                del self.rows[data['id']]; self.wake.set(); return self.snapshot()
        if action=='clear':
            if self.running or self.processing: raise ValueError('Pause monitoring first.')
            self.reset(); return self.snapshot()
        raise ValueError('Unknown monitoring operation.')
