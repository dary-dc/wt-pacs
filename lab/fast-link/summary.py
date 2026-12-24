#!/usr/bin/env python3
"""The rows read by docs/transport/evidence/fast-link.md §4: per cell, each arm's medians, aa_rule.py's verdict against
WT′, the network service's IO thread, P1, P2, P3 and P5 against the predictions floors.py makes from each arm's
measured receive cost (P2 and P3 also against the floors as registered), and at 40 ms each arm's two starts.
VOID and crashed visits are left out of every median and counted.

    python3 lab/fast-link/summary.py OUTDIR ROWS.jsonl [ROWS.jsonl ...]
"""
import json
import statistics
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import floors  # noqa: E402

ARMS = ["WT", "WT'", "H3", "H2", "WS"]
METRICS = {"F": "plain", "G": "plain", "F0": "plain", "J": "jump", "JF": "jump"}
CELLS = {"300-40": (300e6, 0.040), "1000-5": (1000e6, 0.005), "1000-40": (1000e6, 0.040), "1000-150": (1000e6, 0.150)}
BAND = (0.85, 1.15)
P1_BAND = (0.95, 1.10)
REGISTERED_QUIC_INITIAL_WINDOW = 12_000
SLOW_START_F0_MS = 300
AA_RULE = Path(__file__).resolve().parents[1] / "scripts" / "aa_rule.py"


def counted(rows):
    return [r for r in rows if not r.get("void") and not r.get("crash")]


def med(values):
    values = [v for v in values if v is not None]
    return statistics.median(values) if values else None


def by_round(rows, arm, metric, kind):
    val = {r["round"]: r.get(metric) for r in counted(rows) if r["arm"] == arm and r["kind"] == kind}
    rounds = max((r["round"] for r in rows), default=-1) + 1
    return [val.get(k) for k in range(rounds)]


def verdicts(out_dir, cell, rows, metric):
    kind = METRICS[metric]
    cells = {f"{cell}/{metric}/{a}": {"ref": by_round(rows, "WT", metric, kind), "aa": by_round(rows, "WT'", metric, kind),
                                      "arm": by_round(rows, a, metric, kind)} for a in ARMS[2:]}
    path = out_dir / f"{cell}.{metric}.aa.json"
    path.write_text(json.dumps(cells) + "\n")
    out = subprocess.run([sys.executable, str(AA_RULE), str(path), "--bar", "0.05"], capture_output=True, text=True, check=True).stdout
    return {line.split(" ", 1)[0].rsplit("/", 1)[1]: json.loads(line.split(" ", 1)[1])["verdict"] for line in out.splitlines()}


def predicted(arm, cell, ms_per_mb, iw=None):
    """floors.py's F (s) for `arm` from its measured receive cost, as a range over its round trips to the first byte, and what binds."""
    link, rtt = CELLS[cell]
    name = "WT" if arm == "WT'" else arm
    receive = floors.receive_rate(ms_per_mb)
    out = [floors.floors(name, link, rtt, receive, s, iw=iw) for s in floors.ARMS[name][4]]
    return min(o[2] for o in out), max(o[2] for o in out), out[0][1]


def cell_summary(cell, rows, out_dir):
    plain = [r for r in counted(rows) if r["kind"] == "plain"]
    arms = {}
    for arm in ARMS:
        mine = [r for r in plain if r["arm"] == arm]
        jumps = [r for r in counted(rows) if r["arm"] == arm and r["kind"] == "jump"]
        ms = med([r.get("receiveMsPerMB") for r in mine])
        a = {"F": med([r.get("F") for r in mine]), "G": med([r.get("G") for r in mine]), "F0": med([r.get("F0") for r in mine]),
             "J": med([r.get("J") for r in jumps]), "receiveMsPerMB": ms, "ioShare": med([r["cpu"]["ioShare"] for r in mine if r.get("cpu")]),
             "visits": sum(1 for r in rows if r["arm"] == arm), "void": sum(1 for r in rows if r["arm"] == arm and (r.get("void") or r.get("crash"))),
             "timedOut": sum(1 for r in rows if r["arm"] == arm and r.get("timedOut"))}
        if ms:
            lo, hi, why = predicted(arm, cell, ms)
            a.update(predictedF=[lo * 1e3, hi * 1e3], boundBy=why)
            if floors.ARMS["WT" if arm == "WT'" else arm][0] == "QUIC":
                lo, hi, _ = predicted(arm, cell, ms, REGISTERED_QUIC_INITIAL_WINDOW)
            a.update(registeredF=[lo * 1e3, hi * 1e3])
        arms[arm] = a
    said = {m: verdicts(out_dir, cell, rows, m) for m in ("F", "G", "J")}
    return arms, said


def within(value, lo, hi):
    return value is not None and lo <= value <= hi


def predictions(cell, arms, floor="predictedF"):
    """P1, P2, P3, P5 for one cell: (name, held?, what was read); `floor` names the F floors P2 and P3 are read against."""
    wt = arms["WT"]
    out = []
    if cell == "300-40":
        ratios = {a: arms[a]["F"] / wt["F"] for a in ARMS[1:] if arms[a]["F"] and wt["F"]}
        io = max((arms[a]["ioShare"] or 0) for a in ARMS)
        held = len(ratios) == 4 and all(within(r, *P1_BAND) for r in ratios.values()) and io < 0.6
        out.append(("P1", held, f"F ÷ WT's {', '.join(f'{a} {r:.3f}' for a, r in ratios.items())}; IO thread at most {io:.2f} of a core"))
    if cell in ("1000-5", "1000-40", "1000-150"):
        parts, held = [], True
        for a in ARMS:
            x = arms[a]
            if not x.get(floor) or x["F"] is None:
                held = False
                parts.append(f"{a} unread")
                continue
            lo, hi = x[floor]
            ok = within(x["F"], lo * BAND[0], hi * BAND[1])
            if cell != "1000-150" and x["boundBy"] == "receive path":
                ok = ok and (x["ioShare"] or 0) >= 0.9
            held = held and ok
            parts.append(f"{a} {x['F']:.0f} ms against {lo:.0f}–{hi:.0f} ({x['boundBy']}, IO {x['ioShare'] or 0:.2f}){'' if ok else ' MISS'}")
        name = "P3" if cell == "1000-150" else "P2"
        if cell == "1000-150" and arms["H3"]["F"] and wt["F"]:
            parts.append(f"H3 ÷ WT {arms['H3']['F'] / wt['F']:.3f} (reported)")
        out.append((name, held, "; ".join(parts)))
    gaps = {a: abs(arms[a]["G"] - wt["G"]) for a in ARMS[1:] if arms[a]["G"] is not None and wt["G"] is not None}
    out.append(("P5", len(gaps) == 4 and all(g <= 50 for g in gaps.values()), "G − WT's " + ", ".join(f"{a} {g:.0f} ms" for a, g in gaps.items())))
    return out


def start(r):
    return "fast" if r["F0"] < SLOW_START_F0_MS else "slow"


def shaper_drops(r):
    return sum(q["dropped"] for q in r["counters"]["server->client"] if q["qdisc"] == "tbf")


def modes(rows):
    """Per arm and start, (n, F median, F min, F max, F0 median, F − F0 median, shaper drops median) of plain visits."""
    plain = [r for r in counted(rows) if r["kind"] == "plain"]
    out = {}
    for arm in ARMS:
        for mode in ("fast", "slow"):
            mine = [r for r in plain if r["arm"] == arm and start(r) == mode]
            if mine:
                fs = [r["F"] for r in mine]
                out[arm, mode] = (len(mine), med(fs), min(fs), max(fs), med([r["F0"] for r in mine]),
                                  med([r["F"] - r["F0"] for r in mine]), med([shaper_drops(r) for r in mine]))
    return out


def print_modes(rows):
    found = modes(rows)
    ws = med([r["F"] for r in counted(rows) if r["kind"] == "plain" and r["arm"] == "WS"])
    print(f"Starts, split at F0 {SLOW_START_F0_MS} ms (plain visits; drops are the shaper's, skbs not packets):\n")
    print("| arm | start | n | F ms median (range) | F ÷ WS's median | F0 ms | F − F0 ms | shaper drops |")
    print("| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for (arm, mode), (n, f, lo, hi, f0, rest, drops) in found.items():
        print(f"| {arm} | {mode} | {n} | {f:.0f} ({lo:.0f}–{hi:.0f}) | {f / ws:.2f} | {f0:.0f} | {rest:.0f} | {drops:.0f} |")
    print()
    return {f"{arm} {mode}": v for (arm, mode), v in found.items()}


def main(out_dir, files):
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(line) for f in files for line in Path(f).read_text().splitlines() if line.strip()]
    report = {}
    for cell in [c for c in CELLS if any(r["cell"] == c for r in rows)]:
        mine = [r for r in rows if r["cell"] == cell]
        arms, said = cell_summary(cell, mine, out_dir)
        print(f"### {cell}\n\n{len(mine)} visits, {sum(1 for r in mine if r.get('void') or r.get('crash'))} VOID\n")
        print("| arm | F ms | F ÷ WT | predicted F ms | bound by | receive ms/MB | IO thread | G ms | J ms | aa_rule F / G / J | VOID | TIMEOUT |")
        print("| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |")
        for a in ARMS:
            x = arms[a]
            ratio = f"{x['F'] / arms['WT']['F']:.3f}" if x["F"] and arms["WT"]["F"] else "—"
            pf = f"{x['predictedF'][0]:.0f}–{x['predictedF'][1]:.0f}" if x.get("predictedF") else "—"
            aa = " / ".join(said[m].get(a, "reference" if a == "WT" else "A/A") for m in ("F", "G", "J"))
            fmt = lambda v, d=0: "—" if v is None else f"{v:.{d}f}"  # noqa: E731
            print(f"| {a} | {fmt(x['F'])} | {ratio} | {pf} | {x.get('boundBy', '—')} | {fmt(x['receiveMsPerMB'], 2)} | {fmt(x['ioShare'], 2)} "
                  f"| {fmt(x['G'])} | {fmt(x['J'])} | {aa} | {x['void']} | {x['timedOut']} |")
        print()
        found = print_modes(mine) if CELLS[cell][1] == 0.040 else {}
        registered = [(n, h, t) for n, h, t in predictions(cell, arms, "registeredF") if n in ("P2", "P3")]
        for name, held, read in predictions(cell, arms):
            print(f"* **{name}** {'holds' if held else 'refuted'}: {read}")
        for name, held, read in registered:
            print(f"* **{name} as registered** (QUIC from {REGISTERED_QUIC_INITIAL_WINDOW} B) {'holds' if held else 'refuted'}: {read}")
        print()
        report[cell] = {"arms": arms, "aa_rule": said, "modes": found,
                        "predictions": [{"name": n, "held": h, "read": t} for n, h, t in predictions(cell, arms)],
                        "registered": [{"name": n, "held": h, "read": t} for n, h, t in registered]}
    (out_dir / "summary.json").write_text(json.dumps(report, indent=1) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2:])
