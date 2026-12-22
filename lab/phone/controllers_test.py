#!/usr/bin/env python3
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import controllers as c  # noqa: E402


def path_row(session, unix_ms, t_ms, sent_b, packets, lost_b):
    return json.dumps({"session_id": session, "unix_ms": unix_ms, "t_ms": t_ms, "sent_bytes": sent_b, "sent_packets": packets,
                       "lost_bytes": lost_b})


def open_row(origin, pair, at, fill_ms, jump_ms, view_bytes, ok=True):
    return {"kind": "open", "cell": "C", "origin": origin, "pair": pair, "at": at, "seconds": 20, "ok": ok,
            "phases": [{"step": "j40", "from": 1, "to": 2, "during": True}],
            "report": {"fillMs": fill_ms, "view": {"bytes": view_bytes}, "steps": [[0, 0, 5], [900, 40, jump_ms]]}}


class Join(unittest.TestCase):
    def test_a_sessions_bytes_are_its_last_rows_with_headers(self):
        """An open's sent bytes are each of its sessions' latest row in any file order, 28 B a datagram added; lost bytes beside them."""
        rows = [path_row(0, 1_001_000, 750, 1000, 10, 50), path_row(0, 1_000_500, 250, 100, 1, 0), path_row(1, 1_002_000, 250, 200, 2, 0)]
        o = open_row("bbr", 0, 1000.0, 1, 1, 1)
        totals, orphans = c.sent([o], c.sessions(rows))
        self.assertEqual((totals[id(o)], orphans), ([1000 + 280 + 200 + 56, 50], 0))

    def test_a_session_outside_every_open_is_counted_apart(self):
        """A session that started before an open (past the clocks' allowance) or after it closed belongs to none."""
        o = open_row("bbr", 0, 1000.0, 1, 1, 1)
        rows = [path_row(0, 997_000, 250, 1, 1, 0), path_row(1, 1031_000, 250, 1, 1, 0), path_row(2, 1_029_000, 250, 7, 0, 0)]
        totals, orphans = c.sent([o], c.sessions(rows))
        self.assertEqual((totals[id(o)][0], orphans), (7, 2))


class Rule(unittest.TestCase):
    def test_the_sign_rule_needs_ten_of_twelve(self):
        """At 12 pairs a one-sided sign test at 2.5 % needs 10 one way; 9 shows nothing; 5 pairs can never decide."""
        self.assertEqual(c.least_wins(12), 10)
        self.assertEqual(c.verdict([0.9] * 10 + [1.1] * 2), "lower")
        self.assertEqual(c.verdict([1.1] * 10 + [0.9] * 2), "higher")
        self.assertEqual(c.verdict([0.9] * 9 + [1.1] * 3), "no difference shown at 12")
        self.assertEqual(c.verdict([0.5] * 5), "no difference shown at 5")


class Read(unittest.TestCase):
    def test_each_controller_against_bbr_pair_by_pair(self):
        """Ratios are taken within a pair; a pair whose bbr open failed is left out; the medians are each controller's own."""
        rows, paths = [], {"bbr": [], "cubic-restart": []}
        for p in range(12):
            at = 10_000 + p * 100
            rows.append(open_row("bbr", p, at, 1000, 300, 1_000_000, ok=p != 11))
            rows.append(open_row("cubic-restart", p, at + 40, 900 if p < 10 else 1100, 400, 1_000_000))
            paths["bbr"].append(path_row(p, at * 1000 + 500, 250, 2_000_000, 0, 1_000_000))
            paths["cubic-restart"].append(path_row(p, (at + 40) * 1000 + 500, 250, 1_100_000, 0, 0))
        out = c.read(rows, paths)
        side = out["against bbr"]["cubic-restart"]
        self.assertEqual(out["failed opens"], 1)
        self.assertEqual((side["fill, ms"]["pairs"], side["fill, ms"]["below 1"], side["fill, ms"]["verdict"]), (11, 10, "lower"))
        self.assertEqual(side["jump, ms"]["verdict"], "higher")
        self.assertEqual(side["sent / received"]["verdict"], "lower")
        self.assertAlmostEqual(out["controllers"]["bbr"]["sent / received"], 2.0)
        self.assertEqual(out["controllers"]["bbr"]["opens"], 11)

    def test_the_command_reads_its_files(self):
        with tempfile.TemporaryDirectory() as d:
            rows, path = os.path.join(d, "rows.jsonl"), os.path.join(d, "bbr.jsonl")
            with open(rows, "w") as f:
                f.write(json.dumps(open_row("bbr", 0, 10.0, 1000, 300, 10)) + "\n")
            with open(path, "w") as f:
                f.write(path_row(0, 10_500, 250, 20, 0, 0) + "\n")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                c.main([rows, "--path", f"bbr={path}"])
        self.assertEqual(json.loads(out.getvalue())["controllers"]["bbr"]["sent / received"], 2.0)


if __name__ == "__main__":
    unittest.main()
