import unittest, time
from unittest.mock import Mock, patch
from monitor import Monitor
import gmail_integration as g
from test_gmail import record

def prediction(subject,body,model): return {'category':'Delivery','priority':'Medium','summary':'Missing order','reply':'Please provide your order number.','customer_enquiry':True,'seconds':0.1}
class MonitorTests(unittest.TestCase):
    def setUp(self):
        self.m=Monitor(prediction,interval=0.02);self.m.running=True;self.m.generation=1;self.m.account='owner@example.com'
        self.api=Mock();self.api.messages().list().execute.return_value={'messages':[{'id':'abc'}]};self.api.labels().list().execute.return_value={'labels':[{'name':'InboxPilot','id':'Label_1','type':'user'}]}
    def test_scope_and_dedup(self):
        with patch.object(g,'status',return_value={'connected':True,'account':self.m.account}),patch.object(g,'require_service',return_value=self.api),patch.object(g,'get_record',return_value=record()) as get:
            self.m.scan(1,self.m.account,'Label_1','model',123);self.m.scan(1,self.m.account,'Label_1','model',123)
            self.assertEqual(get.call_count,1);self.assertEqual(self.m.rows['abc']['state'],'Needs review');self.api.messages().list.assert_called_with(userId='me',labelIds=['Label_1','INBOX'],q='after:123',maxResults=100)
            self.api.drafts().create.assert_not_called()
    def test_noncustomer_skipped(self):
        self.m.analyse=lambda *a:dict(prediction(*a),customer_enquiry=False)
        with patch.object(g,'status',return_value={'account':self.m.account}),patch.object(g,'require_service',return_value=self.api),patch.object(g,'get_record',return_value=record()):
            self.m.scan(1,self.m.account,'Label_1','model',123)
            self.assertEqual(self.m.rows['abc']['state'],'Skipped');self.assertEqual(self.m.rows['abc']['reply'],'')
    def test_pause_discards_result(self):
        def stop(*args):self.m.pause();return prediction(*args)
        self.m.analyse=stop
        with patch.object(g,'status',return_value={'account':self.m.account}),patch.object(g,'require_service',return_value=self.api),patch.object(g,'get_record',return_value=record()):
            self.m.scan(1,self.m.account,'Label_1','model',123)
        self.assertEqual(self.m.rows,{})
    def test_approval_and_edit(self):
        self.m.rows['abc']={'id':'abc','to':'support@example.com','safety_flag':True,'state':'Needs review'}
        fields={'id':'abc','category':'Complaint','priority':'Low','summary':'Updated','reply':'Reviewed text'}
        self.assertEqual(self.m.edit(fields)['priority'],'High')
        with self.assertRaises(ValueError):self.m.draft(fields)
        with patch.object(g,'status',return_value={'account':self.m.account}),patch.object(g,'save_draft',return_value={'saved':True}) as save:
            self.m.draft(dict(fields,approved=True));save.assert_called_once_with('abc','Reviewed text','support@example.com',True)
        self.assertEqual(self.m.rows['abc']['state'],'Draft saved')
    def test_worker_runs_without_browser(self):
        self.m.running=False;self.m.processing=False
        with patch.object(g,'status',return_value={'connected':True,'account':self.m.account}),patch.object(g,'require_service',return_value=self.api),patch.object(g,'get_record',return_value=record()):
            self.m.start({'label':'InboxPilot','model':'model'});deadline=time.monotonic()+1
            while not self.m.rows and time.monotonic()<deadline:time.sleep(.01)
            self.assertIn('abc',self.m.rows);self.m.pause()
    def test_reset(self):
        self.m.rows['abc']={};self.m.reset();self.assertFalse(self.m.running);self.assertFalse(self.m.rows)
if __name__=='__main__':unittest.main()
