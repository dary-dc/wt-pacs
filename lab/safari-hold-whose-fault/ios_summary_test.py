"""The iOS reader on screens and logs made by hand. Run: python3 lab/safari-hold-whose-fault/ios_summary_test.py"""
import struct
import unittest
import zlib

import ios_summary
import summary

W, H = 80, 160
VIOLET, RED, WHITE = (128, 0, 255), (255, 0, 0), (255, 255, 255)
HELD_LOG = "RemoteGraphicsContextProxy::sendSync - failed, name:RemoteImageBuffer_FlushContextSync\n"


def png(left, right=None):
    right = right or left
    raw = b"".join(b"\0" + bytes(left) * (W // 2) + bytes(right) * (W // 2) for _ in range(H))
    chunk = lambda kind, body: struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


class Screen(unittest.TestCase):
    def test_the_step_colour_covering_the_screen_is_read(self):
        """A screen in step 7's violet reads as step 7; a white one as no step."""
        self.assertEqual((ios_summary.colour_on_screen(png(VIOLET)), ios_summary.colour_on_screen(png(WHITE))), (7, None))

    def test_movement_is_read_on_the_right_half_only(self):
        """A change on the left half (the page's own canvas) is not movement; one on the right half is."""
        self.assertEqual(ios_summary.right_half_moved(png(WHITE), png(RED, WHITE)), 0)
        self.assertGreater(ios_summary.right_half_moved(png(WHITE), png(WHITE, RED)), 0.9)


class Reading(unittest.TestCase):
    def test_last_colour_shown_early_and_kept_is_prompt(self):
        """Step 7's colour on screen by 12 s and to the end, with a clean log, is prompt, shown and not held."""
        shots = [(4.0, png(RED)), (8.0, png(VIOLET)), (40.0, png(VIOLET))]
        r = ios_summary.reading("smallest", shots, "")
        self.assertEqual((r["prompt"], r["shown"], r["held"]), (True, True, False))

    def test_a_screen_left_white_after_red_is_neither(self):
        """A screen that shows step 0 then nothing is not shown, not prompt; the log's failed flush makes it held."""
        shots = [(4.0, png(RED)), (8.0, png(WHITE)), (40.0, png(WHITE))]
        r = ios_summary.reading("smallest", shots, HELD_LOG)
        self.assertEqual((r["prompt"], r["shown"], r["held"]), (False, False, True))

    def test_last_colour_lost_before_the_end_is_neither(self):
        """Step 7's colour on screen by 12 s but gone by the last shot is not shown, so not prompt."""
        shots = [(4.0, png(RED)), (8.0, png(VIOLET)), (40.0, png(WHITE))]
        r = ios_summary.reading("smallest", shots, "")
        self.assertEqual((r["prompt"], r["shown"]), (False, False))

    def test_last_colour_shown_only_late_is_not_prompt(self):
        """Step 7's colour appearing only after 12 s is shown but not prompt."""
        shots = [(4.0, png(RED)), (8.0, png(RED)), (30.0, png(VIOLET))]
        r = ios_summary.reading("smallest", shots, "")
        self.assertEqual((r["prompt"], r["shown"]), (False, True))

    def test_a_still_worker_canvas_is_not_prompt(self):
        """three's right half unchanged between shots is not moving, so not prompt."""
        shots = [(2.0, png(WHITE)), (4.0, png(WHITE)), (6.0, png(WHITE)), (38.0, png(WHITE)), (40.0, png(WHITE, RED))]
        r = ios_summary.reading("three", shots, "")
        self.assertFalse(r["prompt"])


class Verdict(unittest.TestCase):
    def test_no_control_gives_a_verdict(self):
        """Without a control run, two held rounds of three read as holds, not void."""
        held = {"held": True, "prompt": False}
        self.assertEqual(summary.verdict([held, held, {"held": False, "prompt": True}], None), "holds")


if __name__ == "__main__":
    unittest.main()
