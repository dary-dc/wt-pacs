"""Each round's breaks against docs/client/evidence/breaks-by-cause.md §2's rules: times from the cut, s, on the host's clock."""
import json
import sys
from pathlib import Path

HEARD = {"offline", "online", "type", "back"}
WAIT_S = 0.25

failed = 0
for row in map(json.loads, (Path(sys.argv[1]) / "rows.jsonl").read_text().splitlines()):
    head = f"order {row['order']}: {row['browser']} {row['cut']}"
    if "error" in row or "report" not in row:
        print(f"{head}: VOID {row.get('error', 'no report')[:200]}")
        continue
    report, cut, painted = row["report"], row["cutAt"], row["paintedAt"]
    opened = report["at"] - report["openMs"]
    breaks = [{"t": (opened + ms - cut) / 1000, "cause": cause, "detail": detail, "owed": owed, "wait": wait} for ms, cause, detail, owed, wait in report["breaks"]]
    shown = "; ".join(f"{b['t']:+.2f}s {b['cause']} {b['detail']} owed={b['owed']} wait={b['wait']}" for b in breaks) or "none"
    why = []
    if any(b["cause"] in HEARD for b in breaks):
        why.append("a cause the page could not have heard")
    if row["cut"] == "none":
        if any(b["cause"] == "closed" for b in breaks):
            why.append("a close with no cut")
    else:
        lost = [b for b in breaks if painted and 0 <= b["t"] * 1000 <= painted - cut
                and (b["cause"] == "silent" or (b["cause"] == "closed" and b["detail"] is None))]
        if not lost:
            why.append("no closed-without-code or silent break between the cut and the paint")
        if row.get("pair") and len(lost) > 1:
            why.append(f"{len(lost)} breaks for one cut")
        for b in lost:
            at = cut + b["t"] * 1000
            # Painted: the status line shows a frame without its waiting mark, the rig's own reading (drive.py, PAINTED).
            first = next((e["at"] for e in row["page"]["log"] if e["at"] >= at and "…" not in e["number"]), None)
            if b["owed"] is not True:
                why.append(f"the break at {b['t']:+.2f}s not owed")
            elif b["wait"] is None or first is None or abs(b["wait"] - (first - at)) > WAIT_S * 1000:
                why.append(f"the break at {b['t']:+.2f}s waits {b['wait']} ms, the next paint {first and first - at} ms after it")
    failed += bool(why)
    print(f"{head}: {'FAIL ' + ', '.join(why) if why else 'right'} | {shown} | painted {(painted - cut) / 1000 if painted else None}s")
print(f"{failed} rounds against the rules")
