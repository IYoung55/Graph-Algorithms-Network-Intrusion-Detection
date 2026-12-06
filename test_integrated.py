import unittest
from graph_ids.integrated import combined_review
from graph_ids.ml import synthetic_flows
class IntegratedTests(unittest.TestCase):
    def test_flags(self):
        result=combined_review(synthetic_flows(scenarios=2))
        self.assertEqual(len(result),16)
        self.assertTrue((result.review_required == (result.model_flag.astype(bool)|result.heuristic_flag.astype(bool))).all())
        self.assertNotIn('label',result.columns)
    def test_invalid_window(self):
        with self.assertRaises(ValueError): combined_review(synthetic_flows(scenarios=1),0)
