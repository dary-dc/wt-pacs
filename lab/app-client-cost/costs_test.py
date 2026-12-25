import json
import tempfile
import unittest
from pathlib import Path

from costs import arms_own, cost, exact_page, kills, ratios, rows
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
    def test_peak_after_and_ticks_less_the_first_sample(self):
        """Peak is the largest sum, after the last; a pid in the first sample counts only its ticks since."""
        samples = [
            {"procs": [{"name": "a", "pid": 1, "pss_kb": 100, "ticks": 50}]},
            {"procs": [{"name": "a", "pid": 1, "pss_kb": 300, "ticks": 80}, {"name": "b", "pid": 2, "pss_kb": 200, "ticks": 20}]},
            {"procs": [{"name": "a", "pid": 1, "pss_kb": 150, "ticks": 90}]},
        ]
        got = cost(samples)
        self.assertEqual((got["peak_kb"], got["after_kb"], got["cpu_ticks"]), (500, 150, 60))

    def test_processes_alive_before_the_launch_are_not_the_arms(self):
        """A pid in the sample before the launch is another app's: its PSS and ticks leave every sample."""
        samples = [{"procs": [{"name": "w:apk", "pid": 4, "pss_kb": 900, "ticks": 5}]},
                   {"procs": [{"name": "w:apk", "pid": 4, "pss_kb": 900, "ticks": 9}, {"name": "a", "pid": 7, "pss_kb": 100, "ticks": 3}]}]
        got = cost(arms_own(samples, {4}))
        self.assertEqual((got["peak_kb"], got["cpu_ticks"], got["names"]), (100, 3, ["a"]))

    def test_exact_page_needs_every_frame_exact(self):
        """A page result is exact only when every frame arrived and matched, with no error."""
        self.assertTrue(exact_page({"page": {"n": 56, "received": 56, "exact": 56, "inexact": 0}}))
        self.assertFalse(exact_page({"page": {"n": 56, "received": 56, "exact": 55, "inexact": 1}}))
        self.assertFalse(exact_page({"page": {"n": 56, "received": 56, "exact": 56, "inexact": 1}}))
        self.assertFalse(exact_page({"timeout": None}))

    def test_a_fill_ended_at_the_pages_window_is_exact(self):
        """A fill the page ended at its memory window counts when every frame it took matched; one still filling does not."""
        window = {"n": 53, "received": 9, "exact": 9, "inexact": 0, "status": "frame 1 of 53 · received 9 · fill 5410 ms"}
        self.assertTrue(exact_page({"page": window}))
        self.assertFalse(exact_page({"page": {**window, "status": "frame 1 of 53 · received 9 · filling"}}))
        self.assertFalse(exact_page({"page": {**window, "exact": 8, "unchecked": 1}}))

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


class Kills(unittest.TestCase):
    SAMPLES = [{"procs": [{"name": "net.app", "pid": 10, "pss_kb": 1}, {"name": "com.web.view:sandboxed_process0:x", "pid": 11, "pss_kb": 1}]}]

    def test_a_low_memory_kill_of_an_arms_process_counts(self):
        """lmkd's killinfo of a sampled pid, and the system's am_kill in the arm's own package by any reason but a spare renderer, are kills."""
        events = ("1766610000.100  1000   600 I killinfo: [11,99001,900,800,512000,3]\n"
                  "1766610001.200  1000   700 I am_kill : [0,12,net.app:service,906,empty #17]\n")
        self.assertEqual(len(kills(events, self.SAMPLES, None)), 2)

    def test_an_am_kill_of_the_shells_sampled_web_view_counts(self):
        """The system's am_kill of a sampled web view pid counts by its pid, though its package is no arm's own."""
        events = "1766610001.200  1000   700 I am_kill : [0,11,com.web.view:sandboxed_process0:x,906,cached #9]\n"
        self.assertEqual(len(kills(events, self.SAMPLES, None)), 1)

    def test_other_processes_and_spare_renderers_are_not_kills(self):
        """Another package's kill, killinfo of an unsampled pid, a spare renderer let go, or the run's own stop is no kill."""
        events = ("1766610000.100  1000   600 I killinfo: [55,10011,900,800,512000,3]\n"
                  "1766610001.200  1000   700 I am_kill : [0,56,com.other,906,empty #17]\n"
                  "1766610002.300  1000   700 I am_kill : [0,11,com.web.view:sandboxed_process0:x,100,isolated not needed]\n"
                  "1766610003.400  1000   700 I am_kill : [0,10,net.app,905,stop net.app due to from pid 9094,118552]\n")
        self.assertEqual(kills(events, self.SAMPLES, None), [])

    def test_another_apps_web_view_process_is_no_kill(self):
        """An am_kill of a web view process that was never sampled is another app's, though it bears the sampled one's package."""
        events = "1766610001.200  1000   700 I am_kill : [0,57,com.web.view:sandboxed_process1:y,906,cached #9]\n"
        self.assertEqual(kills(events, self.SAMPLES, None), [])

    def test_the_shells_lost_renderer_counts(self):
        """The shell's own note that its renderer went is a kill, whatever the events log holds."""
        result = {"page": None, "native": {"events": ["1 load", "2 render process gone, crashed false"]}}
        self.assertEqual(kills("", self.SAMPLES, result), ["2 render process gone, crashed false"])

    def test_a_visit_reads_its_before_sample(self):
        """rows() takes the pids of a visit's before.jsonl out of its cost and its kills."""
        with tempfile.TemporaryDirectory() as out:
            d = Path(out) / "1-kept"
            d.mkdir()
            (d / "before.jsonl").write_text(json.dumps({"procs": [self.SAMPLES[0]["procs"][1]]}) + "\n")
            (d / "samples.jsonl").write_text(json.dumps(self.SAMPLES[0]) + "\n")
            (d / "visit.json").write_text(json.dumps({"order": "kept", "visit_s": 1, "result": {"page": {"n": 1, "received": 1, "exact": 1, "inexact": 0}}}))
            (d / "events.txt").write_text("1766610000.100  1000   600 I killinfo: [11,99001,900,800,512000,3]\n")
            [row] = rows(Path(out))
        self.assertEqual((row["exact"], row["killed"], row["names"]), (True, [], ["net.app"]))

    def test_a_killed_visit_is_reported_and_never_counted(self):
        """An exact visit with a kill in its events is not counted in the ratios and is named as killed."""
        with tempfile.TemporaryDirectory() as out:
            d = Path(out) / "1-kept"
            d.mkdir()
            (d / "samples.jsonl").write_text(json.dumps(self.SAMPLES[0]) + "\n")
            page = {"n": 1, "received": 1, "exact": 1, "inexact": 0}
            (d / "visit.json").write_text(json.dumps({"order": "kept", "visit_s": 1, "result": {"page": page}}))
            (d / "events.txt").write_text("1766610000.100  1000   600 I killinfo: [11,99001,900,800,512000,3]\n")
            [row] = rows(Path(out))
        self.assertEqual((row["exact"], len(row["killed"])), (False, 1))


if __name__ == "__main__":
    unittest.main()
