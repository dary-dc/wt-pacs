#!/usr/bin/env python3
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from round_read import device, measure, pairs, read, view  # noqa: E402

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

    def test_a_restart_reads_the_rest_alone_from_k(self):
        """After a stop at load K, a record the first run left for K is not mixed with the rest's run of it."""
        load = lambda view: {"cell": "3", "view": view, "pair": 0}
        rec = lambda step, ok, ms: [{"step": step, "kind": "verdict", "at": 1, "ok": ok}, {"step": step, "kind": "firstPicture", "at": 2, "ms": ms}]
        with tempfile.TemporaryDirectory() as d:
            run = Path(d)
            plan = lambda loads: json.dumps({"blocks": [{"loads": loads}]})
            (run / "plan.json").write_text(plan([load("page"), load("worker")]))
            (run / "plan-rest.json").write_text(plan([load("worker")]))
            lines = lambda rs: "".join(json.dumps(r) + "\n" for r in rs)
            (run / "beacon.jsonl").write_text(lines(rec(0, True, 100) + rec(1, False, 999)))
            (run / "beacon-rest.jsonl").write_text(lines(rec(0, True, 150)))
            self.assertEqual([(p["first picture"], w["first picture"]) for p, w in pairs(run, "3")], [(100, 150)])


if __name__ == "__main__":
    unittest.main()
