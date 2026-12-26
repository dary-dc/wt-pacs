"""Each round's reading and each page's verdict per image, as pre-registered in
docs/client/evidence/safari-hold-whose-fault.md §3. Usage: summary.py <run dir>..."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "safari-draws"))
import draws  # noqa: E402

COLOURS = [[1, 0, 0], [0, 0.5, 0], [0, 0, 1], [1, 1, 0], [1, 0, 1], [0, 1, 1], [1, 0.5, 0], [0.5, 0, 1]]
LATE_MS = 5000
PROMPT_MS = 2000
NEAR_LEVELS = 48
MOVED_SHARE = 0.01
STEP_MS = 500


def sent_at(i):
    """A step's send, in ms from the first step: step 0 a second before it."""
    return -1000 if i == 0 else (i - 1) * STEP_MS


def replies(row):
    events = row["page"]["events"]
    done = "cleared" if row["arm"].endswith("smallest") else "painted"
    key = "step" if done == "cleared" else "i"
    return {e[key]: e["at"] - row["firstStepAt"] for e in events if e.get("kind") == done and not e.get("error")}


def moved_share(a, b):
    (w, h, ch, ra), (_, _, _, rb) = draws.png_pixels(a), draws.png_pixels(b)
    points = [(y, x) for y in range(0, h, 4) for x in range(0, w * ch, 4 * ch)]
    return sum(1 for y, x in points if max(abs(ra[y][x + k] - rb[y][x + k]) for k in range(3)) > 16) / len(points)


def reading(row, shots_dir):
    """One round: held (by the WebKit log or a step answered LATE_MS after it was sent), and what the screen showed."""
    if "error" in row:
        return {"void": row["error"][:200]}
    log = row.get("log") or {}
    r = {"logged": log.get("unresponsive", 0) + log.get("flushFailed", 0) > 0}
    if "page" in row:
        got = replies(row)
        delays = [got[i] - sent_at(i) if i in got else None for i in range(8)]
        r["delays"] = delays
        r["late"] = any(d is None or d > LATE_MS for d in delays)
        r["prompt"] = all(d is not None and d <= PROMPT_MS for d in delays)
        r["lost"] = sum(e.get("kind") == "lost" for e in row["page"]["events"])
        if row["arm"].endswith("smallest"):
            want = [round(255 * c) for c in COLOURS[7]]
            r["shown"] = all(abs(m - w) <= NEAR_LEVELS for m, w in zip(row["shots"][0]["mean"], want))
    else:
        png = {s["file"][-5]: (shots_dir / s["file"]).read_bytes() for s in row["shots"]}
        r["moved"] = [round(moved_share(png["a"], png["b"]), 4), round(moved_share(png["c"], png["d"]), 4)]
        r["prompt"] = all(m > MOVED_SHARE for m in r["moved"])
    r["held"] = r["logged"] or r.get("late", False)
    return r


def verdict(page_readings, control_readings):
    """A page's verdict on one image: it holds, it does not, or unclear; void when the control, if run, did not hold."""
    if control_readings is not None and sum(c.get("held", False) for c in control_readings) < 2:
        return "void: the control held in fewer than 2 rounds"
    counted = [r for r in page_readings if "void" not in r]
    if len(counted) < 2:
        return "unclear: fewer than 2 rounds read"
    held = sum(r["held"] for r in counted)
    if held >= 2:
        return "holds"
    if held == 0 and all(r["prompt"] and r.get("shown", True) for r in counted):
        return "does not hold"
    return "unclear"


def main():
    for run in map(Path, sys.argv[1:]):
        rows = [json.loads(x) for x in (run / "rounds.jsonl").read_text().splitlines()]
        by_arm = {}
        for row in rows:
            r = reading(row, run)
            by_arm.setdefault(row["arm"], []).append(r)
            print(f"{run.name} {row['arm']} order {row['order']} {row.get('version')}: {json.dumps(r)}")
        safari_control = by_arm.get("transferred", [])
        for arm, readings in sorted(by_arm.items()):
            if arm != "transferred":
                print(f"{run.name} {arm}: {verdict(readings, safari_control) if not arm.startswith('chrome') else 'held %d of %d' % (sum(r.get('held', False) for r in readings), len(readings))}")


if __name__ == "__main__":
    main()
