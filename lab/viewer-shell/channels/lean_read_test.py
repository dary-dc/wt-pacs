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
        https, load, wt = read([
            {"runtime": "r", "round": 1, "visit": "load", "result": "timeout"},
            {"runtime": "r", "round": 1, "visit": "https-plain", "result": {"page": {"isolated": True, "page": {"status": 200}}, "probes": ["from=page"]}},
        ])
        self.assertEqual(load[0]["phase"], "none")
        self.assertEqual((https[0]["isolated"], https[0]["probes"]), (True, ["from=page"]))
        self.assertEqual(wt, [])

    def test_webtransport_asks_by_cell(self):
        """Round trips gather per load and size across rounds; a failed ask counts as asked, not exact, and has no time."""
        page = {"rows": [{"round": 0, "load": "held", "size": "frame", "asks": [[30.0, 9, True], [None, 0, False, "e"]]},
                         {"round": 1, "load": "held", "size": "frame", "asks": [[10.0, 9, True]]},
                         {"round": 0, "load": "idle", "size": "frame", "asks": [[2.0, 9, True]]}]}
        _, _, wt = read([{"runtime": "r", "round": 1, "visit": "wt", "result": {"page": page}}])
        held = next(w for w in wt if w["load"] == "held")
        self.assertEqual((held["asks"], held["exact"], held["p50_ms"], held["p95_ms"]), (3, 2, 10.0, 30.0))
        self.assertEqual(len(wt), 2)


if __name__ == "__main__":
    unittest.main()
