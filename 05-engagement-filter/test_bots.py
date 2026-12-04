import unittest, bots

def ev(c, ip="1.1.1.1", ua="Mozilla/5.0", d=60): return {"contact": c, "ip": ip, "ua": ua, "delay_s": d, "link": "x"}

class T(unittest.TestCase):
    def test_rules(self):
        evs = [ev("a"), ev("b", ua="LinkScanner/1.0"), ev("c", d=1)]
        evs += [ev(f"u{i}", ip="9.9.9.9") for i in range(6)]
        res = bots.classify(evs)
        self.assertFalse(res[0]["bot"])
        self.assertIn("user-agent", res[1]["reasons"])
        self.assertIn("too-fast", res[2]["reasons"])
        self.assertTrue(all("shared-ip" in r["reasons"] for r in res[3:]))

    def test_summary(self):
        s = bots.summary(bots.classify([ev("a"), ev("b", d=0), ev("a", d=90)]))
        self.assertEqual((s["raw_clicks"], s["bot_clicks"], s["real_readers"]), (3, 1, 1))

if __name__ == "__main__":
    unittest.main()
