import unittest
from graph_ids.ml import synthetic_flows,extract_features,evaluate,FEATURES
class MLTests(unittest.TestCase):
    def test_reproducible(self):
        self.assertTrue(synthetic_flows().equals(synthetic_flows()))
    def test_features(self):
        f=extract_features(synthetic_flows()); self.assertEqual(len(f),320); self.assertFalse(f[FEATURES].isna().any().any())
    def test_group_holdout(self):
        f=extract_features(synthetic_flows()); _,a,b,p=evaluate(f); self.assertFalse(set(f.iloc[a].scenario)&set(f.iloc[b].scenario)); self.assertEqual(len(p),80)
