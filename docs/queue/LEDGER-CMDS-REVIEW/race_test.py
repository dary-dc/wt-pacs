#!/usr/bin/env python3
"""The review's race test: two sessions finish two rows at once, and both DONE.log lines survive the rebuild.

usage: race_test.py DIR   (DIR holds ledger.py and ledger_test.py; LEDGER_PY picks a mutant, as in ledger_test.py)
"""
import os, sys

sys.path.insert(0, os.path.abspath(sys.argv[1]))
from ledger_test import A_ID, B_ID, Origin  # noqa: E402


def test_racing_finishes_keep_both_lines():
    """B's done of ONE is rejected once by A's done of TWO; the rebuilt push keeps A's DONE.log line and adds B's."""
    o = Origin()
    try:
        o.ledger(o.b, B_ID, "take", "ONE")
        o.ledger(o.a, A_ID, "take", "TWO")
        res = os.path.join(o.root, "result.txt")
        open(res, "w").write("x\n")
        o.hook(o.b, f"done TWO --state done --result {res}\n")
        o.ledger(o.b, B_ID, "done", "ONE", "--state", "done", "--result", res)
        log = o.file("docs/queue/DONE.log").splitlines()
        assert [l for l in log if l.endswith(" TWO done")] and [l for l in log if l.endswith(" ONE done")], log
        assert len(log) == 3, log
    finally:
        o.close()


if __name__ == "__main__":
    test_racing_finishes_keep_both_lines()
    print("ok")
