import unittest

import json
import tempfile
from pathlib import Path

from costs import before_launch, cost, exact_page, ratios
from sample import processes, ticks


class Sample(unittest.TestCase):
    def test_processes_keeps_only_the_arms_by_name_prefix(self):
        """Only `proc` lines whose name starts with a prefix count, each with its pid and PSS."""
        meminfo = "time,1,2\nproc,fore,net.app,10,5000,N/A,a\nproc,cached,com.web.view:sandboxed_process0:x,11,700,N/A,e\nproc,native,surfaceflinger,3,900,N/A,e\n"
        got = processes(meminfo, ["net.app", "com.web.view"])
        self.assertEqual(sorted(got), [10, 11])
        self.assertEqual(got[11]["pss_kb"], 700)

    def test_ticks_reads_utime_and_stime_after_a_name_with_spaces(self):
        """utime and stime are fields 14 and 15 counted past the last `)`, whatever the name holds."""
        stat = "42 (a) b (c) S 1 2 3 4 5 6 7 8 9 10 70 30 0 0"
        self.assertEqual(ticks(stat), 100)


class Cost(unittest.TestCase):
    def test_peak_after_and_ticks_less_before_the_launch(self):
        """Peak is the largest sum, after the last; a pid running before the launch counts only its ticks since, any other from zero."""
        samples = [
            {"procs": [{"name": "a", "pid": 1, "pss_kb": 100, "ticks": 50}]},
            {"procs": [{"name": "a", "pid": 1, "pss_kb": 300, "ticks": 80}, {"name": "b", "pid": 2, "pss_kb": 200, "ticks": 20}]},
            {"procs": [{"name": "a", "pid": 1, "pss_kb": 150, "ticks": 90}]},
        ]
        got = cost(samples, {1: 50})
        self.assertEqual((got["peak_kb"], got["after_kb"], got["cpu_ticks"]), (500, 150, 60))
        self.assertEqual(cost(samples, {})["cpu_ticks"], 110)

    def test_a_launch_caught_by_the_first_sample_keeps_its_ticks(self):
        """Without a pre-launch sample, the arm's own package counts from zero and the provider's processes from the first sample."""
        samples = [
            {"procs": [{"name": "net.wtpacs.composeapp", "pid": 7, "pss_kb": 1, "ticks": 207},
                       {"name": "com.google.android.webview:webview_service", "pid": 3, "pss_kb": 1, "ticks": 6}]},
            {"procs": [{"name": "net.wtpacs.composeapp", "pid": 7, "pss_kb": 1, "ticks": 450},
                       {"name": "com.google.android.webview:webview_service", "pid": 3, "pss_kb": 1, "ticks": 9}]},
        ]
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(before_launch(Path(d), "compose", samples), {3: 6})
            (Path(d) / "before.jsonl").write_text(json.dumps({"procs": [{"name": "x", "pid": 3, "pss_kb": 1, "ticks": 5}]}) + "\n")
            self.assertEqual(before_launch(Path(d), "compose", samples), {3: 5})

    def test_exact_page_needs_every_frame_exact(self):
        """A page result is exact only when every frame arrived and matched, with no error."""
        self.assertTrue(exact_page({"page": {"n": 56, "received": 56, "exact": 56, "inexact": 0}}))
        self.assertFalse(exact_page({"page": {"n": 56, "received": 56, "exact": 55, "inexact": 1}}))
        self.assertFalse(exact_page({"timeout": None}))

    def test_ratios_pair_rounds_and_skip_misses(self):
        """A round counts only where both arms were exact; the median is over those rounds."""
        rows = [
            {"round": 1, "arm": "compose", "exact": True, "peak_kb": 100, "after_kb": 100, "cpu_ticks": 10},
            {"round": 1, "arm": "kept", "exact": True, "peak_kb": 200, "after_kb": 150, "cpu_ticks": 20},
            {"round": 2, "arm": "compose", "exact": True, "peak_kb": 100, "after_kb": 100, "cpu_ticks": 10},
            {"round": 2, "arm": "kept", "exact": False, "peak_kb": 900, "after_kb": 900, "cpu_ticks": 90},
        ]
        got = ratios(rows)["kept/compose peak_kb"]
        self.assertEqual((got["rounds"], got["median"]), (1, 2.0))


if __name__ == "__main__":
    unittest.main()
