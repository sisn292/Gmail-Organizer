import unittest
import business
class TestBusiness(unittest.TestCase):
    def test_invalid_hours(self):
        with self.assertRaises(ValueError): business.validate({'follow_up_hours':0})
    def test_lead_due(self):
        r=business.enrich(dict(state='Needs review',category='Sales',subject='Bulk order quote',created='2020-01-01T00:00:00+00:00'),business.DEFAULT)
        self.assertTrue(r['sales_lead']);self.assertEqual(r['lead_strength'],'Strong intent');self.assertTrue(r['follow_up_due'])
    def test_draft_not_due(self):
        r=business.enrich(dict(state='Draft saved',category='Sales',created='2020-01-01T00:00:00+00:00'),business.DEFAULT)
        self.assertFalse(r['follow_up_due'])
    def test_safety(self):
        self.assertEqual(business.enrich(dict(state='Needs review',safety_flag=True,priority='Low'),business.DEFAULT)['priority'],'High')
if __name__=='__main__': unittest.main()
