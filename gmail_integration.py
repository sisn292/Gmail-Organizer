"""Local Gmail connector. No send, delete, or mark-read methods are implemented."""
import base64
import re
import threading
from email import policy
from email.parser import BytesParser
from email.message import EmailMessage
from email.utils import getaddresses
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly',
          'https://www.googleapis.com/auth/gmail.compose']
_lock = threading.RLock()
_service = None
_account = None
_drafts = {}

class GmailError(RuntimeError):
    pass

class PlainHTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts, self.skip = [], 0
    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style', 'head', 'template'): self.skip += 1
        elif not self.skip and tag in ('p','div','br','li','tr','blockquote'): self.parts.append('\n')
    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'head', 'template'): self.skip = max(0,self.skip-1)
        elif not self.skip and tag in ('p','div','li','tr','blockquote'): self.parts.append('\n')
    def handle_data(self, data):
        if not self.skip: self.parts.append(data)
    def text(self):
        return re.sub(r'\n{3,}', '\n\n', ''.join(self.parts)).strip()

def decode_raw(raw):
    return BytesParser(policy=policy.default).parsebytes(base64.urlsafe_b64decode(raw + '='*(-len(raw)%4)))

def parse_body(msg):
    part = msg.get_body(preferencelist=('plain','html'))
    if part is None or part.is_attachment(): return ''
    content = part.get_content()
    if not isinstance(content,str): return ''
    if part.get_content_type() == 'text/html':
        parser = PlainHTML(); parser.feed(content); content = parser.text()
    return content.strip()

def one_address(header):
    addresses = getaddresses([str(header or '')])
    if len(addresses)!=1 or not re.fullmatch(r'[^\s@,;<>]+@[^\s@,;<>]+', addresses[0][1]):
        raise GmailError('Could not identify one safe reply address. Reply manually in Gmail.')
    return addresses[0][1]

def message_view(record):
    msg = decode_raw(record['raw']); body = parse_body(msg)
    try: recipient = one_address(msg.get('Reply-To') or msg.get('From'))
    except GmailError: recipient = None
    return {'id':record['id'], 'threadId':record['threadId'], 'from':str(msg.get('From','')),
            'to':recipient, 'subject':str(msg.get('Subject','(No subject)')), 'date':str(msg.get('Date','')),
            'body':body[:10000], 'truncated':len(body)>10000}

def build_reply(record, reply):
    msg = decode_raw(record['raw']); recipient = one_address(msg.get('Reply-To') or msg.get('From'))
    subject = str(msg.get('Subject',''))
    original_id = str(msg.get('Message-ID','')).strip()
    if not re.fullmatch(r'<[^<>\s]+>', original_id):
        raise GmailError('Original message has no usable Message-ID. Reply manually in Gmail.')
    references = re.findall(r'<[^<>\s]+>', str(msg.get('References','')))[-20:]
    if original_id not in references: references.append(original_id)
    out = EmailMessage(policy=policy.SMTP)
    out['To'] = recipient
    out['Subject'] = subject if subject.lower().startswith('re:') else 'Re: '+subject
    out['In-Reply-To'] = original_id
    out['References'] = ' '.join(references)
    out.set_content(reply)
    return {'message':{'threadId':record['threadId'], 'raw':base64.urlsafe_b64encode(out.as_bytes()).decode('ascii')}}

def status():
    return {'connected':_service is not None,'account':_account,'configured':(ROOT/'credentials.json').is_file()}

def connect():
    global _service, _account
    if not (ROOT/'credentials.json').is_file(): raise GmailError('Missing credentials.json. Follow the Google setup instructions first.')
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError as e:
        raise GmailError('Install the Google packages: python -m pip install -r requirements.txt') from e
    if _service is not None: return status()
    try:
        flow=InstalledAppFlow.from_client_secrets_file(str(ROOT/'credentials.json'),SCOPES,autogenerate_code_verifier=True)
        creds=flow.run_local_server(host='127.0.0.1',port=0,open_browser=True,timeout_seconds=180,
            authorization_prompt_message=None,success_message='InboxPilot sign-in complete. Return to the InboxPilot Gmail tab.',prompt='consent')
        if not creds.has_scopes(SCOPES): raise GmailError('Both Gmail permissions are required for this prototype.')
        service=build('gmail','v1',credentials=creds,cache_discovery=False)
        account=service.users().getProfile(userId='me').execute()['emailAddress']
    except GmailError: raise
    except Exception as e:
        raise GmailError('Google sign-in failed or expired. Check your Desktop OAuth client, test-user access and enabled Gmail API; then reconnect.') from e
    _service, _account = service, account
    _drafts.clear()
    return status()

def require_service():
    if _service is None: raise GmailError('Connect Gmail first.')
    return _service.users()

def list_inbox(unread=False):
    api=require_service(); query={'userId':'me','labelIds':['INBOX'],'maxResults':20}
    if unread: query['q']='is:unread'
    result=api.messages().list(**query).execute()
    items=[]
    for item in result.get('messages',[]):
        m=api.messages().get(userId='me',id=item['id'],format='metadata',metadataHeaders=['From','Subject','Date']).execute()
        headers={h['name'].lower():h['value'] for h in m.get('payload',{}).get('headers',[])}
        items.append({'id':m['id'],'from':headers.get('from',''),'subject':headers.get('subject','(No subject)'),
                      'date':headers.get('date',''),'unread':'UNREAD' in m.get('labelIds',[])})
    return {'messages':items}

def get_record(mid):
    if not isinstance(mid,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,128}',mid): raise ValueError('Invalid message ID.')
    return require_service().messages().get(userId='me',id=mid,format='raw').execute()

def save_draft(mid, reply, recipient, approved):
    if approved is not True: raise ValueError('Review and approve the reply first.')
    if not isinstance(reply,str) or not reply.strip() or len(reply)>15000: raise ValueError('Reply must contain 1–15,000 characters.')
    record=get_record(mid)
    if message_view(record)['to'] != recipient or not recipient: raise GmailError('Reply address changed or is unavailable. Reload the email and review again.')
    body=build_reply(record,reply)
    drafts=require_service().drafts()
    # Update this session's existing draft rather than create duplicates on retry/edit.
    if mid in _drafts:
        result=drafts.update(userId='me',id=_drafts[mid],body=body).execute()
    else:
        result=drafts.create(userId='me',body=body).execute()
    _drafts[mid]=result['id']
    return {'draft_id':result['id'],'saved':True}

def dispatch(action,data):
    global _service,_account
    with _lock:
        try:
            if action=='status': return status()
            if action=='connect': return connect()
            if action=='disconnect':
                _service=None; _account=None; _drafts.clear(); return status()
            if action=='inbox': return list_inbox(data.get('unread') is True)
            if action=='message': return message_view(get_record(data.get('id')))
            if action=='draft': return save_draft(data.get('id'),data.get('reply'),data.get('recipient'),data.get('approved'))
            raise ValueError('Unknown Gmail operation.')
        except (GmailError,ValueError): raise
        except Exception as e:
            # Do not expose mailbox contents, tokens or raw Google error details in UI.
            raise GmailError('Gmail request failed. Check your connection or reopen the email. No send operation is available.') from e
