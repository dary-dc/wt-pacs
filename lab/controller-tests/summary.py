"""The controller tests' rows as medians per link and arm, and each registered prediction's verdict.
docs/transport/evidence/controller-tests.md §Predictions.

    python3 lab/controller-tests/summary.py lab/controller-tests/rows-2026-12-26.jsonl [more rows ...]
"""
import json
import statistics
import sys

K2_MBIT = {"K01": 17.3, "K1": 5.5}


def counted(rows):
    return [r for r in rows if not r.get("error") and not r.get("void") and r.get("link_tally") and r.get("arrivals")]


def frames_needed(r):
    return r["total"] + (1 if r["cell"] == "J" else 0)


def ratio(r):
    """Sent bytes over the needed frames at the visit's mean received frame size: one denominator for both arms of a cell."""
    a = r["arrivals"]
    return r["link_tally"]["sentBytes"] / (frames_needed(r) * a["bytes"] / a["frames"])


def extra_frames(r):
    return r["arrivals"]["frames"] - frames_needed(r)


def medians(rows):
    out = {}
    for r in counted(rows):
        cell = out.setdefault((r["link"], r["arm"]), {"n": 0, "jump": [], "fill": [], "pause": [], "ratio": [], "q50": [], "q99": [], "received": [], "extra": [], "mbit": []})
        cell["n"] += 1
        for key, field in (("jump", "jumpMs"), ("fill", "fillMs"), ("pause", "afterPauseMs")):
            if r.get(field) is not None:
                cell[key].append(r[field])
        cell["ratio"].append(ratio(r))
        cell["q50"].append(r["link_tally"]["queueP50Ms"])
        cell["q99"].append(r["link_tally"]["queueP99Ms"])
        cell["received"].append(r["arrivals"]["bytes"])
        cell["extra"].append(extra_frames(r))
        cell["mbit"].append(r["arrivals"]["bytes"] * 8 / r["fillMs"] / 1000)
    return {k: {f: (statistics.median(v) if isinstance(v, list) and v else v) for f, v in c.items()} for k, c in out.items()}


def verdicts(m):
    out = []
    for link in ("R1", "R2"):
        c, b = m.get((link, "C")), m.get((link, "B"))
        if c and b:
            refuted = c["jump"] > 1.25 * b["jump"]
            out.append(f"K1 {link}: jump C/B {c['jump'] / b['jump']:.2f} (refuted above 1.25): {'REFUTED' if refuted else 'holds'}; "
                       f"bytes/needed C {c['ratio']:.3f} (predicted <= 1.05), B {b['ratio']:.3f} (predicted >= 1.3)")
    for link in ("DEEP18", "R1D", "R2D"):
        c, b = m.get((link, "C")), m.get((link, "B"))
        if c and b:
            fill, jump = c["fill"] / b["fill"], c["jump"] / b["jump"]
            tail = (f": {'REFUTED' if fill < 1.2 or fill > 2.0 else 'holds'} (refuted under 1.2 or above 2.0; predicted fill 1.5-1.7, jump 2.6-3.7)"
                    if link == "DEEP18" else ", read and named")
            out.append(f"K1 {link}: fill C/B {fill:.2f}, jump C/B {jump:.2f}{tail}")
    for link, mbit in K2_MBIT.items():
        c = m.get((link, "C"))
        if c:
            predicted = c["received"] * 8 / (mbit * 1e6) * 1000
            ok = 0.75 * predicted <= c["fill"] <= 1.25 * predicted
            out.append(f"K2 {link}: fill {c['fill']:.0f} ms against {predicted:.0f} +-25 %: {'holds' if ok else 'REFUTED'}")
    return out


def main(paths):
    rows = [json.loads(line) for path in paths for line in open(path)]
    m = medians(rows)
    print(f"{len(rows)} rows, {len(counted(rows))} counted; left out: "
          + ", ".join(f"{r['round']} {r['link']} {r['arm']} {r.get('error') or 'VOID'}" for r in rows if r not in counted(rows)))
    print("link arm n | jump fill pause ms | sent/needed | queue p50 p99 ms | received MB | frames beyond the needed | fill Mbit/s")
    for (link, arm), c in sorted(m.items()):
        f = lambda x: "-" if x == [] else f"{x:.0f}"
        print(f"{link} {arm} {c['n']} | {f(c['jump'])} {f(c['fill'])} {f(c['pause'])} | {c['ratio']:.3f} | {c['q50']:.0f} {c['q99']:.0f} | {c['received'] / 1e6:.2f} | {c['extra']:g} | {c['mbit']:.1f}")
    print("\n".join(verdicts(m)))


if __name__ == "__main__":
    main(sys.argv[1:])
