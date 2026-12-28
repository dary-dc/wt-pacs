"""read.py's claims, on made-up samples: python3 -I lab/page-whole/phone/read_test.py"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import frames  # noqa: E402
import read  # noqa: E402


def stat(pid, name, t, rss=1000):
    """A /proc stat line with utime t, stime 0 and rss pages; the name may hold spaces and parentheses."""
    return f"{pid} ({name}) S 1 1 1 0 -1 0 0 0 0 0 {t} 0 0 0 20 0 1 0 0 0 {rss}"


def sample(ms, procs, softirq=0):
    lines = [f"D {ms} {ms / 1000 - 100}"]
    for pid, name, t, threads in procs:
        lines.append(f"P {pid} {name}")
        lines.append(stat(pid, name[:15], t))
        lines += [stat(tid, tname, tt) for tid, tname, tt in threads]
    lines.append(f"C cpu  1 2 3 4 5 6 {softirq} 0 0 0")
    return "\n".join(lines)


APP, RENDERER = "net.wtpacs.pagewhole", "com.google.android.webview:sandboxed_process0:org.chromium.content.app.Svc0:10_0"


class Read(unittest.TestCase):
    def test_a_window_counts_the_ticks_between_its_bounds_linearly(self):
        """Two samples 1 s apart, 100 ticks between: a half-second window inside them holds 50 ticks, 0.5 s."""
        ss = read.samples(sample(0, [(10, APP, 100, [])]) + "\n" + sample(1000, [(10, APP, 200, [])]))
        got = read.processor(ss, 250, 750, read.grouping("journal", APP, "com.chrome.beta"))
        self.assertEqual(got, {"app": 0.5})

    def test_a_process_that_starts_inside_the_window_counts_from_zero(self):
        """The renderer first seen at 1 s with 30 ticks started after the window's start: all 30 are the window's."""
        ss = read.samples(sample(0, [(10, APP, 0, [])]) + "\n" + sample(1000, [(10, APP, 0, []), (11, RENDERER, 30, [])]))
        got = read.processor(ss, 0, 1000, read.grouping("journal", APP, "com.chrome.beta", read.own_renderers(ss, APP)))
        self.assertEqual(got, {"app": 0.0, "renderer": 0.3})

    def test_a_process_seen_before_the_window_counts_only_its_rise(self):
        """Present from the first sample with 500 ticks, it is not charged those to a window that starts there."""
        ss = read.samples(sample(0, [(10, APP, 500, [])]) + "\n" + sample(1000, [(10, APP, 520, [])]))
        self.assertEqual(read.processor(ss, 0, 1000, read.grouping("journal", APP, "x")), {"app": 0.2})

    def test_paint_threads_are_summed_by_name_and_others_left_out(self):
        """Two RenderThread-named threads and Chrome_InProcGp count; a thread named otherwise does not."""
        threads0 = [(20, "RenderThread", 0), (21, "Chrome_InProcGp", 0), (22, "Binder:1_2", 0)]
        threads1 = [(20, "RenderThread", 10), (21, "Chrome_InProcGp", 40), (22, "Binder:1_2", 90)]
        ss = read.samples(sample(0, [(10, APP, 0, threads0)]) + "\n" + sample(1000, [(10, APP, 140, threads1)]))
        self.assertEqual(read.threads(ss, 0, 1000), {"RenderThread": 0.1, "Chrome_InProcGp": 0.4})

    def test_the_browser_is_split_into_its_main_gpu_and_renderer(self):
        g = read.grouping("browser", APP, "com.chrome.beta")
        self.assertEqual([g("com.chrome.beta"), g("com.chrome.beta:privileged_process0"), g("com.chrome.beta:sandboxed_process0:x"),
                          g("com.chrome.dev"), g(APP)], ["browser", "gpu", "renderer", None, None])

    def test_each_arm_is_proved_by_what_carried_its_bytes(self):
        """Each arm's own evidence proves it."""
        journal = {"link": "journal", "ringCounts": {"written": 9}, "postedArrays": 0, "asked": "app"}
        port = {"link": "messages", "ringCounts": None, "postedArrays": 56, "asked": "port"}
        ws = {"asked": "ws", "postedArrays": 0}
        wt = {"asked": "wt", "postedArrays": 0}
        opened = ["1 session 1 opened"]
        self.assertTrue(read.proved("journal", journal, opened, {}, None, "b"))
        self.assertTrue(read.proved("burn", journal, opened, {}, None, "b"))
        self.assertTrue(read.proved("port", port, opened, {}, None, "b"))
        self.assertTrue(read.proved("ws", ws, opened, {}, None, "b"))
        self.assertTrue(read.proved("wt", wt, [], {"overWebSocket": 0}, None, "b"))
        self.assertTrue(read.proved("browser", {}, [], {"overWebSocket": 0}, "com.chrome.beta", "com.chrome.beta"))

    def test_mutants_another_arms_evidence_under_a_label_is_not_proved(self):
        """The port's evidence under journal, the loopback socket's under wt, another channel answering: none proved."""
        port = {"link": "messages", "ringCounts": None, "postedArrays": 56, "asked": "port"}
        self.assertFalse(read.proved("journal", port, ["s opened"], {}, None, "b"))
        self.assertFalse(read.proved("wt", {"asked": "ws"}, ["1 session 1 opened"], {}, None, "b"))
        self.assertFalse(read.proved("ws", {"asked": "wt"}, [], {}, None, "b"))
        self.assertFalse(read.proved("port", {"link": "journal", "ringCounts": {"written": 3}, "postedArrays": 4}, [], {}, None, "b"))
        self.assertFalse(read.proved("browser", {}, [], {"overWebSocket": 0}, "com.chrome.dev", "com.chrome.beta"))

    def test_the_wire_tells_the_apps_raw_quic_from_the_pages_webtransport(self):
        """wt offered h3 alone; a relayed arm wt-pacs/1; each the other's capture is refused."""
        self.assertTrue(read.on_the_wire("wt", {"h3": 1}))
        self.assertTrue(read.on_the_wire("journal", {"wt-pacs/1": 1}))
        self.assertFalse(read.on_the_wire("wt", {"wt-pacs/1": 1, "h3": 1}))
        self.assertFalse(read.on_the_wire("ws", {"h3": 1}))

    def test_a_visit_is_exact_only_when_no_frame_failed_or_went_unchecked(self):
        self.assertTrue(read.all_exact({"htj2k": {"true": 56, "false": 0, "unchecked": 0}}, 56))
        self.assertFalse(read.all_exact({"htj2k": {"true": 55, "false": 1, "unchecked": 0}}, 55))
        self.assertFalse(read.all_exact({"htj2k": {"true": 55, "false": 0, "unchecked": 1}}, 55))
        self.assertFalse(read.all_exact({"htj2k": {"true": 50, "false": 0, "unchecked": 0}}, 56))
        self.assertFalse(read.all_exact(None, 1))

    def test_the_sensitivity_line_compares_the_burn_arms_excess_with_the_burn_thread(self):
        """burn − journal is 1.0 s in the idle part while the burn thread spent 0.9 s: the largest error is 0.1."""
        def row(arm, idle_s, burn_s):
            return {"round": 1, "arm": arm, "visit": "whole", "counted": True, "misses": [],
                    "idle": {"processor": {"app": idle_s}, "burn": burn_s, "peak_rss_mib": 0}}
        lines = read.table([row("journal", 2.0, 0), row("burn", 3.0, 0.9)])
        self.assertIn("sensitivity, idle s: known 0.900, seen 1.000; largest error 0.100: the smallest difference resolved", lines)

    def test_the_sensitivity_pairs_each_burn_visit_with_journal_in_its_own_round(self):
        """journal missed in round 1; burn knew 0.5 s then 1.0 s, each seen 1.0 s over journal: round 2 alone, error 0."""
        def row(round_, arm, idle_s, burn_s):
            return {"round": round_, "arm": arm, "visit": "whole", "counted": True, "misses": [],
                    "idle": {"processor": {"app": idle_s}, "burn": burn_s, "peak_rss_mib": 0}}
        missed = {**row(1, "journal", 2.0, 0), "misses": ["not exact"]}
        lines = read.table([missed, row(1, "burn", 3.0, 0.5), row(2, "journal", 2.0, 0), row(2, "burn", 3.0, 1.0)])
        self.assertIn("sensitivity, idle s: known 1.000, seen 1.000; largest error 0.000: the smallest difference resolved", lines)

    def test_the_fill_has_a_delta_a_gib_and_the_first_outcome_needs_it_under_the_port_gap(self):
        """The burn thread's 1.0 s over 0.25 GiB is 4 s a GiB known; seen 2 s a GiB, δ 2.0 resolves the 2.8 gap; seen 0.5, δ 3.5 does not."""
        def row(arm, per_gib, burn_s):
            return {"round": 1, "arm": arm, "visit": "cost", "counted": True, "misses": [], "gib": 0.25,
                    "fill": {"processor": {}, "processor_per_gib": per_gib, "burn": burn_s, "peak_rss_mib": 0}}
        lines = read.table([row("journal", 30.0, 0), row("burn", 32.0, 1.0)])
        self.assertIn("sensitivity, fill s a GiB: known 4.000, seen 2.000; largest error 2.000: the smallest difference resolved", lines)
        self.assertIn("the decision's first row, port against journal, fill s a GiB: resolved (δ 2.000 against the predicted gap 2.8)", lines)
        lines = read.table([row("journal", 30.0, 0), row("burn", 30.5, 1.0)])
        self.assertIn("the decision's first row, port against journal, fill s a GiB: not resolved at this size "
                      "(δ 3.500 against the predicted gap 2.8)", lines)

    def test_another_apps_web_view_renderer_is_not_the_apps(self):
        """A renderer hosted by pid 77, not the app's 10, is left out; the app's own (…:10_0) is its renderer."""
        foreign = "com.google.android.webview:sandboxed_process0:org.chromium.content.app.Svc1:77_0"
        ss = read.samples(sample(0, [(10, APP, 0, []), (11, RENDERER, 0, []), (78, foreign, 0, [])]) + "\n"
                          + sample(1000, [(10, APP, 10, []), (11, RENDERER, 20, []), (78, foreign, 40, [])]))
        got = read.processor(ss, 0, 1000, read.grouping("journal", APP, "com.chrome.beta", read.own_renderers(ss, APP)))
        self.assertEqual(got, {"app": 0.1, "renderer": 0.2})

    def test_a_browser_visit_with_no_package_answering_is_not_proved(self):
        """No package.json (no browser answered on the kit's socket): the browser arm is a miss, not proved by default."""
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "1-browser-cost"
            d.mkdir()
            (d / "samples.txt").write_text(sample(0, [(10, "com.chrome.beta", 0, [])]) + "\n" + sample(1000, [(10, "com.chrome.beta", 5, [])]))
            (d / "launch.txt").write_text("T0 0\n")
            (d / "result.json").write_text('{"startedAt": 0, "endedAt": 1000, "bytes": 1073741824, "exact": {"htj2k": {"true": 1}}}')
            row = read.visit_row(d, 1, APP, "com.chrome.beta")
            self.assertFalse(row["proved"])
            self.assertIn("arm not proved", row["misses"])
            (d / "package.json").write_text('{"package": "com.chrome.beta"}')
            self.assertTrue(read.visit_row(d, 1, APP, "com.chrome.beta")["proved"])


BROWSER_LAYER = "SurfaceView[org.chromium.chrome/org.chromium.chrome.browser.ChromeTabbedActivity](BLAST)#144"


def timeline(present, name, kind="Late Present", process="system_server", ready=None):
    """An app layer's timeline frame: `present` its display frame's end (None: no display frame), `ready` the app's own end."""
    return {"present": present, "ready": present if ready is None else ready, "layer_name": name, "present_type": kind,
            "jank_type": "None", "process": process}


class Frames(unittest.TestCase):
    def test_a_layer_the_timeline_misses_is_read_from_the_tracers_presents(self):
        """The browser's page layer with one bufferless timeline frame and three buffer presents: three shown, all untimed."""
        f = frames.frames([timeline(100_000_000, "TX - " + BROWSER_LAYER)],
                          [{"present": t, "layer_name": BROWSER_LAYER} for t in (100_300_000, 116_900_000, 133_600_000)])
        self.assertEqual((f["frames"], f["untimed"], f["late"]), (3, 3, 0))
        self.assertEqual(f["layers"], {BROWSER_LAYER: 3})

    def test_a_layer_both_sources_saw_is_read_once_from_the_timeline(self):
        """An app window's two frames in the timeline and two in the tracer, 2 to 20 ms apart: two frames, typed by the timeline."""
        window = "net.wtpacs.pagewhole/net.wtpacs.pagewhole.MainActivity#341"
        f = frames.frames([timeline(200_000_000, "TX - " + window, "On-time Present", APP), timeline(216_000_000, "TX - " + window)],
                          [{"present": t, "layer_name": window} for t in (202_000_000, 236_000_000)])
        self.assertEqual((f["frames"], f["untimed"], f["late"]), (2, 0, 1))
        self.assertEqual(f["processes"], [APP, "system_server"])

    def test_each_layer_takes_its_own_source(self):
        """The window from the timeline and the page's SurfaceView from the tracer, in one visit: both layers counted."""
        window = "org.chromium.chrome/org.chromium.chrome.browser.ChromeTabbedActivity#137"
        f = frames.frames([timeline(t, "TX - " + window) for t in (1, 2)] + [timeline(3, "TX - " + BROWSER_LAYER)],
                          [{"present": 4, "layer_name": window}] + [{"present": t, "layer_name": BROWSER_LAYER} for t in (5, 6)])
        self.assertEqual(f["layers"], {window: 2, BROWSER_LAYER: 2})
        self.assertEqual([s[0] for s in f["shown"]], [1, 2, 5, 6])


    def test_a_timeline_frame_is_shown_at_its_display_frames_end_not_when_the_app_had_it_ready(self):
        """An app frame ready at 200 ms whose display frame ends at 217 ms: shown at 217, the display's present."""
        window = "net.wtpacs.pagewhole/net.wtpacs.pagewhole.MainActivity#341"
        f = frames.frames([timeline(217_000_000, "TX - " + window, ready=200_000_000)], [])
        self.assertEqual([s[0] for s in f["shown"]], [217_000_000])

    def test_a_dropped_frame_or_one_with_no_display_frame_is_named_not_shown(self):
        """Three timeline frames, one dropped and one with no display frame: one shown, the other two listed at their ready time."""
        window = "net.wtpacs.pagewhole/net.wtpacs.pagewhole.MainActivity#341"
        f = frames.frames([timeline(217_000_000, "TX - " + window, ready=200_000_000),
                           timeline(233_000_000, "TX - " + window, "Dropped Frame", ready=216_000_000),
                           timeline(None, "TX - " + window, ready=232_000_000)], [])
        self.assertEqual((f["frames"], f["late"], f["dropped"], f["no_display"]), (1, 1, 1, 1))
        self.assertEqual(f["not_shown"], [[216_000_000, "Dropped Frame"], [232_000_000, "No display frame"]])


if __name__ == "__main__":
    unittest.main()
