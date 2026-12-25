#!/usr/bin/env python3
import unittest

import summary


def rows(end_note, extra=()):
    whole = [[1000 * (i + 1), "last_byte", i, 10, "sha256=x"] for i in range(summary.FRAMES)]
    return list(extra) + whole + [[99000, "end", None, None, end_note]]


def switch(arm, a, end="carried"):
    return {"arm": arm, "kind": "switch", "void": None, "A": a, "end": end, "label": "counted"}


class Summary(unittest.TestCase):
    def test_an_app_fill_whole_on_its_first_ask_is_carried_and_one_re_asked_is_recovered(self):
        self.assertEqual(summary.ending({"arm": "OK2", "rows": rows("whole=16 asks=1 errors=0")}), "carried")
        self.assertEqual(summary.ending({"arm": "OK2", "rows": rows("whole=16 asks=2 errors=1")}), "recovered")
        self.assertEqual(summary.ending({"arm": "OK2", "rows": rows("whole=16 asks=12 errors=0")}), "recovered")

    def test_our_client_with_a_second_dial_recovered_and_a_fill_short_of_a_frame_failed(self):
        dials = [[0, "dial", None, None, ""], [5, "dial", None, None, ""]]
        self.assertEqual(summary.ending({"arm": "NQR", "rows": rows("", dials)}), "recovered")
        self.assertEqual(summary.ending({"arm": "NQM", "rows": rows("", dials[:1])}), "carried")
        self.assertEqual(summary.ending({"arm": "NQM", "rows": rows("", dials[:1])[:-3]}), "failed")

    def test_a_platform_arm_does_as_well_only_within_the_bar_of_our_better_arm(self):
        visits = [switch("NQR", 0.4), switch("NQM", 0.1), switch("HE3", 0.6), switch("OK2", 0.61)]
        table, best = summary.verdicts(visits)
        self.assertEqual(best, 0.1)
        self.assertTrue(table["HE3"]["as_well"])
        self.assertFalse(table["OK2"]["as_well"])
        self.assertFalse(table["NQM"]["as_well"])

    def test_a_platform_arm_that_failed_two_of_ten_does_not_carry(self):
        visits = [switch("NQM", 0.0)] + [switch("HE2", 0.0) for _ in range(8)] + [switch("HE2", None, "failed")] * 2
        self.assertFalse(summary.verdicts(visits)[0]["HE2"]["carries"])
        visits[-1] = switch("HE2", 0.0)
        self.assertTrue(summary.verdicts(visits)[0]["HE2"]["carries"])


if __name__ == "__main__":
    unittest.main()
