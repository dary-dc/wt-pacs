import unittest

from lean_read import held, read


def phase(gaps, span=1000.0):
    return {"name": "wheel", "shown": 3, "longGaps": gaps, "span": span, "frameGaps": [16.0, 17.0, 33.0]}


class LeanReadTest(unittest.TestCase):
    def test_mean_wait_is_residual_of_the_gaps(self):
        """A task posted at a random moment waits Σg² / 2·span: one 100 ms gap in 1 s gives 5 ms, its share 0.1."""
        r = held(phase([100.0]))
        self.assertEqual((r["mean_wait_ms"], r["held_share"]), (5.0, 0.1))

    def test_counts_and_ranks(self):
        """Gaps over 16 and 50 ms are counted apart; p95 and max are of the long gaps; rAF by nearest rank."""
        r = held(phase([5.0, 20.0, 60.0]))
        self.assertEqual((r["over_16"], r["over_50"], r["gap_max_ms"], r["gap_p95_ms"]), (2, 1, 60.0, 60.0))
        self.assertEqual((r["frame_p50_ms"], r["frame_p95_ms"]), (17.0, 33.0))

    def test_a_missed_visit_is_reported_not_dropped(self):
        """A load visit that timed out or never painted is a row of its own, and the https rows keep their fields."""
        https, load = read([
            {"runtime": "r", "round": 1, "visit": "load", "result": "timeout"},
            {"runtime": "r", "round": 1, "visit": "https", "result": {"page": {"isolated": True, "page": {"status": 200}}, "probes": ["from=page"]}},
        ])
        self.assertEqual(load[0]["phase"], "none")
        self.assertEqual((https[0]["isolated"], https[0]["probes"]), (True, ["from=page"]))


if __name__ == "__main__":
    unittest.main()
