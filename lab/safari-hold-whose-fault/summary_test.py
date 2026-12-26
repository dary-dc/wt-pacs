"""The verdict reader on rows written by hand. Run: python3 lab/safari-hold-whose-fault/summary_test.py"""
import unittest
from pathlib import Path

import summary

HELD = {"logged": True, "late": True, "prompt": False, "held": True, "shown": False}
CLEAN = {"logged": False, "late": False, "prompt": True, "held": False, "shown": True}


def smallest_row(delays_ms, colour_mean, log):
    t0 = 1_000_000
    events = [{"kind": "ready"}] + [{"kind": "cleared", "step": i, "at": t0 + summary.sent_at(i) + d} for i, d in enumerate(delays_ms)]
    return {"arm": "smallest", "order": 0, "firstStepAt": t0, "page": {"events": events}, "shots": [{"mean": colour_mean, "file": "x-end.png"}], "log": log}


class Reading(unittest.TestCase):
    def test_a_step_answered_late_is_a_hold_without_the_log(self):
        """A reply 15 s after its step is read as held even when the log names nothing."""
        r = summary.reading(smallest_row([5, 5, 15000, 9000, 8500, 8000, 7500, 7000], [0, 0, 0], {}), Path("."))
        self.assertTrue(r["held"] and r["late"] and not r["logged"])

    def test_prompt_steps_and_the_last_colour_shown_are_clean(self):
        """Every step within 2 s and the screen showing the last step's colour reads as not held and shown."""
        r = summary.reading(smallest_row([5] * 8, [128, 0, 255], {"unresponsive": 0, "flushFailed": 0}), Path("."))
        self.assertEqual((r["held"], r["prompt"], r["shown"]), (False, True, True))

    def test_a_screen_left_on_an_older_colour_is_not_shown(self):
        """The screen showing step 2's blue, not step 7's violet, is read as not shown."""
        r = summary.reading(smallest_row([5] * 8, [0, 0, 255], {}), Path("."))
        self.assertFalse(r["shown"])

    def test_the_log_alone_is_a_hold(self):
        """A GPU process logged unresponsive in the round is a hold though every step was answered."""
        r = summary.reading(smallest_row([5] * 8, [128, 0, 255], {"unresponsive": 1, "flushFailed": 1}), Path("."))
        self.assertTrue(r["held"])

    def test_either_log_name_alone_is_a_hold(self):
        """A failed flush logged alone is a hold, and so is an unresponsive GPU process logged alone."""
        for log in ({"flushFailed": 1}, {"unresponsive": 1}):
            self.assertTrue(summary.reading(smallest_row([5] * 8, [128, 0, 255], log), Path("."))["held"], log)

    def test_late_means_over_5_s(self):
        """A reply 5.5 s after its step is late; one 4.5 s after it is not."""
        late = summary.reading(smallest_row([5, 5, 5500, 5, 5, 5, 5, 5], [128, 0, 255], {}), Path("."))
        early = summary.reading(smallest_row([5, 5, 4500, 5, 5, 5, 5, 5], [128, 0, 255], {}), Path("."))
        self.assertEqual((late["late"], early["late"]), (True, False))

    def test_a_missing_reply_is_late(self):
        """A step never answered is late."""
        r = summary.reading(smallest_row([5] * 7, [128, 0, 255], {}), Path("."))
        self.assertTrue(r["late"] and not r["prompt"])


class Verdict(unittest.TestCase):
    def test_holds_with_two_of_three(self):
        """Two held rounds of three, with a control that held, read as holds."""
        self.assertEqual(summary.verdict([HELD, HELD, CLEAN], [HELD, HELD, HELD]), "holds")

    def test_does_not_hold_only_when_every_round_is_clean(self):
        """No hold in any round, each prompt and shown, reads as does not hold; one hold makes it unclear."""
        self.assertEqual(summary.verdict([CLEAN, CLEAN, CLEAN], [HELD, HELD, CLEAN]), "does not hold")
        self.assertEqual(summary.verdict([CLEAN, HELD, CLEAN], [HELD, HELD, HELD]), "unclear")

    def test_clean_but_not_shown_is_unclear(self):
        """Prompt replies with the screen left on another colour are not a clean round."""
        self.assertEqual(summary.verdict([CLEAN, CLEAN, {**CLEAN, "shown": False}], [HELD, HELD, HELD]), "unclear")

    def test_a_control_that_did_not_hold_voids_the_image(self):
        """Without the positive control holding in two rounds, no verdict is given."""
        self.assertTrue(summary.verdict([HELD, HELD, HELD], [HELD, CLEAN, CLEAN]).startswith("void"))


if __name__ == "__main__":
    unittest.main()
