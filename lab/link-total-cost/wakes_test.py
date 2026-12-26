"""wakes.py's readings on hand-made visits: python3 -B lab/link-total-cost/wakes_test.py"""
import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wakes  # noqa: E402

PKG = wakes.PACKAGE
FILL = 3 * 1000


def proc(name, pid, ticks, threads):
    return {"name": name, "pid": pid, "ticks": ticks, "pss_kb": 1024, "threads": threads}


def write_visit(root, name, end_threads, asks, posted, cpu=100):
    d = root / name
    d.mkdir()
    start = {"t": 0, "device_ms": 1000, "procs": [proc(PKG, 10, 0, {"10": ["wtpacs.viewer", 0]}),
                                                  proc("sandboxed_process0", 20, 0, {"20": ["CrRendererMain", 0]})]}
    end = {"t": 1, "device_ms": 5000, "procs": [proc(PKG, 10, cpu, {"10": ["wtpacs.viewer", end_threads[0]], "11": ["carrier", 30]}),
                                                proc("sandboxed_process0", 20, 0, {"20": ["CrRendererMain", end_threads[1]]})]}
    (d / "samples.jsonl").write_text(json.dumps(start) + "\n" + json.dumps(end) + "\n")
    (d / "before.jsonl").write_text("")
    page = {"bytes": FILL * 2, "fills": [{"ms": 1, "bytes": FILL}] * 2, "failed": 0, "exact": {}, "startedAt": 1000, "endedAt": 5000,
            "asks": [{"ms": m, "bytes": 1000} for m in asks], "asksWanted": 3}
    (d / "visit.json").write_text(json.dumps({"order": "x", "visit_s": 1, "result": {"page": page, "posted": posted}}))


class Wakes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.sbnd = self.root / "s.sbnd"
        with open(self.sbnd, "wb") as f:
            f.write(b"SBND" + struct.pack("<III", 1, 0, 3))
            for i in range(3):
                f.write(struct.pack("<QI", 52 + i * 1000, 1000))

    def tearDown(self):
        self.tmp.cleanup()

    def rows(self):
        return [wakes.visit_row(d, 100, FILL) for d in sorted(self.root.glob("*-*-d[01]"))]

    def test_the_ui_thread_and_the_renderers_main_thread_are_read_apart(self):
        """Each main thread its own number, the carrier's thread in neither."""
        write_visit(self.root, "1-journal-d0", (40, 7), [1, 2, 3], {"texts": 4, "bytes": 0})
        w = self.rows()[0]["fills_window"]
        self.assertEqual((w["ui_s"], w["renderer_main_s"]), (0.4, 0.07))

    def test_the_posted_texts_and_the_asked_frames_wait_are_a_visits(self):
        """Texts posted a GiB from the shell's count, and the median of the asks' waits."""
        write_visit(self.root, "1-journal-d0", (0, 0), [5, 1, 3], {"texts": 6, "bytes": 2})
        r = self.rows()[0]
        self.assertEqual(r["texts_per_gib"], round(6 / (FILL * 2 / wakes.read.GIB)))
        self.assertEqual(r["ask_ms"], 3)

    def test_a_visit_short_of_its_asks_is_a_miss(self):
        """Two asks of three: the visit is not counted."""
        write_visit(self.root, "1-journal-d0", (0, 0), [1, 2], {"texts": 1, "bytes": 0})
        self.assertTrue(self.rows()[0]["miss"])

    def test_each_arm_is_held_to_the_local_socket_of_its_own_round(self):
        """The ratio is the median of each round's journal over the same round's socket."""
        for rnd, (ws, journal) in enumerate([(100, 105), (200, 230), (100, 300)], 1):
            write_visit(self.root, f"{rnd}-ws-d0", (0, 0), [1, 1, 1], {}, cpu=ws)
            write_visit(self.root, f"{rnd}-journal-d0", (0, 0), [1, 1, 1], {}, cpu=journal)
        v = wakes.verdict(self.rows())["journal decode off"]
        self.assertEqual((v["ratio_to_bar"], v["ratio_range"], v["within"]), (1.15, [1.05, 3.0], False))


if __name__ == "__main__":
    unittest.main()
