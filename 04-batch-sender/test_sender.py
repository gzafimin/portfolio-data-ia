import io, unittest, sender as s

class T(unittest.TestCase):
    def test_rules(self):
        calls = {"flaky": 0, "down": 0, "unsure": 0}
        def transport(it):
            calls[it["id"]] = calls.get(it["id"], 0) + 1
            if it["id"] == "flaky" and calls["flaky"] < 3: raise s.Transient
            if it["id"] == "down": raise s.Transient
            if it["id"] == "unsure": raise s.Uncertain
        j = io.StringIO()
        r = s.send_batch([{"id": i} for i in ("ok", "flaky", "down", "unsure")], transport, j, sleep=lambda _: None)
        self.assertEqual(r, {"ok": "sent", "flaky": "sent", "down": "anomaly", "unsure": "uncertain"})
        self.assertEqual(calls["down"], 3)       # stops after MAX_TRIES
        self.assertEqual(calls["unsure"], 1)     # never resent
        self.assertIn('"event": "anomaly"', j.getvalue())

    def test_chunks(self):
        self.assertEqual(s.chunks(list(range(5)), 2), [[0, 1], [2, 3], [4]])

if __name__ == "__main__":
    unittest.main()
