#!/usr/bin/env python3
"""tcp-controllers.md §12: per form, metric and pair, the median ratio by run and aa_rule.py's verdict (WS-host-cubic'
as WS-host-cubic's A/A); per arm the readings and the sockets' controller; each re-dial with the close before it.

    python3 lab/ws-controller/summary.py OUTDIR ROWS.jsonl [ROWS.jsonl ...]
"""
import importlib.util
import json
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tcp_summary", Path(__file__).resolve().parent.parent / "tcp-controllers" / "summary.py")
_tcp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_tcp)
METRICS, by_round, med, median_ratio, verdicts = _tcp.METRICS, _tcp.by_round, _tcp.med, _tcp.median_ratio, _tcp.verdicts

REF, AA, ASKED = "WS-host-cubic", "WS-host-cubic'", "WS-asked-cubic"
ARMS = [REF, AA, ASKED]
PAIRS = [(AA, REF), (ASKED, REF)]
SILENCE_MS = 3000


def cell(rows, metric, arm, ref, strict):
    rounds = max((r["round"] for r in rows), default=-1) + 1
    return {k: by_round(rows, a, metric, rounds, strict) for k, a in (("ref", ref), ("aa", AA), ("arm", arm))}


def causes(row):
    """Each re-dial by the close before it: `silence` (a live socket given up after SILENCE_MS or more), `live` (given up
    sooner, as a recycle), `ended` (the socket had closed first), `failed` (the dial before failed), `overlap` (dialled
    while the last session was open)."""
    out, last_close = [], None
    for i, e in enumerate(row.get("wire") or []):
        if "close" in e:
            last_close = e
            continue
        if i:
            c = last_close
            out.append("overlap" if c is None else c.get("why") or ("ended" if not c["live"] else "silence" if c["quietMs"] >= SILENCE_MS else "live"))
        last_close = {"why": "failed"} if "failed" in e else None
    return out


def readings(rows, arm):
    every = [r for r in rows if r["arm"] == arm]
    mine = [r for r in every if not r.get("crash") and not r.get("void")]
    plain, jump = ([r for r in mine if r["kind"] == k] for k in ("plain", "jump"))
    redialled = [r for r in mine if r.get("redials")]
    why = [c for r in mine for c in causes(r)]
    quiet = [e["quietMs"] / 1000 for r in mine for e in r.get("wire") or [] if "close" in e and e["live"] and e is not r["wire"][-1]]
    sockets = sorted({c for r in mine for c in r.get("tcpCongestion") or []})
    f_by = lambda has: med([r["F"] / 1000 for r in plain if r.get("F") and bool(r.get("redials")) == has])
    return [med([r.get("F") and r["F"] / 1000 for r in plain]), med([r.get("G") and r["G"] / 1000 for r in plain]),
            med([r.get("J") and r["J"] / 1000 for r in jump]), med([r.get("B") for r in plain]),
            med([(r.get("server") or {}).get("cpuMs") for r in plain], "{:.0f}"), ",".join(sockets) or "—",
            str(len([r for r in every if r.get("void") or r.get("crash")])), str(len([r for r in every if r.get("timedOut")])),
            f"{len(redialled)} of {len(mine)}", str(sum(r["redials"] for r in redialled)),
            " ".join(f"{k} {why.count(k)}" for k in dict.fromkeys(why)) or "—",
            f"{min(quiet):.1f}–{max(quiet):.1f}" if quiet else "—", f"{f_by(True)} · {f_by(False)}"]


def main(out_dir, files):
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(line) for f in files for line in Path(f).read_text().splitlines() if line.strip()]
    for form in dict.fromkeys(r["form"] for r in rows):
        fr = [r for r in rows if r["form"] == form]
        runs = sorted(dict.fromkeys(r["run"] for r in fr))
        core = [r["busiestCore"]["visit"] for r in fr if r.get("busiestCore")]
        print(f"### {form} · runs {', '.join(runs)}\n\n{len(fr)} visits; busiest core over a visit: median {med(core)}, "
              f"max {max(core, default=0):.2f}\n\n| pair | " + " | ".join(METRICS) + " |\n| --- |" + " --- |" * len(METRICS))
        said, ratios = {}, {}
        for metric, kind in METRICS.items():
            paths = []
            for run in runs:
                rr = [r for r in fr if r["run"] == run and r["kind"] == kind]
                cells = {f"{a}:{b}": cell(rr, metric, a, b, True) for a, b in PAIRS}
                for k, c in cells.items():
                    ratios.setdefault((k, metric), []).append(median_ratio(c))
                path = out_dir / f"{form}.{metric}.run{run}.aa.json"
                path.write_text(json.dumps(cells) + "\n")
                paths.append(path)
            for k, v in verdicts(paths).items():
                said[(k, metric)] = v
        for a, b in PAIRS:
            k = f"{a}:{b}"
            print(f"| {a} : {b} | " + " | ".join(f"{' / '.join(ratios[(k, m)])} {said.get((k, m), '?')}" for m in METRICS) + " |")
        print("\n| arm | F s | G s | J s | B | server CPU ms | sockets | VOID | TIMEOUT | visits re-dialled | re-dials | "
              "the close before each | quiet before a live close, s | F s, re-dialled · not |\n| --- |" + " --- |" * 13)
        for arm in ARMS:
            print(f"| {arm} | " + " | ".join(readings(fr, arm)) + " |")
        print()


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2:])
