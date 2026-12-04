import unittest, pipeline as p

class T(unittest.TestCase):
    def test_full_run_and_cap(self):
        j = p.run(p.Job({"company": "X"}), p.fake_llm, p.Budget(1.0))
        self.assertEqual((j.status, j.done), ("to_review", p.STAGES))
        self.assertEqual(len(j.state["analysis"]["Economy"]), 3)
        self.assertIn("<h1>Brief: X</h1>", p.render(j))

    def test_budget_guard(self):
        j = p.run(p.Job({"company": "X"}), p.fake_llm, p.Budget(0.12))
        self.assertEqual(j.status, "blocked")
        self.assertEqual(j.done, ["research"])   # stops before the next stage would pass 90 %

    def test_restart_from_stage(self):
        j = p.run(p.Job({"company": "X"}), p.fake_llm, p.Budget(1.0))
        j.done.clear()
        p.run(j, p.fake_llm, p.Budget(1.0), start="analysis")
        self.assertEqual(j.done, ["analysis", "synthesis"])

if __name__ == "__main__":
    unittest.main()
