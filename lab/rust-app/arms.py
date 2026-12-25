"""Each drag arm's last slice against three quarters of the series, by visit, from what android/run.sh leaves.
    python3 lab/rust-app/arms.py OUT     docs/native/evidence/rust-app.md §The flick"""
import json
import pathlib
import sys

AT, SLACK = 42, 3


def arms(visit):
    drags = visit / "drags"
    rows = json.loads((drags / "rows.json").read_text())["rows"]
    for line in (drags / "arms.jsonl").read_text().splitlines():
        arm = json.loads(line)
        n0, n1 = arm["rows"]
        moved = [r["moved"] for r in rows[n0:n1] if "moved" in r]
        last = moved[-1] if moved else None
        yield arm, len(moved), last, last is not None and abs(last - AT) <= SLACK


def main(out):
    for visit in sorted(p for p in pathlib.Path(out).iterdir() if (p / "drags" / "arms.jsonl").exists()):
        passed = 0
        for arm, moves, last, ok in arms(visit):
            passed += ok
            print(f"{visit.name:12} {arm['mode']:2} {arm['from']:5} {arm['source']:6} {arm['pace']:<5} moved={moves:3} last={last} {'PASS' if ok else 'fail'}")
        print(f"{visit.name}: {passed} of 15 within {AT} ± {SLACK}")


if __name__ == "__main__":
    main(sys.argv[1])
