#!/usr/bin/env python3
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import round_read  # noqa: E402
from round_read import chosen, costs, device, judged, measure, memory, memory_loads, pairs, read, reduce, resolved, stores, view  # noqa: E402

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
        self.assertTrue(view("tie", "tie").startswith("the view worker"))
        self.assertTrue(view("tie", "not decided").startswith("the view worker"))
        self.assertEqual(view("tie", "page"), "the page view")
        self.assertEqual(view("page", "worker"), "the page view, for both")
        self.assertTrue(view("not decided", "worker").startswith("no decision"))

    def test_a_guard_the_worker_wins_counts_as_a_tie(self):
        """A guard the worker wins is a win, not a cost: with every other measure a tie the device is a tie, and beside a
        deciding worker win it is the worker's (the owner, 2026-12-01)."""
        c = lambda cls: {"class": cls}
        ties = {"cine busy": c("tie"), "frame change busy": c("tie"), "first picture": c("tie")}
        self.assertEqual(device({**ties, "fill": c("worker better")}), "tie")
        self.assertEqual(device({**ties, "cine busy": c("worker better"), "fill": c("worker better")}), "worker")

    def test_a_restart_reads_each_load_from_its_latest_attempt(self):
        """A load a stop cut short and `--from K` ran again: only its latest attempt's records are read, never a mix."""
        load = lambda view: {"cell": "3", "view": view, "pair": 0}
        rec = lambda step, uuid, at, ok, ms: [{"step": step, "load": uuid, "kind": "wakeLock", "at": at},
                                              {"step": step, "load": uuid, "kind": "firstPicture", "at": at + ms},
                                              {"step": step, "load": uuid, "kind": "verdict", "at": at + ms + 1, "ok": ok}]
        with tempfile.TemporaryDirectory() as d:
            run = Path(d)
            (run / "plan.json").write_text(json.dumps({"blocks": [{"loads": [load("page"), load("worker")]}]}))
            rows = rec(0, "a", 1, True, 100) + rec(1, "b", 2, True, 999)[:2] + rec(1, "c", 9, True, 150)
            (run / "beacon.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
            self.assertEqual([(p["first picture"], w["first picture"]) for p, w in pairs(run, "3")], [(100, 150)])
    def test_the_first_picture_is_timed_from_the_loads_first_record(self):
        """The first picture is its record's time less the load's first record's (round 1's reading), so a relaunch's
        held `/next`, inside the navigation's time origin, never counts; a load with no firstPicture reads its first label."""
        rows = [{"kind": "wakeLock", "at": 50_000}, {"kind": "label", "at": 50_600}, {"kind": "firstPicture", "at": 50_600, "ms": 10_600},
                {"kind": "verdict", "at": 53_000, "ok": True}]
        self.assertEqual(reduce(rows)["first picture"], 600)
        self.assertEqual(reduce([r for r in rows if r["kind"] != "firstPicture"])["first picture"], 600)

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

    def test_cell_s_reads_the_rate_the_backlog_and_the_fill_against_none(self):
        """Cell S: a write's rate is its arm's bytes over first start to last end; frames behind at the fill's end, the
        drain past it and the frames never written come from the raw writes; each arm's fill is read against `none`'s
        in the same round; a load not ok is left out."""
        loads = [{"cell": "S", "arm": a, "round": r} for r in (0, 1) for a in ("none", "coded", "decoded")]
        rows = []
        for k, (fill, writes, frames, ok) in enumerate([
                (1000, None, 0, True), (1010, [[0, 0, 100, 10], [1, 0, 110, 10]], 2, True), (1100, [[0, 0, 100, 400]], 3, True),
                (1004, None, 0, True), (1030, [[0, 0, 100, 10], [1, 0, 110, 10]], 2, True), (9999, [], 3, False)]):
            store = {"arm": loads[k]["arm"], **({"frameBytes": 1_000_000, "frames": frames, "fillEnd": 200, "writes": writes} if writes is not None else {})}
            rows += [{"step": k, "kind": "load", "at": 1, "fillMs": fill}, {"step": k, "kind": "store", "at": 2, **store},
                     {"step": k, "kind": "verdict", "at": 3, "ok": ok}]
        with tempfile.TemporaryDirectory() as d:
            run = Path(d)
            (run / "plan.json").write_text(json.dumps({"blocks": [{"loads": loads}]}))
            (run / "beacon.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
            s = stores(run)
        self.assertEqual(s["none"], {"n": 2, "fill": 1002})
        self.assertEqual(s["coded"], {"n": 2, "fill": 1020, "mbps": 100, "behind": 0, "drain": 0, "unwritten": 0, "fill − none": 18})
        self.assertEqual(s["decoded"], {"n": 1, "fill": 1100, "mbps": 2.5, "behind": 3, "drain": 300, "unwritten": 2, "fill − none": 100})

    def test_a_tie_is_the_workers_unless_round_2_shows_a_worker_cost(self):
        """A tie reads as the worker's; an idle frame change the page wins, or every cell M pair holding more than one
        memory window more in the worker, makes it the page's, on the phone (both views) or the desktop (the phone's tie);
        the desktop's not decided reads as a tie, its costs counted; the phone's stays not decided."""
        c = lambda cls: {"class": cls}
        tie = {"cine busy": c("tie"), "frame change busy": c("tie"), "fill": c("tie"), "first picture": c("tie")}
        self.assertEqual(costs({**tie, "frame change idle": c("tie")}, [300, 100]), [])
        self.assertEqual(costs({**tie, "frame change idle": c("page better")}, []), ["frame change idle"])
        self.assertEqual(costs({**tie, "frame change idle": c("not decided")}, [300, 257]), ["memory after loads, +257 MiB at least in 2 pairs"])
        phone = {"verdict": "tie", "costs": []}
        costly = {"verdict": "tie", "costs": ["frame change idle"]}
        self.assertTrue(view(resolved(phone), resolved(phone)).startswith("the view worker"))
        self.assertEqual(view(resolved(costly), "worker"), "the page view, for both")
        self.assertEqual(view(resolved(phone), resolved(costly)), "the page view")
        self.assertEqual(view("worker", resolved(costly)), "the view worker (the phone is the target); the desktop's loss to the owner")
        self.assertEqual(resolved({"verdict": "worker", "costs": ["frame change idle"]}), "worker")
        self.assertEqual(resolved({"verdict": "not decided", "costs": ["frame change idle"]}), "not decided")
        self.assertEqual(resolved({"verdict": "not decided", "costs": ["frame change idle"]}, "tie"), "page")
        self.assertEqual(resolved({"verdict": "not decided", "costs": []}, "tie"), "tie")
        self.assertEqual(chosen(phone, {"verdict": "not decided", "costs": ["frame change idle"]}), "the page view")
        self.assertTrue(chosen(phone, None).startswith("the view worker"))

    def test_the_read_says_when_a_desktop_not_decided_with_a_cost_reads_as_page(self):
        """The printed read marks a desktop not decided with a worker cost as read as page, as `chosen` reads it."""
        r = lambda: {"cells": {}, "verdict": "not decided", "costs": ["frame change idle"]}
        with mock.patch.object(round_read, "read", side_effect=[r(), r()]), mock.patch.object(round_read, "stores", return_value={}), \
                mock.patch.object(round_read, "memory_loads", return_value=[]), \
                mock.patch.object(sys, "argv", ["round_read.py", "--phone", "p", "--desktop", "d"]), \
                mock.patch("sys.stdout", new_callable=io.StringIO) as out:
            round_read.main()
        self.assertIn("desktop, the worker costs more: frame change idle (the tie read as page)", out.getvalue())
        self.assertNotIn("phone, the worker costs more: frame change idle (", out.getvalue())

    def test_cell_m_pairs_each_worker_load_with_the_page_load_of_its_budget_and_repetition(self):
        """Cell M's memory: Chrome's RSS and swap after each load, from a restart's latest snapshot, worker − page at
        one budget in one repetition of four; a load not ok leaves its pair out."""
        loads = [{"cell": "3", "view": "page", "pair": 0}] + [
            {"cell": "M", "view": v, "budget": b} for v, b in [("worker", 15), ("worker", 30), ("page", 30), ("page", 15)] * 2]
        held = {1: 900, 2: 1500, 3: 1000, 4: 600, 5: 800, 6: 1400, 7: 1300, 8: 700}
        snap = lambda k, at, mib: {"label": f"after-{k}", "at": at, "chrome": [{"rssMiB": mib - mib // 4, "swapMiB": mib // 4}, {"rssMiB": 0, "swapMiB": 0}]}
        with tempfile.TemporaryDirectory() as d:
            run = Path(d)
            (run / "plan.json").write_text(json.dumps({"blocks": [{"loads": loads}]}))
            (run / "beacon.jsonl").write_text("".join(json.dumps({"step": k, "kind": "verdict", "at": 1, "ok": k != 7}) + "\n" for k in range(9)))
            (run / "out").mkdir()
            (run / "out-from-5").mkdir()
            (run / "out" / "resources.jsonl").write_text("".join(json.dumps(snap(k, k, 9999 if k == 5 else mib)) + "\n" for k, mib in held.items()))
            (run / "out-from-5" / "resources.jsonl").write_text(json.dumps(snap(5, 50, 800)) + "\n" + json.dumps({"label": "start", "at": 49, "chrome": []}) + "\n")
            self.assertEqual(sorted(memory(run)), [100, 300, 500])
            rows = memory_loads(run)
        self.assertEqual([r["load"] for r in rows], [1, 2, 3, 4, 5, 6, 8])
        self.assertEqual(rows[4], {"load": 5, "repetition": 1, "view": "worker", "budget": 15, "chrome": [
            {"rssMiB": 600, "swapMiB": 200}, {"rssMiB": 0, "swapMiB": 0}], "rssMiB": 600, "swapMiB": 200,
            "memAvailableMiB": None, "swapUsedMiB": None})

    def test_the_read_prints_each_cell_m_load_and_pair_in_full(self):
        """The printed read gives every cell M load's Chrome processes, RSS and swap, and every pair's difference, not
        only whether one passed the memory window."""
        rows = [{"load": 96, "repetition": 0, "view": "worker", "budget": 15, "rssMiB": 900, "swapMiB": 100,
                 "chrome": [{"name": ".android.chrome", "rssMiB": 900, "swapMiB": 100}], "memAvailableMiB": 800, "swapUsedMiB": 3000},
                {"load": 99, "repetition": 0, "view": "page", "budget": 15, "rssMiB": 700, "swapMiB": 50,
                 "chrome": [{"name": ".android.chrome", "rssMiB": 700, "swapMiB": 50}], "memAvailableMiB": 700, "swapUsedMiB": 4000}]
        r = {"cells": {}, "verdict": "tie", "costs": []}
        with mock.patch.object(round_read, "read", return_value=r), mock.patch.object(round_read, "stores", return_value={}), \
                mock.patch.object(round_read, "memory_loads", return_value=rows), \
                mock.patch.object(sys, "argv", ["round_read.py", "--phone", "p"]), \
                mock.patch("sys.stdout", new_callable=io.StringIO) as out:
            round_read.main()
        self.assertIn("phone, cell M, load 96 (repetition 0, worker 15): Chrome rss 900 + swap 100 = 1000 MiB "
                      "(.android.chrome 900 + 100); the phone: available 800, swap used 3000", out.getvalue())
        self.assertIn("phone, cell M, repetition 0, budget 15: worker − page +250 MiB", out.getvalue())


    def test_each_load_has_its_code_from_its_latest_attempt(self):
        """A load's code is what the dev servers answered between its latest opening and its end: a restart's earlier
        attempt and the gap are not counted, a script not the plan's commit's is named, and a load that asked for
        none is seen as one."""
        commit = subprocess.run(["git", "-C", str(round_read.ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        file = "lab/devices/round_read.py"
        right = hashlib.sha256(subprocess.run(["git", "-C", str(round_read.ROOT), "show", f"{commit}:{file}"], capture_output=True).stdout).hexdigest()
        event = lambda at, what, k: json.dumps({"kind": "host", "event": what, "at": at, "load": k}) + "\n"
        served = lambda at, sha: json.dumps({"at": at, "file": file, "status": 200, "sha256": sha}) + "\n"
        with tempfile.TemporaryDirectory() as d:
            run = Path(d)
            (run / "plan.json").write_text(json.dumps({"commit": commit}))
            (run / "out").mkdir()
            (run / "out-from-1").mkdir()
            (run / "out" / "round.jsonl").write_text(event(0, "load opened", 0) + event(10, "load ended", 0) + event(20, "load opened", 1))
            (run / "out-from-1" / "round.jsonl").write_text(event(40, "load opened", 1) + event(50, "load ended", 1) + event(60, "load opened", 2)
                                                             + event(70, "load ended", 2) + event(80, "load opened", 3) + event(90, "load ended", 3))
            (run / "served.jsonl").write_text(served(1, right) + served(15, "gap") + served(21, "stale") + served(41, right) + served(61, "stale") + served(62, right))
            loads = round_read.code(run)
        self.assertEqual({k: (sorted(c["files"]), sorted(c["differ"])) for k, c in loads.items()},
                         {0: ([file], []), 1: ([file], []), 2: ([file], [file]), 3: ([], [])})


if __name__ == "__main__":
    unittest.main()
