#!/usr/bin/env python3
"""finger.py: the slice a finger's moves should reach, and a gesture's record judged from what the page and the view worker kept."""
import unittest

import finger


def kept(shows, paints, end, refreshes=(), errors=()):
    """`paints` as (slice, drawn) begun 5 ms before it, or (slice, drawn, begun)."""
    return {"shows": [[i, t, False] for i, t in shows], "paints": [[p[0], p[1], 1.0, "wire", p[2] if len(p) > 2 else p[1] - 5] for p in paints],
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


class Device:
    def __init__(self, report):
        self.report, self.asked = report, None

    def shell(self, *args):
        self.asked = args
        return self.report


# `dumpsys meminfo PID`'s summary line as recent Android prints it for one process; assumed, not yet read on the owner's phone.
ONE_PROCESS = """
           TOTAL PSS:   612,345            TOTAL RSS:   801,024       TOTAL SWAP PSS:      1,204
"""


class Memory(unittest.TestCase):
    def test_the_viewer_s_own_process_is_asked_by_its_id_and_read_once(self):
        d = Device(ONE_PROCESS)
        self.assertEqual(finger.renderer_mib(d, 4242), {"pid": 4242, "pssMiB": 598, "rssMiB": 782})
        self.assertEqual(d.asked, ("dumpsys", "meminfo", "4242"))

    def test_a_report_without_the_totals_reads_as_unknown_not_zero(self):
        self.assertEqual(finger.renderer_mib(Device("No process found for: 4242\n"), 4242), {"pid": 4242, "pssMiB": None, "rssMiB": None})


class Hand(unittest.TestCase):
    def test_each_instruction_with_an_end_can_be_done_from_the_slice_the_script_sets(self):
        for n in (50, 60):
            for at, words, target in finger.HAND:
                start = at(n)
                if target is None:
                    continue
                end = target(n, start)
                if "down" in words:
                    self.assertGreater(end, start, words)
                elif "up" in words.split():
                    self.assertLess(end, start, words)
                else:
                    self.assertEqual(end, start, words)

    def test_no_drag_starts_at_the_end_it_goes_towards(self):
        for n in (50, 60):
            for at, words, _ in finger.HAND:
                if "drag" in words and "down" in words:
                    self.assertLess(at(n), n - 1, words)


class Judge(unittest.TestCase):
    def test_an_ask_overtaken_before_its_paint_began_is_passed_and_its_later_paint_is_no_wait(self):
        # Slice 1 asked at 0, slice 2 at 10 before any paint; on a later pass slice 1 is asked at 3000 and painted at 3020.
        r = finger.judge(kept([(1, 0), (2, 10), (1, 3000)], [(2, 40), (1, 3020)], rest(1)), 0, {"slice": 1})
        self.assertEqual((r["shown"], r["waitMs"]["longest"]), ([2, 3], 30))

    def test_a_paint_begun_while_its_ask_was_newest_counts_even_if_it_lands_after_the_next_ask(self):
        r = finger.judge(kept([(1, 0), (2, 10)], [(1, 25, 5), (2, 45)], rest(2)), 0, {"slice": 2})
        self.assertEqual((r["shown"], r["waitMs"]["longest"]), ([2, 2], 35))

    def test_the_picture_still_the_longest_while_the_newest_ask_is_not_yet_painted(self):
        r = finger.judge(kept([(1, 0), (2, 100), (3, 700)], [(1, 20), (3, 720)], rest(3)), 0, {"slice": 3})
        self.assertEqual(r["stillMs"], 620)

    def test_the_longest_stretch_counts_not_the_last(self):
        r = finger.judge(kept([(1, 0), (2, 10)], [(1, 500), (2, 520)], rest(2)), 0, {"slice": 2})
        self.assertEqual(r["stillMs"], 500)

    def test_an_ask_of_the_slice_already_painted_is_not_behind(self):
        r = finger.judge(kept([(1, 0), (1, 500), (2, 1000)], [(1, 20), (2, 1030)], rest(2)), 0, {"slice": 2})
        self.assertEqual(r["stillMs"], 30)

    def test_a_finger_resting_with_nothing_asked_is_not_the_picture_stuck(self):
        r = finger.judge(kept([(1, 0), (2, 2000)], [(1, 20), (2, 2030)], rest(2)), 0, {"slice": 2})
        self.assertEqual(r["stillMs"], 30)

    def test_the_times_of_asks_and_paints_are_kept_from_the_gesture_s_start(self):
        k = {**kept([(1, 1000)], [(1, 1020)], rest(1)), "since": 990}
        r = finger.judge(k, 0, {"slice": 1})
        self.assertEqual((r["asks"], r["paints"]), ([[1, 10]], [[1, 25, 30]]))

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
