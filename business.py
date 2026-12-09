"""Private, local business profile and deterministic queue insights."""
import json, os, threading, re
from pathlib import Path
from datetime import datetime, timezone, timedelta
PATH=Path(__file__).resolve().parent/'business_settings.json'
LOCK=threading.RLock()
DEFAULT=dict(name='',tone='Professional',signature='Customer Support',knowledge='',follow_up_hours=24,flag_sales=True,escalate_complaints=False,reminders=True)
def validate(data):
    if not isinstance(data,dict): raise ValueError('Invalid business profile.')
    result={}
    for k,n in [('name',120),('signature',300),('knowledge',16000)]:
        v=data.get(k,DEFAULT[k])
        if not isinstance(v,str) or len(v)>n: raise ValueError('Invalid '+k)
        result[k]=v.strip()
    result['tone']=data.get('tone','Professional')
    if result['tone'] not in ('Professional','Friendly','Concise'): raise ValueError('Invalid tone')
    h=data.get('follow_up_hours',24)
    if type(h) is not int or not 1<=h<=720: raise ValueError('Review interval must be 1–720 hours')
    result['follow_up_hours']=h
    for k in ('flag_sales','escalate_complaints','reminders'):
        v=data.get(k,DEFAULT[k])
        if type(v) is not bool: raise ValueError('Invalid rule')
        result[k]=v
    return result
def load():
    with LOCK:
        if not PATH.exists(): return dict(DEFAULT)
        return validate(json.loads(PATH.read_text(encoding='utf-8')))
def save(data):
    result=validate(data)
    with LOCK:
        tmp=PATH.with_suffix('.tmp')
        tmp.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        try: os.chmod(tmp,0o600)
        except OSError: pass
        os.replace(tmp,PATH)
    return result
def context():
    p=load()
    return {k:p[k] for k in ('name','tone','signature','knowledge')}
def enrich(row,cfg=None,at=None):
    cfg=cfg if cfg is not None else load()
    r=dict(row); customer=r.get('state') in ('Needs review','Draft saved')
    r['sales_lead']=bool(customer and cfg['flag_sales'] and r.get('category')=='Sales')
    strong=bool(re.search(r'\b(quote|quotation|bulk order|purchase order|proposal|pricing|estimate|buy|purchase|installation)\b',r.get('subject','')+' '+r.get('body',''),re.I))
    r['lead_strength']='Strong intent' if r['sales_lead'] and strong else 'Enquiry' if r['sales_lead'] else ''
    if r.get('safety_flag') or (customer and cfg['escalate_complaints'] and r.get('category')=='Complaint'): r['priority']='High'
    r['follow_up_due']=False
    if customer and cfg['reminders'] and r.get('state')=='Needs review':
        try:
            stamp=datetime.fromisoformat(r.get('created','').replace('Z','+00:00'))
            if stamp.tzinfo is None: stamp=stamp.replace(tzinfo=timezone.utc)
            r['follow_up_due']=(at or datetime.now(timezone.utc))>=stamp+timedelta(hours=cfg['follow_up_hours'])
        except (ValueError,TypeError): pass
    return r
