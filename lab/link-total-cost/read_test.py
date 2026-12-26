"""read.py's sums on hand-made samples: python3 -B lab/link-total-cost/read_test.py"""
import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import read  # noqa: E402

PKG = "net.wtpacs.viewershell"
FILL = 3 * 1000


def proc(name, pid, ticks, pss=1024, threads=None):
    return {"name": name, "pid": pid, "ticks": ticks, "pss_kb": pss, "threads": threads or {}}


def write_visit(root, name, samples, before, page):
    d = root / name
    d.mkdir()
    (d / "samples.jsonl").write_text("".join(json.dumps(s) + "\n" for s in samples))
    (d / "before.jsonl").write_text("".join(json.dumps(s) + "\n" for s in before))
    (d / "visit.json").write_text(json.dumps({"order": "x", "visit_s": 1, "result": {"page": page}}))


def page(bytes_, fills, **kw):
    return {"bytes": bytes_, "fills": [{"ms": 1, "bytes": b} for b in fills], "failed": 0, "exact": {},
            "startedAt": 2000, "endedAt": 4000, **kw}


class Read(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "device-arms.txt").write_text("clk_tck=100\n")
        self.sbnd = self.root / "s.sbnd"
        with open(self.sbnd, "wb") as f:
            f.write(b"SBND" + struct.pack("<III", 1, 0, 3))
            for i in range(3):
                f.write(struct.pack("<QI", 52 + i * 1000, 1000))

    def tearDown(self):
        self.tmp.cleanup()

    def rows(self):
        return [read.visit_row(d, 100, read.series_bytes(self.sbnd), PKG) for d in sorted(self.root.glob("*-*-d[01]"))]

    def test_a_process_alive_before_counts_from_its_ticks_then(self):
        """The relay lives across visits: only what it spends after the launch is the arm's."""
        before = [{"t": 0, "device_ms": 0, "procs": [proc("loopback-relay", 7, 500)]}]
        samples = [{"t": 1, "device_ms": 3000, "procs": [proc("loopback-relay", 7, 600), proc(PKG, 10, 50)]}]
        write_visit(self.root, "1-port-d0", samples, before, page(FILL * 2, [FILL, FILL]))
        self.assertEqual(self.rows()[0]["visit"]["cpu_s"], 1.5)

    def test_the_server_is_read_apart_and_not_counted(self):
        """The series' server runs on the device for every arm: shown by process, left out of the sum and the peak."""
        samples = [{"t": 1, "device_ms": 1, "procs": [proc("series-server", 5, 900, pss=10 << 20), proc(PKG, 10, 100)]}]
        write_visit(self.root, "1-wt-d0", samples, [], page(FILL, [FILL]))
        r = self.rows()[0]
        self.assertEqual(r["visit"]["cpu_s"], 1.0)
        self.assertEqual(r["visit"]["by_process"]["series-server"], 9.0)
        self.assertEqual(r["peak_pss_mib"], 1.0)

    def test_the_ui_thread_and_the_renderers_main_thread_are_read_apart(self):
        """The UI thread is the app's thread whose tid is its pid; the renderers' main threads, each CrRendererMain, are
        read apart from it; a worker thread is neither; the relay's reader in the app is the thread named after the
        relay's address."""
        threads_app = {"10": [PKG[:15], 30], "11": ["0.0.1:47100/...", 20]}
        threads_r = {"20": ["CrRendererMain", 40], "21": ["DedicatedWorker", 70]}
        samples = [{"t": 1, "device_ms": 1, "procs": [proc(PKG, 10, 50, threads=threads_app),
                                                      proc("com.google.android.webview:sandboxed_process0", 20, 110, threads=threads_r)]}]
        write_visit(self.root, "1-port-d0", samples, [], page(FILL, [FILL]))
        r = self.rows()[0]["visit"]
        self.assertEqual(r["ui_thread_s"], 0.3)
        self.assertEqual(r["renderer_main_s"], 0.4)
        self.assertEqual(r["relay_reader_s"], 0.2)

    def test_the_fills_window_takes_the_samples_at_its_ends(self):
        """The fills' window: from the last sample not after the first ask to the first sample not before the last frame,
        not the last sample of the visit."""
        samples = [{"t": t, "device_ms": t, "procs": [proc(PKG, 10, k)]}
                   for t, k in [(1000, 10), (2500, 30), (3900, 90), (5000, 99), (7000, 150)]]
        write_visit(self.root, "1-ws-d1", samples, [], page(FILL, [FILL]))
        r = self.rows()[0]
        self.assertEqual(r["visit"]["cpu_s"], 1.5)
        self.assertEqual(r["fills_window"]["cpu_s"], 0.89)

    def test_a_window_that_starts_before_the_app_is_sampled_is_a_miss(self):
        """The app first seen after the first ask: its start-up would count in the window, so the visit is a miss by
        name and not counted."""
        samples = [{"t": 1, "device_ms": 1500, "procs": [proc("loopback-relay", 7, 5)]},
                   {"t": 2, "device_ms": 3000, "procs": [proc("loopback-relay", 7, 9), proc(PKG, 10, 400)]},
                   {"t": 3, "device_ms": 5000, "procs": [proc("loopback-relay", 7, 9), proc(PKG, 10, 450)]}]
        write_visit(self.root, "1-shared-d0", samples, [], page(FILL, [FILL]))
        r = self.rows()[0]
        self.assertTrue(r["window_starts_without_app"])
        self.assertTrue(r["miss"])

    def test_a_window_that_starts_with_the_app_is_counted(self):
        """The app sampled before the first ask: no miss."""
        samples = [{"t": t, "device_ms": t, "procs": [proc(PKG, 10, k)]} for t, k in [(1500, 300), (5000, 450)]]
        write_visit(self.root, "1-shared-d0", samples, [], page(FILL, [FILL]))
        r = self.rows()[0]
        self.assertFalse(r["window_starts_without_app"])
        self.assertFalse(r["miss"])

    def test_a_fill_short_of_the_series_is_a_miss(self):
        """Bytes exact: every fill brings the bundle's frames' bytes, else the visit is a miss and not counted."""
        write_visit(self.root, "1-shared-d0", [{"t": 1, "device_ms": 1, "procs": [proc(PKG, 10, 1)]}], [], page(FILL * 2 - 1, [FILL, FILL - 1]))
        self.assertTrue(self.rows()[0]["miss"])

    def test_a_frame_decoded_wrong_is_a_miss(self):
        """Decode on: a digest that did not match is a miss."""
        p = page(FILL, [FILL], exact={"wire": {"true": 2, "false": 1, "unchecked": 0}})
        write_visit(self.root, "1-wt-d1", [{"t": 1, "device_ms": 1, "procs": [proc(PKG, 10, 1)]}], [], p)
        self.assertTrue(self.rows()[0]["miss"])

    def test_the_ratio_is_to_the_same_rounds_page_transport(self):
        """Per GiB, each round's link over that round's `wt`, the median of the ratios; within 10 % is within."""
        rows = []
        for rnd, (wt, port) in enumerate([(100, 120), (100, 105), (200, 210)], 1):
            for arm, ticks in (("wt", wt), ("port", port)):
                w = {"cpu_s_per_gib": ticks / 100, "ui_thread_s": ticks / 1000, "renderer_main_s": 0.4}
                rows.append({"round": rnd, "arm": arm, "decode": False, "miss": False, "bytes": read.GIB, "peak_pss_mib": 1,
                             "visit": w, "fills_window": w})
        v = read.verdict(rows)["port decode off"]
        self.assertEqual(v["fills_window"]["ratio"], 1.05)
        self.assertEqual(v["fills_window"]["ratio_range"], [1.05, 1.2])
        self.assertTrue(v["within"])
        self.assertEqual(v["fills_window"]["ui_thread_s_per_gib"], 0.12)
        self.assertEqual(v["fills_window"]["renderer_main_s_per_gib"], 0.4)

    def test_without_wt_the_base_is_the_loopback_socket(self):
        """iOS has no `wt` arm: its ratios are to `ws`."""
        w = {"cpu_s_per_gib": 1.0, "ui_thread_s": 0, "renderer_main_s": 0}
        rows = [{"round": 1, "arm": a, "decode": True, "miss": False, "bytes": read.GIB, "peak_pss_mib": 1,
                 "visit": w, "fills_window": {**w, "cpu_s_per_gib": c}} for a, c in (("ws", 2.0), ("scheme", 3.0))]
        v = read.verdict(rows)
        self.assertEqual(v["base"], "ws")
        self.assertEqual(v["scheme decode on"]["fills_window"]["ratio"], 1.5)


if __name__ == "__main__":
    unittest.main()
