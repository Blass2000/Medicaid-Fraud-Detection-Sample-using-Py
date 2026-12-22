import unittest
import numpy as np
import pandas as pd
from modern.engine import simulate, features, analyze, demo

class EngineTests(unittest.TestCase):
    def test_seed(self):
        a,t = simulate(5,10,2)
        b,u = simulate(5,10,2)
        pd.testing.assert_frame_equal(a,b)
        pd.testing.assert_frame_equal(t,u)
        self.assertEqual(t.injected_pattern.ne("none").sum(),2)

    def test_feature_grain_and_validation(self):
        claims,_ = simulate(5,10,2)
        f = features(claims)
        self.assertEqual(len(f),10)
        self.assertEqual(f.claims.sum(),len(claims))
        with self.assertRaises(ValueError):
            features(claims.drop(columns="paid"))

    def test_model_reproducibility_and_ranges(self):
        ref,_ = simulate(1,30,0,"REF")
        cand,_ = simulate(2,20,3,"SIM")
        a, m = analyze(ref,cand)
        b, n = analyze(ref,cand)
        pd.testing.assert_frame_equal(a,b)
        self.assertEqual(m,n)
        self.assertTrue(a.score.between(0,100).all())
        self.assertTrue(np.isfinite(a.distance).all())
        self.assertTrue(a.cluster.between(1,3).all())
        self.assertEqual(len(a),20)

    def test_demo_signals(self):
        claims, scores, info = demo()
        self.assertEqual(len(scores),72)
        self.assertEqual(info["claims"],len(claims))
        self.assertNotIn("injected_pattern",scores)
        self.assertGreaterEqual(info["top10_hits"],4)

if __name__ == "__main__":
    unittest.main()
