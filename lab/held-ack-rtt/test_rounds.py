"""rounds.py's pairing, against a stand-in by_case.py whose `read` prints the rows a round's directory names."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(__file__))
import rounds  # noqa: E402

STAND_IN = """import json, os, sys
print(open(os.path.join(sys.argv[2], "rows.jsonl")).read())
"""


def write_round(base, server, r, rows):
    d = os.path.join(base, server, f"r{r}")
    os.makedirs(d)
    with open(os.path.join(d, "rows.jsonl"), "w") as f:
        f.write("\n".join(json.dumps(x) for x in rows))


def ok(arm, wait):
    return {"try": 0, "arm": arm, "void": None, "failed": None, "wait": wait}


class Read(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.by_case = os.path.join(self.dir, "by_case.py")
        with open(self.by_case, "w") as f:
            f.write(STAND_IN)
        out = os.path.join(self.dir, "out")
        os.makedirs(out)
        with open(os.path.join(out, "rounds.jsonl"), "w") as f:
            f.write('{"round": 0, "order": ["patched", "unpatched"]}\n{"round": 1, "order": ["unpatched", "patched"]}\n')
        write_round(out, "unpatched", 0, [ok("reconnect", 5000), ok("move", 5500)])
        write_round(out, "patched", 0, [ok("reconnect", 5010), ok("move", 4990)])
        write_round(out, "unpatched", 1, [ok("reconnect", 5050), {"try": 1, "arm": "move", "void": "no cut"}])
        write_round(out, "patched", 1, [ok("reconnect", 5000), {"try": 1, "arm": "move", "void": None, "failed": "x", "wait": None}])
        buf = io.StringIO()
        with redirect_stdout(buf):
            rounds.read(type("A", (), {"by_case": self.by_case, "dir": out}))
        self.lines = [json.loads(x) for x in buf.getvalue().splitlines()]

    def line(self, key, value):
        return next(x for x in self.lines if x.get(key) == value)

    def test_move_less_reconnect_is_paired_within_a_server_and_round(self):
        """Each server's move is set against its own reconnect of the same round; a void move leaves that round out."""
        self.assertEqual(self.line("server", "unpatched")["move_less_reconnect"]["diffs"], [500])
        self.assertEqual(self.line("server", "patched")["move_less_reconnect"]["diffs"], [-20, float("inf")])

    def test_patched_less_unpatched_is_paired_by_arm_and_round(self):
        """The patched arm is set against the same unpatched arm of the same round."""
        self.assertEqual(self.line("arm", "reconnect")["patched_less_unpatched"]["diffs"], [10, -50])
        self.assertEqual(self.line("arm", "move")["patched_less_unpatched"]["diffs"], [-510])


class Order(unittest.TestCase):
    def test_each_round_holds_both_servers_in_a_seeded_order(self):
        """A round runs both servers once, in an order fixed by the seed and the round, and the order varies."""
        orders = [rounds.order(20261226, r) for r in range(6)]
        self.assertTrue(all(sorted(o) == ["patched", "unpatched"] for o in orders))
        self.assertEqual(orders, [rounds.order(20261226, r) for r in range(6)])
        self.assertEqual(len({tuple(o) for o in orders}), 2)


if __name__ == "__main__":
    unittest.main()
