import base64, unittest
from email.message import EmailMessage
from unittest.mock import Mock, patch
import gmail_integration as g

def record(html=False):
    msg=EmailMessage();msg['From']='Customer <customer@example.com>';msg['Reply-To']='support@example.com';msg['Subject']='Missing order';msg['Message-ID']='<test@example.com>'
    if html: msg.set_content('<p>Hello <b>world</b></p><script>bad()</script>',subtype='html')
    else:
        msg.set_content('Where is my order?');msg.add_attachment(b'private attachment',maintype='application',subtype='octet-stream',filename='test.bin')
    return {'id':'abc','threadId':'thread1','raw':base64.urlsafe_b64encode(msg.as_bytes()).decode()}
class GmailTests(unittest.TestCase):
    def test_plain(self):
        m=g.message_view(record());self.assertEqual(m['body'],'Where is my order?');self.assertEqual(m['to'],'support@example.com')
    def test_html(self): self.assertEqual(g.message_view(record(True))['body'],'Hello world')
    def test_thread(self):
        d=g.build_reply(record(),'Thanks, please provide the order number.');m=g.decode_raw(d['message']['raw']);self.assertEqual(d['message']['threadId'],'thread1');self.assertEqual(m['To'],'support@example.com');self.assertEqual(m['In-Reply-To'],'<test@example.com>');self.assertEqual(m['Subject'],'Re: Missing order')
    def test_approval_required(self):
        with self.assertRaises(ValueError): g.save_draft('abc','Thanks','support@example.com',False)
    def test_recipient_mismatch(self):
        with patch.object(g,'get_record',return_value=record()):
            with self.assertRaises(g.GmailError): g.save_draft('abc','Thanks','wrong@example.com',True)
    def test_create_then_update(self):
        api=Mock();api.drafts().create().execute.return_value={'id':'draft123'};api.drafts().update().execute.return_value={'id':'draft123'}
        with patch.object(g,'get_record',return_value=record()),patch.object(g,'require_service',return_value=api),patch.object(g,'_drafts',{}):
            self.assertTrue(g.save_draft('abc','Thanks','support@example.com',True)['saved']);g.save_draft('abc','Edited','support@example.com',True)
            self.assertEqual(api.drafts().create.call_count,2) # includes mock configuration call
            self.assertEqual(api.drafts().update.call_count,2)
            api.messages().send.assert_not_called()
    def test_unknown_operation(self):
        with self.assertRaises(ValueError): g.dispatch('send',{})
if __name__=='__main__': unittest.main()
