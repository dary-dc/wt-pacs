#!/usr/bin/env python3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from summary import cell, redialled  # noqa: E402


def row(arm, rnd, f):
    return {"arm": arm, "round": rnd, "kind": "plain", "F": f}


class Cell(unittest.TestCase):
    def test_the_aa_spread_is_carried_onto_another_ref(self):
        """A pair whose ref is not WT gets ref × WT' ÷ WT as its A/A, round by round, so its noise is the A/A's, not WT's level."""
        rows = [row("WT", 0, 10), row("WT'", 0, 11), row("WS", 0, 20), row("WS-cubic", 0, 30),
                row("WT", 1, 10), row("WT'", 1, 9), row("WS", 1, 40), row("WS-cubic", 1, 50)]
        c = cell(rows, "F", "WS-cubic", "WS", True)
        self.assertEqual(c["ref"], [20, 40])
        self.assertEqual(c["arm"], [30, 50])
        self.assertAlmostEqual(c["aa"][0], 22.0)
        self.assertAlmostEqual(c["aa"][1], 36.0)

    def test_a_void_round_is_dropped_when_strict(self):
        """Strict: a VOID visit's value is null in its list; round-paired keeps it."""
        rows = [row("WT", 0, 10), row("WT'", 0, 10), {**row("WS", 0, 20), "void": ["x"]}]
        self.assertEqual(cell(rows, "F", "WS", "WT", True)["arm"], [None])
        self.assertEqual(cell(rows, "F", "WS", "WT", False)["arm"], [20])


    def test_a_tcp_visit_short_of_its_bytes_is_counted_redialled(self):
        """Only a WS arm's visit whose last socket carried under 0.95 of the bytes owed counts; a QUIC arm's never does."""
        self.assertTrue(redialled({"arm": "WS-cubic", "sent": {"ratio": 0.6}}))
        self.assertFalse(redialled({"arm": "WS", "sent": {"ratio": 1.04}}))
        self.assertFalse(redialled({"arm": "WT-cubic", "sent": {"ratio": 0.6}}))
        self.assertFalse(redialled({"arm": "WS", "sent": {}}))


if __name__ == "__main__":
    unittest.main()
