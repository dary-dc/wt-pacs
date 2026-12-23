#!/usr/bin/env python3
"""visits.py's plan and its reading of the status line, without a browser."""
import collections
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import visits  # noqa: E402


class Plan(unittest.TestCase):
    def test_every_arm_runs_every_scenario_once_a_round_and_a_desktop_arm_never_loses_wifi(self):
        """Each round holds each emulator arm's eight scenarios and the desktop arm's six, none twice."""
        units = visits.plan("s", 3, ["before", "release", "desk"], ["desk"])
        for r in range(3):
            got = collections.Counter((u["arm"], u["scenario"]) for u in units if u["round"] == r)
            self.assertEqual(set(got.values()), {1})
            self.assertEqual(sum(1 for a, _ in got if a == "release"), len(visits.SCENARIOS))
            self.assertEqual({s for a, s in got if a == "desk"}, set(visits.SCENARIOS) - set(visits.EMULATOR_ONLY))

    def test_named_scenarios_alone_are_planned_for_every_arm_each_round(self):
        """With scenarios named, each round holds each arm's named scenarios once, and no other."""
        units = visits.plan("s", 3, ["release", "fix"], scenarios=visits.EMULATOR_ONLY)
        got = collections.Counter((u["round"], u["arm"], u["scenario"]) for u in units)
        self.assertEqual(len(got), 3 * 2 * len(visits.EMULATOR_ONLY))
        self.assertEqual(set(got.values()), {1})
        self.assertEqual({s for _, _, s in got}, set(visits.EMULATOR_ONLY))

    def test_the_seed_orders_the_units_and_the_rounds_differ(self):
        """The same seed gives the same order; another seed, or another round, another."""
        a, b = visits.plan("s", 2, ["x", "y"]), visits.plan("t", 2, ["x", "y"])
        self.assertEqual(a, visits.plan("s", 2, ["x", "y"]))
        self.assertNotEqual(a, b)
        key = lambda r: [(u["arm"], u["scenario"]) for u in a if u["round"] == r]
        self.assertNotEqual(key(0), key(1))


STATUS = ("frame 81 of 160 · client ts · delivery view · received 160, exact 160, not exact 0, no digest 0 · routes: htj2k 160"
          " · codec htj2k · renderer X · first picture 215 ms · fill 1113 ms")


class Status(unittest.TestCase):
    def test_a_filled_page_whose_every_frame_passed_its_digest_is_exact(self):
        """The counts, the fill's end and no error are read off the product's status line."""
        s = visits.parse_status(STATUS)
        self.assertEqual((s["received"], s["exact"], s["inexact"], s["unchecked"], s["filled"], s["error"]), (160, 160, 0, 0, True, None))
        self.assertTrue(visits.exact_all(s))

    def test_a_frame_not_exact_or_unchecked_or_none_received_fails(self):
        """One frame failing its digest, one with none, or nothing received is not exact_all."""
        for text in (STATUS.replace("exact 160, not exact 0", "exact 159, not exact 1"),
                     STATUS.replace("no digest 0", "no digest 1"),
                     "frame 1 of 160 · received 0, exact 0, not exact 0, no digest 0 · filling", "", None):
            self.assertFalse(visits.exact_all(visits.parse_status(text)), text)

    def test_an_error_on_the_status_line_is_kept_and_on_demand_has_no_fill(self):
        """`error: …` ends the line when the page has one; `on demand` is no fill's end."""
        s = visits.parse_status(STATUS.replace("fill 1113 ms", "on demand · error: dial failed"))
        self.assertEqual(s["error"], "error: dial failed")
        self.assertFalse(s["filled"])


if __name__ == "__main__":
    unittest.main()
