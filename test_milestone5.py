import unittest
import pandas as pd
from graph_ids.benchmark import normalize
from graph_ids.integrated import combined_review
from graph_ids.ml import synthetic_flows
from graph_ids.dashboard import render
from tempfile import TemporaryDirectory
from pathlib import Path
class Milestone5Tests(unittest.TestCase):
    def test_adapter(self):
        f=pd.DataFrame({'Source IP':['10.0.0.1'],'Destination IP':['10.0.0.2'],'Destination Port':[80],'Protocol':[6],'Timestamp':['2017-07-03 09:00'],'Label':['BENIGN'],'Total Length of Fwd Packets':[10],'Total Length of Bwd Packets':[20]})
        r=normalize(f,'America/Halifax','%Y-%m-%d %H:%M'); self.assertEqual(r.bytes.iloc[0],30); self.assertEqual(r.timestamp.iloc[0].hour,12)
    def test_missing_endpoints(self):
        with self.assertRaises(ValueError): normalize(pd.DataFrame({'Label':['BENIGN']}),'UTC','%Y')
    def test_thresholds(self):
        r=combined_review(synthetic_flows(scenarios=1),destination_threshold=1); self.assertTrue(r.heuristic_flag.all())
    def test_dashboard(self):
        with TemporaryDirectory() as d:
            combined_review(synthetic_flows(scenarios=1)).to_csv(Path(d)/'combined_review.csv',index=False)
            self.assertIn('Review flags only',render(d))
