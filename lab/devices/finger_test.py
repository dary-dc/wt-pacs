#!/usr/bin/env python3
"""finger.py: the slice a finger's moves should reach, and a gesture's record judged from what the page and the view worker kept."""
import unittest

import finger


def kept(shows, paints, end, refreshes=(), errors=()):
    return {"shows": [[i, t, False] for i, t in shows], "paints": [[i, d, 1.0, "wire"] for i, d in paints],
            "refreshes": list(refreshes), "errors": list(errors), "state": end}


def rest(i, said=None):
    return {"current": i, "shown": i, "said": i if said is None else said}


class Reach(unittest.TestCase):
    def test_eight_px_is_one_slice_and_a_part_carries_on(self):
        self.assertEqual(finger.reach(5, 50, [0, 4, 12, 20]), 7)

    def test_it_stops_at_the_last_slice_and_a_push_past_it_is_dropped(self):
        self.assertEqual(finger.reach(45, 50, [0, 100, 300, 292]), 48)

    def test_it_stops_at_the_first_slice_and_never_wraps(self):
        self.assertEqual(finger.reach(2, 50, [0, -400, -392]), 1)


class Judge(unittest.TestCase):
    def test_every_slice_asked_in_turn_and_the_line_on_the_painted_one_is_as_designed(self):
        r = finger.judge(kept([(1, 0), (2, 16), (3, 33)], [(1, 20), (2, 40), (3, 60)], rest(3)), 0, {"slice": 3})
        self.assertEqual((r["verdict"], r["passedByGesture"], r["waitMs"]["longest"]), ("as designed", [], 27))

    def test_a_slice_passed_by_the_gesture_itself_is_not_as_designed(self):
        r = finger.judge(kept([(2, 0), (4, 16)], [(2, 20), (4, 40)], rest(4)), 0, {"slice": 4})
        self.assertEqual((r["verdict"], r["passedByGesture"]), ("not as designed", [(0, 2), (2, 4)]))

    def test_a_line_that_names_another_slice_than_the_painted_one_is_not_as_designed(self):
        r = finger.judge(kept([(1, 0)], [(1, 20)], rest(1, said=2)), 0, {"slice": 1})
        self.assertEqual(r["verdict"], "not as designed")

    def test_a_slice_shown_that_is_not_where_the_hand_stopped_is_not_as_designed(self):
        r = finger.judge(kept([(1, 0)], [(1, 20)], rest(1)), 0, {"slice": 2})
        self.assertIn("the hand reached slice 3", r["why"][0])

    def test_slices_asked_and_never_painted_are_counted_not_judged(self):
        r = finger.judge(kept([(1, 0), (2, 16), (3, 33)], [(1, 20), (3, 60)], rest(3)), 0, {"slice": 3})
        self.assertEqual((r["verdict"], r["askedNeverPainted"]), ("as designed", [2]))

    def test_a_page_error_is_not_as_designed(self):
        r = finger.judge(kept([], [], rest(0), errors=["frame 3: lost"]), 0, {})
        self.assertEqual(r["verdict"], "not as designed")

    def test_a_gesture_that_cannot_run_says_so(self):
        r = finger.judge(kept([], [], rest(0)), 0, {"skip": "no pair"})
        self.assertEqual((r["verdict"], r["why"]), ("not run", ["no pair"]))


if __name__ == "__main__":
    unittest.main()
