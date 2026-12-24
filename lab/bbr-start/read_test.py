#!/usr/bin/env python3
"""read.py on synthetic visits. Run: python3 lab/bbr-start/read_test.py"""
import gzip
import json
import tempfile
import unittest
from pathlib import Path

import read


def row(arm, kind, rnd, f0, dropped):
    return {"cell": "c", "run": "1", "round": rnd, "arm": arm, "kind": kind, "seed": "s", "F0": f0, "F": 600.0, "J": 100.0,
            "deliveredBytes": 1000, "counters": {"server->client": [{"qdisc": "netem", "dropped": dropped}, {"qdisc": "tbf", "dropped": 1}]}}


def trace(d, r, modes, sent, window=5_000_000):
    name = f"c-1-r{r['round']}-{r['arm']}-{r['kind']}"
    with gzip.open(d / f"{name}.cc.jsonl.gz", "wt") as f:
        f.writelines(json.dumps({"mode": m, "window": window}) + "\n" for m in modes)
    with gzip.open(d / f"{name}.path.jsonl.gz", "wt") as f:
        f.write(json.dumps({"sent_bytes": 0, "lost_packets": 0}) + "\n" + json.dumps({"sent_bytes": sent, "lost_packets": 3}) + "\n")


class Read(unittest.TestCase):
    def visits(self, fix_modes, fix_window=5_000_000, fix_dropped=20):
        d = Path(tempfile.mkdtemp())
        rows = []
        for rnd in range(5):
            for arm, f0, modes, dropped, window in [("REL", 480.0 + rnd, ["Startup", "ProbeRtt", "Startup"], 20, 5_000_000),
                                                    ("FIX", 270.0 + rnd, fix_modes, fix_dropped, fix_window)]:
                for kind in ("plain", "jump"):
                    r = row(arm, kind, rnd, f0 if kind == "plain" else None, dropped)
                    trace(d, r, modes, 1100, window)
                    rows.append(r)
        return rows, d

    def verdicts(self, rows, d):
        visits = [read.visit(r, d) for r in rows]
        return [ok for _, _, ok in read.tests(*([v for v in visits if v["arm"] == a] for a in ("FIX", "REL")), "s|c")]

    def test_a_faster_fix_without_probe_rtt_passes_every_test_and_its_bytes_are_sent_over_needed(self):
        """FIX earlier at every visit, no ProbeRtt, equal bytes and drops: all six pass; 1 100 sent for 1 000 needed reads 1.1×."""
        rows, d = self.visits(["Startup"])
        self.assertEqual(self.verdicts(rows, d), [True] * 6)
        self.assertAlmostEqual(read.visit(rows[0], d)["ratio"], 1.1)

    def test_a_probe_rtt_a_held_window_or_more_drops_in_fix_fail_their_tests(self):
        """A FIX trace in ProbeRtt fails test 6; a FIX window under 1 MB past Startup fails test 5; 31 drops against 20 fail test 4."""
        self.assertFalse(self.verdicts(*self.visits(["Startup", "ProbeRtt"]))[5])
        self.assertFalse(self.verdicts(*self.visits(["Startup", "ProbeBw"], fix_window=400_000))[4])
        self.assertFalse(self.verdicts(*self.visits(["Startup"], fix_dropped=31))[3])
        self.assertTrue(self.verdicts(*self.visits(["Startup"], fix_dropped=30))[3])

    def test_under_the_bound_probe_rtt_and_held_are_read_from_the_window_and_every_pair_is_tested(self):
        """A -B arm's trace has no mode: a window of 9 600 B reads ProbeRtt, 9 601 B does not; a final window under 1 MB reads
        held whatever the mode; the report tests §4's pair, A (FIX-B against REL-B), B (FIX-B against REL) and REL-B against REL, a -B arm's held reported."""
        d = Path(tempfile.mkdtemp())
        probe = row("REL-B", "plain", 0, 480.0, 20)
        trace(d, probe, [None, None], 1100, window=9_600)
        clear = row("FIX-B", "plain", 0, 270.0, 20)
        trace(d, clear, [None, None], 1100, window=9_601)
        self.assertEqual((read.visit(probe, d)["probeRtt"], read.visit(clear, d)["probeRtt"]), (True, False))
        self.assertEqual((read.visit(probe, d)["held"], read.visit(clear, d)["held"]), (True, True))
        trace(d, clear, [None], 1100, window=1_000_000)
        self.assertFalse(read.visit(clear, d)["held"])
        rows, d = self.visits(["Startup"])
        for r in list(rows):
            b = {**r, "arm": r["arm"] + "-B"}
            trace(d, b, [None], 1100, window=4_800 if r["arm"] == "REL" else 5_000_000)
            rows.append(b)
        out = read.report(rows, d)
        for pair in ("§4: FIX against REL", "A: FIX-B against REL-B", "B: FIX-B against REL", "reported: REL-B against REL"):
            self.assertIn(pair, out)
        self.assertEqual(out.count("| no ProbeRtt in any visit of the first | 0 of 10 | pass |"), 3)
        self.assertEqual(out.count("| no visit of the first held | 0 of 10 | reported: pass |"), 2)
        self.assertEqual(out.count("| no visit of the first held | 10 of 10 | reported: **fail** |"), 1)
        self.assertEqual(out.count("| no visit of the first held | 0 of 10 | pass |"), 1)


if __name__ == "__main__":
    unittest.main()
