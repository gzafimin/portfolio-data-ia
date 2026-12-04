import unittest, kpi

class T(unittest.TestCase):
    def test_derive_matches_reference(self):
        rows = {r["owner"]: r for r in kpi.derive(kpi.load("data/activity.csv"), kpi.load("data/targets.csv"))}
        self.assertEqual(rows["Owner 1"]["meetings"], 7)          # reference totals computed by hand
        self.assertAlmostEqual(rows["Owner 1"]["rate"], 0.7)
        self.assertTrue(rows["Owner 2"]["alert"])
        self.assertIsNone(rows["Owner 3"]["calls_per_meeting"])   # no division by zero

    def test_render(self):
        out = kpi.render(kpi.derive(kpi.load("data/activity.csv"), kpi.load("data/targets.csv")))
        self.assertIn("class=alert", out)

if __name__ == "__main__":
    unittest.main()
