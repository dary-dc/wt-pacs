"""E or R per row of rows.jsonl, by the rules docs/native/evidence/ios-shell.md fixes: verdict.py ROWS."""
import json, sys
from collections import Counter


def shared(r):
    return r.get("pageSeesWorkerWrite") is True and r.get("workerSeesPageWrite") is True and r.get("workerWait") == "ok"


def socket_ok(r):
    return r.get("opened") is True and all(e.get("same") for e in r.get("echoes", [])) and len(r.get("echoes", [])) == 2


RULES = {
    "i1": lambda r: r.get("crossOriginIsolated") is True and r.get("typeofSharedArrayBuffer") == "undefined" and shared(r),
    "i1b": lambda r: r.get("crossOriginIsolated") is True and r.get("typeofSharedArrayBuffer") == "function" and shared(r),
    "i2": lambda r: r.get("crossOriginIsolated") is False,
    "i1c-plain": lambda r: "opened" in r and r["opened"] < 0,
    "i1c-global": lambda r: r.get("opened", -1) >= 0 and r.get("decoded") == ["64x64"] * 3,
    "i3": socket_ok,
    "i3-localnet": socket_ok,
    "i4": lambda r: "url" in r and r.get("opened") is not True,
    "i5": lambda r: r.get("native", {}).get("streamWaitsTimedOut") == 0 and r.get("bytes") == 8 * 64 * 1024,
    "w2": lambda r: r.get("crossOriginIsolated") is True and shared(r),
    "w2-localnet": lambda r: r.get("crossOriginIsolated") is True and shared(r),
    "w2c-plain": lambda r: r.get("opened", -1) >= 0 and r.get("decoded") == ["64x64"] * 3,
    "w2c-global": lambda r: r.get("opened", -1) >= 0 and r.get("decoded") == ["64x64"] * 3,
    "w2-socket": socket_ok,
    "w4": socket_ok,
}


def verdict(row):
    r = row["result"]
    return "timeout" if r == "timeout" else ("E" if RULES[row["check"]](r) else "R")


rows = [json.loads(line) for line in open(sys.argv[1])]
tally = Counter((row["runtime"], row["check"], verdict(row)) for row in rows)
for runtime in sorted({row["runtime"] for row in rows}):
    for check in RULES:
        cells = [f"{v} {tally[(runtime, check, v)]}" for v in ("E", "R", "timeout") if tally[(runtime, check, v)]]
        print(f"{runtime}\t{check}\t{', '.join(cells)}")
