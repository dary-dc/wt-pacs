#!/usr/bin/env python3
"""release_read.py: each step's wait, the paired interval, the rule, and what a cell prints."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import release_read as read


def row(cell, pair, arm, first=400.0, fill=900.0, attempt=0, ok=True, phases=(), **more):
    return {"kind": "open", "cell": cell, "pair": pair, "attempt": attempt, "arm": arm, "ok": ok, "firstPictureMs": first, "fillMs": fill,
            "window": 16, "frames": 50, "fromCache": 0, "fromWire": 16, "wireBytes": 1, "phases": list(phases), **more}


class Waits(unittest.TestCase):
    def test_a_step_waits_until_its_frame_or_one_stepped_to_after_it_is_painted(self):
        steps = [[1, 1000, True], [2, 1040, False], [3, 1080, False]]
        paints = [[1, 1010, 5, "wire"], [3, 1200, 5, "wire"]]
        self.assertEqual(read.waits(steps, paints), [10, 160, 120])

    def test_a_paint_before_the_step_or_of_a_frame_already_left_is_not_its_paint(self):
        steps = [[5, 1000, True], [4, 1040, True]]
        paints = [[4, 990, 5, "wire"], [5, 1050, 5, "wire"], [4, 1070, 5, "wire"]]
        self.assertEqual(read.waits(steps, paints), [50, 30])

    def test_a_step_never_painted_has_no_wait_and_is_late(self):
        self.assertEqual(read.waits([[9, 1000, False]], []), [None])
        self.assertEqual(read.late([10, 100, 100.1, None]), 2)

    def test_the_frames_a_scroll_passed_unpainted_are_counted(self):
        steps = [[1, 1000, True], [2, 1040, False], [3, 1080, False]]
        self.assertEqual(read.passed_by(steps, [[1, 1010, 5, "wire"], [3, 1200, 5, "wire"]]), 1)


class Intervals(unittest.TestCase):
    def test_the_interval_is_the_order_statistics_that_hold_the_median_95_times_in_100(self):
        self.assertEqual(read.interval(list(range(10))), (1, 8))
        self.assertEqual(read.interval(list(range(12))), (2, 9))
        self.assertEqual(read.interval(list(range(8))), (0, 7))

    def test_five_pairs_have_no_interval(self):
        self.assertIsNone(read.interval([1, 2, 3, 4, 5]))

    def test_the_rule(self):
        self.assertEqual(read.verdict((-30, -20), 16.7), "lower")
        self.assertEqual(read.verdict((20, 30), 16.7), "higher")
        self.assertEqual(read.verdict((-5, 16), 16.7), "tie")
        self.assertEqual(read.verdict((-15, -10), 16.7), "tie")
        self.assertEqual(read.verdict((-5, 20), 16.7), "not decided")
        self.assertEqual(read.verdict(None, 16.7), "not decided")


class Rows(unittest.TestCase):
    def test_a_pair_is_its_last_whole_attempt(self):
        rows = [row("T", 0, "webtransport", first=1), row("T", 0, "websocket", ok=False),
                row("T", 0, "webtransport", first=2, attempt=1), row("T", 0, "websocket", first=3, attempt=1),
                row("T", 1, "webtransport"), row("T", 2, "webtransport"), row("T", 2, "websocket", ok=False)]
        pairs = read.pairs(rows, "T")
        self.assertEqual([(a["firstPictureMs"], b["firstPictureMs"]) for a, b in pairs], [(2, 3)])

    def printed(self, rows):
        with tempfile.TemporaryDirectory() as d:
            file = Path(d) / "rows.jsonl"
            file.write_text("".join(json.dumps(r) + "\n" for r in rows))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                read.main([str(file)])
            return out.getvalue()

    def test_a_cell_prints_medians_the_difference_the_ratio_and_the_verdict(self):
        rows = [r for p in range(10) for r in (row("T", p, "webtransport", first=400 + p), row("T", p, "websocket", first=600 + p))]
        line = next(x for x in self.printed(rows).splitlines() if "first picture" in x)
        for part in ("404", "604", "+200", "[+200, +200]", "1.49", "higher"):
            self.assertIn(part, line)

    def test_the_cache_cell_names_the_steps_that_waited_over_100_ms(self):
        phase = {"step": "f200", "steps": [[1, 1000, True], [2, 1200, False]], "paints": [[1, 1010, 5, "cache"], [2, 1350, 5, "wire"]]}
        lossless = {"step": "l5", "presses": [{"ms": 200, "source": "wire"}, {"ms": 90, "source": "cache"}]}
        rows = [r for p in range(6) for r in (row("K", p, "first", phases=[{"step": "store", "storedMs": 40}]),
                                              row("K", p, "reopen", phases=[phase, lossless], fromCache=16, fromWire=0))]
        text = self.printed(rows)
        self.assertIn("frame 2 (wire): 6 of 6", text)
        self.assertNotIn("frame 1 (", text)
        self.assertIn("Lossless again", text)
        self.assertIn("from the cache 16, on the wire 0", text)

    def test_a_jump_says_where_its_frame_came_from_and_whether_it_was_held(self):
        jump = lambda held: {"step": "j45", "steps": [[45, 1000, held]], "paints": [[45, 1200, 5, "cache" if held else "wire"]]}
        rows = [r for p in range(6) for r in (row("G-jump", p, "g8", phases=[jump(False)]), row("G-jump", p, "g1", phases=[jump(True)]))]
        text = self.printed(rows)
        self.assertIn("g8, jump to frame 45: from the wire, held before it in 0 of 6", text)
        self.assertIn("g1, jump to frame 45: from the cache, held before it in 6 of 6", text)

    def test_failed_opens_are_said(self):
        self.assertIn("1 open failed", self.printed([row("T", 0, "websocket", ok=False, failure="no result")]))


if __name__ == "__main__":
    unittest.main()
