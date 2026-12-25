import unittest

from hold_read import blamed, read


def phase(starts, gaps, callbacks, span=1000.0):
    return {"name": "wheel", "shown": 3, "longStarts": starts, "longGaps": gaps, "span": span, "frameGaps": [16.0], "callbacks": callbacks}


class HoldReadTest(unittest.TestCase):
    def test_a_gap_is_the_pages_when_a_callback_started_in_it(self):
        """A callback starting inside a gap gives the gap to the page; one before it or at its end does not."""
        r = blamed(phase([100.0, 300.0, 500.0], [50.0, 50.0, 100.0], [[120.0, 30.0, "Worker message"], [299.0, 1.0, "HTMLCanvasElement wheel"], [350.0, 1.0, "setTimeout"]]))
        self.assertEqual((r["page_share"], r["engine_share"]), (0.05, 0.15))

    def test_kinds_sum_their_own_time_largest_first(self):
        """Each kind's callbacks are summed, largest first, and their total is the page's JS time."""
        r = blamed(phase([], [], [[1.0, 2.0, "a"], [5.0, 7.0, "b"], [9.0, 3.0, "a"]]))
        self.assertEqual((list(r["kinds"].items()), r["js_ms"], r["callbacks"]), ([("b", 7.0), ("a", 5.0)], 12.0, 3))

    def test_the_pages_js_share_is_its_callbacks_time_over_the_span(self):
        """The page's JS share counts only the callbacks' own time, however many gaps they start in."""
        r = blamed(phase([0.0, 500.0], [100.0, 100.0], [[10.0, 4.0, "a"], [510.0, 6.0, "b"]]))
        self.assertEqual((r["js_share"], r["page_share"]), (0.01, 0.2))

    def test_a_page_with_no_callbacks_is_all_the_engines(self):
        """The empty page has no callbacks: all its held time is the engine's."""
        r = blamed(phase([0.0], [200.0], None))
        self.assertEqual((r["page_share"], r["engine_share"], r["js_ms"]), (0.0, 0.2, 0))

    def test_an_unpainted_visit_is_kept_as_missed(self):
        """A visit that never painted is a row of its own, not dropped."""
        rows = read([{"runtime": "iOS-26-2", "round": 1, "arm": "viewer", "result": "timeout"}])
        self.assertEqual((rows[0]["phase"], rows[0]["missed"]), ("none", "timeout"))


if __name__ == "__main__":
    unittest.main()
