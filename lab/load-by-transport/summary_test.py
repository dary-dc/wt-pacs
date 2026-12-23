import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import summary  # noqa: E402


def row(run, rnd, arm, cpu_ms, sent=1.0, saturated=False, exact=50):
    needed = 107_407_602
    return {"order": "main", "link": "clean", "sessions": 1, "cell": "fill", "run": run, "round": rnd, "arm": arm, "needed": needed,
            "exact": exact, "fill_ms": 45_000, "saturation": {"saturated": saturated}, "softirq_ticks": [1, 1, 1, 1],
            "server": {"user_ms": cpu_ms * needed / 1e6, "sys_ms": 0, "hwm_rise_kb": 1024, "voluntary": 0, "involuntary": 0, "fds_peak": 20},
            "kernel_mem": {"peak": 1e6, "mean": 5e5}, "link_counts": {"from_server_bytes": sent * needed, "from_server_packets": 1, "from_client_packets": 1}}


def rows(nq_cpu, saturate=0):
    rng = random.Random(7)
    out = []
    for run in ("1", "2"):
        for k in range(6):
            base = 1 + rng.uniform(-0.01, 0.01)
            out += [row(run, k, "WS", base), row(run, k, "WS'", base * (1 + rng.uniform(-0.01, 0.01))),
                    row(run, k, "NQ", base * nq_cpu * (1 + rng.uniform(-0.01, 0.01)), saturated=k < saturate)]
    return out


def verdict(result, name):
    return result[0]["arms"]["NQ"]["verdicts"][name][0]


class Rule(unittest.TestCase):
    def test_four_times_the_cpu_loses_and_the_same_bytes_match(self):
        """An arm at 4 × WS's CPU a MB loses in both runs; its bytes, the same as WS's, match."""
        result = summary.summarise(rows(4.0))
        self.assertEqual(verdict(result, "cpu_ms_mb"), "loses")
        self.assertEqual(verdict(result, "sent_per_needed"), "matches")
        self.assertAlmostEqual(result[0]["arms"]["NQ"]["cpu_ms_mb_vs_ws"], 4.0, delta=0.1)

    def test_worse_in_one_run_only_is_not_decided(self):
        """A loss must hold in both runs: worse in run 1 and the same in run 2 is not decided."""
        mixed = [r for r in rows(4.0) if r["run"] == "1"] + [r for r in rows(1.0) if r["run"] == "2"]
        self.assertEqual(verdict(summary.summarise(mixed), "cpu_ms_mb"), "not decided")

    def test_two_saturated_rounds_leave_the_cell_undecided(self):
        """§5: a cell is claimed only if 5 of 6 rounds are not saturated."""
        result = summary.summarise(rows(4.0, saturate=2))
        self.assertEqual(verdict(result, "cpu_ms_mb"), "not decided")
        self.assertEqual(result[0]["arms"]["NQ"]["saturated"], 4)

    def test_a_visit_missing_a_frame_is_not_counted(self):
        """A visit that did not read every frame exact is reported and not counted."""
        bad = rows(1.0)
        bad[2]["exact"] = 49
        self.assertEqual(summary.summarise(bad)[0]["arms"]["NQ"]["counted"], 11)

    def test_the_kernels_softirq_shrinks_a_process_ratio(self):
        """WS at 1 ms/MB in its process and 3 ms/MB of softirq on core 0, NQ at 4 ms/MB in its process and one tick off core 0:
        4 × on the process alone, 1 × with core 0's softirq, 0.8 × with every core's (a tick is 10 ms)."""
        mb = 107_407_602 / 1e6
        out = rows(4.0)
        for r in out:
            r["softirq_ticks"] = [round(3 * mb / 10), 0, 0, round(mb / 10)] if r["arm"] == "WS" else [0, 0, 0, 1]
        nq = summary.summarise(out)[0]["arms"]["NQ"]
        self.assertAlmostEqual(nq["cpu_ms_mb_vs_ws"], 4.0, delta=0.1)
        self.assertAlmostEqual(nq["cpu_core0_softirq_ms_mb_vs_ws"], 1.0, delta=0.05)
        self.assertAlmostEqual(nq["cpu_softirq_ms_mb_vs_ws"], 0.8, delta=0.05)

    def test_rows_load_from_a_directory(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "a.jsonl").write_text("\n".join(json.dumps(r) for r in rows(1.0)) + "\n")
            self.assertEqual(len(summary.load([d])), 36)


if __name__ == "__main__":
    unittest.main()
