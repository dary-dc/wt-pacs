"""The refusal counter on logs written by hand. Run: python3 lab/safari-hold-whose-fault/surface_refusals_test.py"""
import tempfile
import unittest
from pathlib import Path

import surface_refusals

REFUSAL = "E com.apple.WebKit.WebContent[1:2] (IOSurface) IOSurface creation failed. IOSurface open failed: e00002e2  (likely sandbox violation)"
FLUSH = "E com.apple.WebKit.WebContent[1:2] RemoteGraphicsContextProxy::sendSync - failed, name:RemoteImageBuffer_FlushContextSync"
OTHER_SURFACE = "com.apple.WebKit.GPU[3:4] (IOSurface) IOSurface created 512x512"
FORWARDED = "Df Safari Technology Preview[5:6] [com.apple.WebKit:Process] WebContent[7]: GPUProcessConnection::create(16)"


class Counts(unittest.TestCase):
    def test_only_the_refusal_is_counted_as_refused(self):
        """Two refusals among another IOSurface line and a failed flush count 2 refused, 1 flush, none unresponsive."""
        c = surface_refusals.counts("\n".join([REFUSAL, OTHER_SURFACE, FLUSH, REFUSAL]))
        self.assertEqual((c["refused"], c["flushFailed"], c["unresponsive"], c["cut"]), (2, 1, 0, False))

    def test_a_log_at_the_kept_limit_is_cut(self):
        """A log of 400 lines is marked cut, so its counts are lower bounds; one of 399 is not."""
        self.assertTrue(surface_refusals.counts("\n".join([REFUSAL] * 400))["cut"])
        self.assertFalse(surface_refusals.counts("\n".join([REFUSAL] * 399))["cut"])


    def test_lines_the_browser_forwards_are_the_web_content_process_lines(self):
        """A web content line forwarded through the browser's process counts as the web content process's; a GPU line not."""
        self.assertEqual(surface_refusals.counts(FORWARDED)["webContent"], 1)
        self.assertEqual(surface_refusals.counts(OTHER_SURFACE)["webContent"], 0)


class Rounds(unittest.TestCase):
    def test_an_arm_with_a_hyphen_keeps_its_name_and_rounds_come_in_order(self):
        """`worker-bitmap-10-log.txt` reads as arm worker-bitmap, order 10, after order 3."""
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "stacks").mkdir()
            (Path(t) / "stacks" / "worker-bitmap-10-log.txt").write_text(REFUSAL + "\n")
            (Path(t) / "stacks" / "smallest-3-log.txt").write_text("")
            self.assertEqual([(a, o) for a, o, _ in surface_refusals.rounds(Path(t))], [("smallest", 3), ("worker-bitmap", 10)])


if __name__ == "__main__":
    unittest.main()
