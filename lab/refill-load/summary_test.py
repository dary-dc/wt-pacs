"""The refill run's rule on made-up rows. python3 -m unittest lab/refill-load/summary_test.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import summary  # noqa: E402

RATE = 20


def session(idle):
    """A session whose fill took 1 s of which `idle` carried none of its bytes."""
    return {"bytes": int((1 - idle) * RATE * 1e6 / 8), "span_us": 1_000_000}


def visit(n, arm, rnd, idle, cpu=1.0, goodput_scale=1.0):
    s = session(idle)
    s["span_us"] = int(s["span_us"] / goodput_scale)
    return {"cell": "common", "rate_mbit": RATE, "sessions": n, "arm": arm, "round": rnd, "server_cpu_s": cpu, "wall_s": 1.0,
            "begun": 10, "begun_unsent_0": 0, "session_rows": [s] * n}


def answer(rows):
    return summary.verdict(summary.cells(rows))[-1]


class Rule(unittest.TestCase):
    def test_a_bound_idle_at_one_session_is_needed_now(self):
        """The bound's link idle 5 % more than today's at one session answers "needed now"."""
        rows = [visit(n, a, r, 0.05 if a == "bound" else 0.0) for n in (1, 8) for a in ("today", "bound") for r in range(4)]
        self.assertIn("needed now", answer(rows))

    def test_a_bite_from_eight_sessions_is_needed_past_eight(self):
        """No extra idle at one session and 5 % at eight answers "needed past 8"."""
        rows = [visit(n, a, r, 0.05 if (a == "bound" and n == 8) else 0.0) for n in (1, 8) for a in ("today", "bound") for r in range(4)]
        self.assertIn("needed past 8 sessions", answer(rows))

    def test_one_percent_is_not_a_bite(self):
        """An extra 1 % idle, under the 2 % rule, answers "not needed"."""
        rows = [visit(n, a, r, 0.01 if a == "bound" else 0.0) for n in (1, 8) for a in ("today", "bound") for r in range(4)]
        self.assertIn("not needed", answer(rows))

    def test_nothing_is_claimed_past_the_edge(self):
        """A bite only where the server's two cores are busy is past the host's edge: "not needed below" it."""
        rows = [visit(n, a, r, 0.05 if (a == "bound" and n == 8) else 0.0, cpu=1.9 if n == 8 else 1.0)
                for n in (1, 8) for a in ("today", "bound") for r in range(4)]
        self.assertIn("not needed", answer(rows))

    def test_goodput_falling_marks_the_edge(self):
        """Today's goodput at eight sessions under 85 % of one session's is the edge too."""
        rows = [visit(n, a, r, 0.05 if (a == "bound" and n == 8) else 0.0, goodput_scale=0.5 if n == 8 else 1.0)
                for n in (1, 8) for a in ("today", "bound") for r in range(4)]
        self.assertIn("not needed", answer(rows))

    def test_a_visit_with_a_failed_session_is_void(self):
        """A bite seen only in visits where a session failed is void, not a bite: "not needed"."""
        rows = [visit(n, a, r, 0.05 if (a == "bound" and n == 8) else 0.0) for n in (1, 8) for a in ("today", "bound") for r in range(4)]
        for v in rows:
            if v["sessions"] == 8:
                v["session_rows"] = v["session_rows"][:-1] + [{"port": 1, "error": "timeout"}]
        out = summary.verdict(summary.cells(rows))
        self.assertIn("not needed", out[-1])
        self.assertTrue(any(line.startswith("void: common n=8, 8 visits") for line in out))


if __name__ == "__main__":
    unittest.main()
