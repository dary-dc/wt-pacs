#!/usr/bin/env python3
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from round_read import device, judged, measure, pairs, read, reduce, view  # noqa: E402

ROUND1 = Path(__file__).resolve().parents[2] / "docs/phone-rows/raw/2026-11-22-cell3d/round3d"


def ps(diffs, name="frame change busy"):
    return [({name: 10.0}, {name: 10.0 + d}) for d in diffs]


class RoundRead(unittest.TestCase):
    def test_round1_reads_as_published(self):
        """Round 1's rows give next-round-results.md §Cell 3's intervals; under round 2's rule busy cine is the worker's, the rest ties."""
        cell = read(ROUND1, ("3",), "-cell3")["cells"]["3"]
        m = cell["measures"]
        self.assertEqual(cell["pairs"], 24)
        self.assertEqual(m["cine busy"]["interval"], [-11, -5])
        self.assertEqual([round(x, 1) for x in m["first picture"]["interval"]], [-4.2, 27.1])
        self.assertEqual({k: v["class"] for k, v in m.items() if v["class"] != "tie"}, {"cine busy": "worker better"})
        self.assertEqual(device(m), "worker")

    def test_each_interval_lands_in_one_class(self):
        """An interval wholly past −SDM is the worker's, past +SDM the page's, inside ±SDM a tie, across ±SDM not decided."""
        self.assertEqual(measure(ps([-30] * 20), "frame change busy")["class"], "worker better")
        self.assertEqual(measure(ps([30] * 20), "frame change busy")["class"], "page better")
        self.assertEqual(measure(ps([-5, 5] * 10), "frame change busy")["class"], "tie")
        self.assertEqual(measure(ps([-30, 0] * 10), "frame change busy")["class"], "not decided")
        self.assertEqual(measure(ps([-30] * 5), "frame change busy")["class"], "not decided")

    def test_a_device_and_the_view(self):
        """A guard the page wins rejects a worker win; all ties is a tie; the phone decides, the desktop's tie never blocks it."""
        c = lambda cls: {"class": cls}
        self.assertEqual(device({"cine busy": c("worker better"), "fill": c("page better")}), "page")
        self.assertEqual(device({"cine busy": c("worker better"), "frame change busy": c("not decided"), "fill": c("tie")}), "worker")
        self.assertEqual(device({"cine busy": c("tie"), "frame change busy": c("tie"), "fill": c("tie"), "first picture": c("tie")}), "tie")
        self.assertEqual(device({"cine busy": c("tie"), "fill": c("not decided")}), "not decided")
        self.assertEqual(view("worker", "page"), "the view worker (the phone is the target); the desktop's loss to the owner")
        self.assertEqual(view("tie", "tie"), "the page view, the product's default")
        self.assertEqual(view("tie", "not decided"), "the page view, the product's default")
        self.assertEqual(view("page", "worker"), "the page view, for both")
        self.assertTrue(view("not decided", "worker").startswith("no decision"))

    def test_a_restart_reads_each_load_from_its_latest_attempt(self):
        """A load a stop cut short and `--from K` ran again: only its latest attempt's records are read, never a mix."""
        load = lambda view: {"cell": "3", "view": view, "pair": 0}
        rec = lambda step, uuid, at, ok, ms: [{"step": step, "load": uuid, "kind": "firstPicture", "at": at, "ms": ms},
                                              {"step": step, "load": uuid, "kind": "verdict", "at": at + 1, "ok": ok}]
        with tempfile.TemporaryDirectory() as d:
            run = Path(d)
            (run / "plan.json").write_text(json.dumps({"blocks": [{"loads": [load("page"), load("worker")]}]}))
            rows = rec(0, "a", 1, True, 100) + rec(1, "b", 2, True, 999)[:1] + rec(1, "c", 9, True, 150)
            (run / "beacon.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
            self.assertEqual([(p["first picture"], w["first picture"]) for p, w in pairs(run, "3")], [(100, 150)])
    def test_a_drag_is_read_from_its_moves_during_the_fill(self):
        """Cell W's drag measure is the median of the moves made while the fill ran; the moves after it are kept, not read."""
        moves = [{"ms": 10, "filling": True}, {"ms": 99, "filling": False}, {"ms": 20, "filling": True}]
        self.assertEqual(reduce([{"kind": "verdict", "ok": True}, {"kind": "drag", "moves": moves}])["drag"], 15)
        self.assertNotIn("drag", reduce([{"kind": "verdict", "ok": True}, {"kind": "drag", "moves": moves[1:2]}]))

    def test_cell_w_gives_the_device_its_drag_alone(self):
        """The guards are cell 3's (or D's): cell W's own fill and first picture, slowed by its drags, are recorded, never judged."""
        c = lambda cls: {"class": cls}
        cells = {"3": {"measures": {"cine busy": c("worker better"), "fill": c("tie")}},
                 "W": {"measures": {"drag": c("tie"), "fill": c("page better"), "first picture": c("page better")}}}
        self.assertEqual(judged(cells), {"cine busy": c("worker better"), "fill": c("tie"), "drag": c("tie")})


if __name__ == "__main__":
    unittest.main()
