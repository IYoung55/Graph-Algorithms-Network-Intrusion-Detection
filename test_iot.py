import unittest
import pandas as pd
from graph_ids.iot import review, answer
class IoTTests(unittest.TestCase):
    def setUp(self):
        self.flows=pd.DataFrame([dict(src_ip='10.0.0.2',dst_ip='10.0.1.4',dst_port=443,bytes=10,timestamp='2026-01-01T00:00:00Z')]); self.inv={'10.0.0.2':dict(device_type='camera',allowed_destinations=['10.0.1.4'],allowed_ports=[443],max_flows=2,max_destinations=1)}
    def test_normal(self): self.assertFalse(review(self.flows,self.inv).iloc[0].review_required)
    def test_policy(self):
        self.flows.loc[0,'dst_port']=80; r=review(self.flows,self.inv); self.assertEqual(r.iloc[0].risk_score,25); self.assertIn('Port outside',answer(r,'why'))
    def test_unknown(self): self.assertTrue(review(self.flows,{}).empty)
    def test_assistant(self): self.assertIn('Supported questions',answer(review(self.flows,self.inv),'weather'))
    def test_volume(self): self.assertTrue(review(pd.concat([self.flows]*3),self.inv).iloc[0].review_required)
