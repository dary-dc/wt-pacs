"""The iOS reader on screens, page logs and WebKit logs made by hand. Run: python3 lab/safari-hold-whose-fault/ios_summary_test.py"""
import struct
import unittest
import zlib

import ios_summary
import summary

W, H = 80, 160
VIOLET, RED, WHITE = (128, 0, 255), (255, 0, 0), (255, 255, 255)
HELD_LOG = "RemoteGraphicsContextProxy::sendSync - failed, name:RemoteImageBuffer_FlushContextSync\n"


def png_band(colour, share):
    """A white screen whose bottom `share` of rows is `colour`."""
    raw = b"".join(b"\0" + bytes(colour if y >= (1 - share) * H else WHITE) * W for y in range(H))
    chunk = lambda kind, body: struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


def png(left, right=None):
    right = right or left
    raw = b"".join(b"\0" + bytes(left) * (W // 2) + bytes(right) * (W // 2) for _ in range(H))
    chunk = lambda kind, body: struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


def page(delays_ms):
    t0 = 1_000_000
    return {"startedAt": t0, "events": [{"kind": "cleared", "step": i, "at": t0 + summary.sent_at(i) + d} for i, d in enumerate(delays_ms)]}


class Screen(unittest.TestCase):
    def test_the_step_colour_covering_the_screen_is_read(self):
        """A screen in step 7's violet reads as step 7; a white one as no step."""
        self.assertEqual((ios_summary.colour_on_screen(png(VIOLET)), ios_summary.colour_on_screen(png(WHITE))), (7, None))

    def test_a_colour_on_a_tenth_of_the_screen_is_read(self):
        """Violet on 10% of the screen, above the 5% share, reads as step 7; on 2% it reads as no step."""
        self.assertEqual((ios_summary.colour_on_screen(png_band(VIOLET, 0.1)), ios_summary.colour_on_screen(png_band(VIOLET, 0.02))), (7, None))

    def test_movement_is_read_on_the_right_half_only(self):
        """A change on the left half (the page's own canvas) is not movement; one on the right half is."""
        self.assertEqual(ios_summary.right_half_moved(png(WHITE), png(RED, WHITE)), 0)
        self.assertGreater(ios_summary.right_half_moved(png(WHITE), png(WHITE, RED)), 0.9)


class Reading(unittest.TestCase):
    def test_prompt_replies_and_the_last_colour_shown_are_clean(self):
        """Every step answered within 2 s, the last shot in step 7's colour, a clean log: prompt, shown, not held."""
        r = ios_summary.reading("smallest", [(9.0, png(RED)), (40.0, png(VIOLET))], "", page([5] * 8))
        self.assertEqual((r["prompt"], r["shown"], r["held"]), (True, True, False))

    def test_a_late_reply_is_a_hold_without_the_log(self):
        """A step answered 14 s late is held though the log names nothing."""
        r = ios_summary.reading("smallest", [(9.0, png(RED)), (40.0, png(VIOLET))], "", page([5, 5, 14000, 13500, 13000, 12500, 12000, 11500]))
        self.assertEqual((r["prompt"], r["held"]), (False, True))

    def test_a_reply_3_s_late_is_neither_held_nor_prompt(self):
        """A reply between 2 s and 5 s after its step is not a hold, nor prompt."""
        r = ios_summary.reading("smallest", [(9.0, png(VIOLET)), (40.0, png(VIOLET))], "", page([5, 5, 3000, 5, 5, 5, 5, 5]))
        self.assertEqual((r["prompt"], r["held"]), (False, False))

    def test_the_log_alone_is_a_hold(self):
        """A failed flush in the log is held though every reply was prompt."""
        r = ios_summary.reading("smallest", [(9.0, png(VIOLET)), (40.0, png(VIOLET))], HELD_LOG, page([5] * 8))
        self.assertTrue(r["held"])

    def test_last_colour_lost_before_the_end_is_not_shown(self):
        """Prompt replies with the last shot white are not shown, so not prompt."""
        r = ios_summary.reading("smallest", [(9.0, png(VIOLET)), (40.0, png(WHITE))], "", page([5] * 8))
        self.assertEqual((r["prompt"], r["shown"]), (False, False))

    def test_another_step_colour_at_the_end_is_not_shown(self):
        """The last shot in step 0's red, a step colour but not step 7's, is not shown."""
        r = ios_summary.reading("smallest", [(9.0, png(VIOLET)), (40.0, png(RED))], "", page([5] * 8))
        self.assertFalse(r["shown"])

    def test_a_missing_reply_is_a_hold(self):
        """A step the page never answered is held."""
        r = ios_summary.reading("smallest", [(9.0, png(VIOLET)), (40.0, png(VIOLET))], "", page([5] * 7))
        self.assertTrue(r["held"])

    def test_no_page_log_is_neither_held_nor_prompt_by_the_page(self):
        """Without the page's own log, held is the WebKit log's alone and the round is not prompt."""
        r = ios_summary.reading("smallest", [(9.0, png(VIOLET)), (40.0, png(VIOLET))], "", None)
        self.assertEqual((r["prompt"], r["held"]), (False, False))

    def test_a_still_worker_canvas_is_not_prompt(self):
        """three's right half unchanged between the early shots is not moving, so not prompt."""
        shots = [(2.0, png(WHITE)), (4.0, png(WHITE)), (38.0, png(WHITE)), (40.0, png(WHITE, RED))]
        self.assertFalse(ios_summary.reading("three", shots, "")["prompt"])


class Verdict(unittest.TestCase):
    def test_no_control_gives_a_verdict(self):
        """Without a control run, two held rounds of three read as holds, not void."""
        held = {"held": True, "prompt": False}
        self.assertEqual(summary.verdict([held, held, {"held": False, "prompt": True}], None), "holds")


if __name__ == "__main__":
    unittest.main()
