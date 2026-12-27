"""Each arm of ways.py's rows, its rounds pooled: docs/client/evidence/safari-paint-three-ways.md §5."""
import json
import statistics
import sys
from collections import defaultdict


def median(xs):
    return round(statistics.median(xs), 2) if xs else None


def main(path):
    arms = defaultdict(list)
    for line in open(path):
        r = json.loads(line)
        arms[(r["browser"], r["part"], r["way"])].append(r)
    for (browser, part, way), rows in sorted(arms.items()):
        driver = [f for r in rows for f in r.get("fails", []) if f.startswith("driver")]
        head = f"{browser:6} {part:5} {way:13} pass {sum(r['pass'] for r in rows)}/{len(rows)}" + (f" driver {len(driver)}" if driver else "")
        if part == "check":
            head += f"; shown as read {sum(bool(r.get('shownAsRead')) for r in rows)}; " + " | ".join(sorted({'; '.join(r.get('fails', []))[:90] for r in rows if r.get('fails')}))
        elif part == "steps":
            waits = [w for r in rows for w in r.get("waitsMs", []) if w is not None]
            never = sum(w is None for r in rows for w in r.get("waitsMs", []))
            head += f"; waits median {median(waits)} ms, longest {max(waits or [0])} ms, over 10 s {sum(w > 10000 for w in waits) + never}, lost {sum(bool(r.get('lost')) for r in rows)}"
        elif part == "cost":
            steps = [s for r in rows for s in r.get("steps", [])]
            cine = [c for r in rows for c in r.get("cine", [])]
            busy = [r["busyMsPerS"] for r in rows if "busyMsPerS" in r]
            head += f"; step median {median(steps)} ms (n {len(steps)}); cine paint median {median(cine)} ms (n {len(cine)}); busy ms/s {busy}; longest gap {[r.get('longestGapMs') for r in rows]}; canvas {rows[0].get('canvas')}"
        else:
            head += "; " + " | ".join(f"{r.get('verdict')} {r.get('diff')}" for r in rows)
        print(head)


if __name__ == "__main__":
    main(sys.argv[1])
