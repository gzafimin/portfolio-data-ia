import unittest, dedup

class T(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(dedup.normalize("Société Acme S.A.S."), "societe acme s a s")
        self.assertEqual(dedup.normalize("ACME Industries SAS"), "acme industries")

    def test_cross_base_and_owner_conflict(self):
        bases = dedup.load(["data/base_a.csv", "data/base_b.csv"])
        res = {d["company"]: d for d in dedup.find_duplicates(bases)}
        self.assertEqual(res["acme industries"]["kind"], "cross-base")
        self.assertEqual(res["globex"]["contacts"], 2)
        self.assertEqual(res["umbrella corp"]["kind"], "owner-conflict")
        self.assertNotIn("initech", res)

if __name__ == "__main__":
    unittest.main()
