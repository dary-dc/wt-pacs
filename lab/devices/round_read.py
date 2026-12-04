#!/usr/bin/env python3
"""Round 2's read: each cell's measures as worker − page intervals, each against its smallest difference that matters,
then the view by the rule written before the run. docs/phone-rows/round-2.md §The decision rule

  python3 lab/devices/round_read.py --phone target/round2 [--desktop target/round2d]

A run directory holds `plan.json` and `beacon.jsonl` (every restart appends to it: `round.py --from K`); where the dev
servers ran with `--served`, `served.jsonl` beside the `out*/round.jsonl` of each `round.py` gives each load's code.
"""

import argparse
import hashlib
import json
import subprocess
import statistics as st
from bisect import bisect_right
from math import comb, inf
from pathlib import Path

# The smallest difference that matters, worker − page: ms, but cine in frames of 100 due.
SDM = {"frame change busy": 16.7, "cine busy": 1, "drag": 16.7, "fill": 220, "first picture": 41,
       "frame change idle": 16.7, "cine idle": 1, "exact idle": 16.7, "exact busy": 16.7}
DECIDING = ("frame change busy", "cine busy", "drag")
GUARDS = ("fill", "first picture")
COVERAGE = 0.95
MEMORY_SDM_MIB = 256  # one default memory window: client/view/controller.js VIEW_MEMORY
ROOT = Path(__file__).resolve().parents[2]


def records(run: Path, prefix: str = "") -> dict[int, list[dict]]:
    """Each plan step's records from its latest attempt (a `round.py --from K` restart runs K again); round 1's rest
    plan (`plan-rest.json`, `beacon-rest.jsonl`) moved past the first plan's steps."""
    count = lambda part: len(json.loads((run / f"plan{prefix}{part}.json").read_text())["blocks"][0]["loads"])
    rest = run / f"beacon{prefix}-rest.jsonl"
    attempts: dict[int, dict[str, list[dict]]] = {}
    for beacon, offset in ((run / f"beacon{prefix}.jsonl", 0), (rest, count("") - count("-rest") if rest.exists() else 0)):
        for line in beacon.read_text().splitlines() if beacon.exists() else []:
            r = json.loads(line)
            attempts.setdefault(r["step"] + offset, {}).setdefault(r.get("load"), []).append(r)
    return {k: max(a.values(), key=lambda rs: min(r["at"] for r in rs)) for k, a in attempts.items()}


def reduce(rs: list[dict]) -> dict:
    """One load's measures, as next-round-results.md §Cell 3 *Reductions*; a load whose verdict is not ok, none."""
    of = lambda kind: [r for r in rs if r["kind"] == kind]
    if not any(r.get("ok") for r in of("verdict")):
        return {}
    m = {}
    for r in of("load"):
        m["fill"] = r["fillMs"]
    shown = [r["at"] for r in of("firstPicture")] or [r["at"] for r in of("label")]  # round 1's rows have no firstPicture
    if shown:  # from the load's first record, never the navigation: a relaunch's held /next is inside that origin
        m["first picture"] = min(shown) - min(r["at"] for r in rs)
    for r in of("frameChange"):
        for busy in (False, True):
            steps = [s["ms"] for s in r["steps"] if s["busy"] == busy]
            if steps:
                m[f"frame change {'busy' if busy else 'idle'}"] = st.median(steps)
    for r in of("cine"):
        m[f"cine {'busy' if r['busy'] else 'idle'}"] = max(0, r["due"] - r["painted"])
    for r in of("exactFrame"):
        if "ms" in r:
            m[f"exact {'busy' if r['busy'] else 'idle'}"] = r["ms"]
    for r in of("drag"):
        during = [x["ms"] for x in r["moves"] if x["filling"]]
        if during:
            m["drag"] = st.median(during)
    m["thread"] = of("thread")
    return m


def pairs(run: Path, cell: str, prefix: str = "") -> list[tuple[dict, dict]]:
    """The cell's ABBA pairs as (page, worker), each load reduced; a pair with a load not ok is left out."""
    loads = json.loads((run / f"plan{prefix}.json").read_text())["blocks"][0]["loads"]
    by = records(run, prefix)
    pair: dict[int, dict] = {}
    for k, load in enumerate(loads):
        if str(load["cell"]) == cell:
            pair.setdefault(load["pair"], {})[load["view"]] = reduce(by.get(k, []))
    return [(p["page"], p["worker"]) for _, p in sorted(pair.items()) if p.get("page") and p.get("worker")]


def store_load(rs: list[dict]) -> dict:
    """One cell S load: its fill, and from its raw writes the rate, the frames behind at the fill's end, the drain and
    the frames never written; a load not ok, none."""
    of = lambda kind: [r for r in rs if r["kind"] == kind]
    if not any(r.get("ok") for r in of("verdict")) or not of("store"):
        return {}
    s, m = of("store")[0], {"fill": of("load")[0]["fillMs"]}
    ends = [start + ms for _, _, start, ms in s.get("writes", [])]
    if s["arm"] != "none" and ends:
        first = min(start for _, _, start, _ in s["writes"])
        m.update(mbps=len(ends) * s["frameBytes"] / (max(ends) - first) / 1000, unwritten=s["frames"] - len(ends),
                 behind=s["frames"] - sum(e <= s["fillEnd"] for e in ends), drain=max(0, max(ends) - s["fillEnd"]))
    return m


def stores(run: Path, prefix: str = "") -> dict:
    """Cell S per arm: the medians of its loads, and the fill against arm `none` in the same round (docs/phone-rows/round-2.md §Cell S)."""
    loads = json.loads((run / f"plan{prefix}.json").read_text())["blocks"][0]["loads"]
    by = records(run, prefix)
    rounds: dict[int, dict] = {}
    for k, load in enumerate(loads):
        if load["cell"] == "S":
            rounds.setdefault(load["round"], {})[load["arm"]] = store_load(by.get(k, []))
    out = {}
    for arm in ("none", "coded", "decoded"):
        ms = [r[arm] for r in rounds.values() if r.get(arm)]
        if not ms:
            continue
        out[arm] = {"n": len(ms), **{x: st.median(m[x] for m in ms) for x in ("fill", "mbps", "behind", "drain", "unwritten") if all(x in m for m in ms)}}
        slower = [r[arm]["fill"] - r["none"]["fill"] for r in rounds.values() if r.get(arm) and r.get("none")]
        if arm != "none" and slower:
            out[arm]["fill − none"] = st.median(slower)
    return out


def code(run: Path) -> dict[int, dict]:
    """Each load's code, from the latest time it was opened to its end: the scripts and WASM the dev servers answered
    it, sent whole or revalidated, and those whose bytes are not the plan's commit's. lab/devices/README.md §The round"""
    commit = json.loads((run / "plan.json").read_text())["commit"]
    events = [e for f in run.glob("out*/round.jsonl") for e in map(json.loads, f.read_text().splitlines())]
    latest = {e["load"]: e["at"] for e in sorted(events, key=lambda e: e["at"]) if e["event"] == "load opened"}
    ended = {k: min((e["at"] for e in events if e["event"] == "load ended" and e["load"] == k and e["at"] >= at), default=inf)
             for k, at in latest.items()}
    opened = sorted((at, k) for k, at in latest.items())
    loads: dict[int, dict] = {k: {"files": set(), "differ": set()} for k in latest}
    at_commit: dict[str, str | None] = {}
    for r in map(json.loads, (run / "served.jsonl").read_text().splitlines()):
        i = bisect_right(opened, (r["at"], inf)) - 1
        if i < 0 or r["at"] >= ended[opened[i][1]]:
            continue
        k = opened[i][1]
        if r["file"] not in at_commit:
            blob = subprocess.run(["git", "-C", str(ROOT), "show", f"{commit}:{r['file']}"], capture_output=True)
            at_commit[r["file"]] = hashlib.sha256(blob.stdout).hexdigest() if blob.returncode == 0 else None
        loads[k]["files"].add(r["file"])
        if r["sha256"] != at_commit[r["file"]]:
            loads[k]["differ"].add(r["file"])
    return loads


def k_of(n: int) -> int:
    """The largest k whose order statistics k and n + 1 − k cover the median with at least COVERAGE; 0 if none does."""
    k = 0
    while 1 - 2 * sum(comb(n, j) for j in range(k + 1)) / 2**n >= COVERAGE:
        k += 1
    return k


def measure(ps: list[tuple[dict, dict]], name: str) -> dict:
    """The interval of the median paired difference, worker − page, and its class against the measure's SDM."""
    d = sorted(w[name] - p[name] for p, w in ps if name in p and name in w)
    n, k, sdm = len(d), k_of(len(d)), SDM[name]
    if not k:
        return {"n": n, "class": "not decided"}
    lo, hi = d[k - 1], d[n - k]
    cls = "worker better" if hi < -sdm else "page better" if lo > sdm else "tie" if -sdm < lo and hi < sdm else "not decided"
    page = st.median(p[name] for p, w in ps if name in p and name in w)
    return {"n": n, "page": page, "diff": st.median(d), "interval": [lo, hi], "sdm": sdm, "class": cls}


def device(measures: dict) -> str:
    """worker, page, tie or not decided, by §The decision rule's per-device clauses."""
    deciding = [measures[m]["class"] for m in DECIDING if m in measures]
    guards = ["tie" if measures[m]["class"] == "worker better" else measures[m]["class"] for m in GUARDS if m in measures]
    if "page better" in deciding or "page better" in guards:
        return "page"
    if "worker better" in deciding:
        return "worker"
    return "tie" if all(c == "tie" for c in deciding + guards) else "not decided"


def memory_loads(run: Path, prefix: str = "") -> list[dict]:
    """Each cell M load's snapshot after it (a restart's latest): its Chrome processes' RSS and swap (MiB), and the
    phone's available memory and swap used; a load not ok, or without a snapshot, is left out."""
    loads = json.loads((run / f"plan{prefix}.json").read_text())["blocks"][0]["loads"]
    by = records(run, prefix)
    snaps = sorted((json.loads(line) for f in run.glob("out*/resources*.jsonl") for line in f.read_text().splitlines()), key=lambda r: r["at"])
    after = {int(r["label"][6:]): r for r in snaps if r["label"].startswith("after-")}
    out = []
    for j, k in enumerate(k for k, load in enumerate(loads) if load["cell"] == "M"):
        if k in after and any(r.get("ok") for r in by.get(k, []) if r["kind"] == "verdict"):
            s = after[k]
            out.append({"load": k, "repetition": j // 4, "view": loads[k]["view"], "budget": loads[k]["budget"], "chrome": s["chrome"],
                        "rssMiB": sum(p["rssMiB"] for p in s["chrome"]), "swapMiB": sum(p["swapMiB"] for p in s["chrome"]),
                        "memAvailableMiB": s.get("memAvailableMiB"), "swapUsedMiB": s.get("swapUsedMiB")})
    return out


def memory_pairs(rows: list[dict]) -> dict[tuple, float]:
    """Cell M's pairs, worker − page Chrome RSS and swap at one budget in one repetition, by (repetition, budget)."""
    pair: dict[tuple, dict] = {}
    for r in rows:
        pair.setdefault((r["repetition"], r["budget"]), {})[r["view"]] = r["rssMiB"] + r["swapMiB"]
    return {key: p["worker"] - p["page"] for key, p in pair.items() if len(p) == 2}


def memory(run: Path, prefix: str = "") -> list[float]:
    return list(memory_pairs(memory_loads(run, prefix)).values())


def costs(measures: dict, memory_pairs: list[float]) -> list[str]:
    """What round 2 shows the worker costing past its SDM, beyond the class's own measures (§The decision rule's tie)."""
    out = ["frame change idle"] if measures.get("frame change idle", {}).get("class") == "page better" else []
    if memory_pairs and min(memory_pairs) > MEMORY_SDM_MIB:
        out.append(f"memory after loads, +{min(memory_pairs):.0f} MiB at least in {len(memory_pairs)} pairs")
    return out


def resolved(r: dict, undecided: str = "not decided") -> str:
    """A tie reads as the worker's (round 1's busy page) unless it shows a worker cost: then as the page's. The
    desktop's `not decided` reads as a tie (`undecided`)."""
    verdict = undecided if r["verdict"] == "not decided" else r["verdict"]
    return "page" if verdict == "tie" and r["costs"] else verdict


VIEW = {("worker", "worker"): "the view worker, for both", ("worker", "tie"): "the view worker, for both",
        ("worker", "page"): "the view worker (the phone is the target); the desktop's loss to the owner",
        ("tie", "worker"): "the view worker (better on one, worse on none)",
        ("tie", "tie"): "the view worker, by round 1's busy page (round 2 shows no worker cost)", ("tie", "page"): "the page view"}


def view(phone: str, desktop: str | None) -> str:
    if phone == "page":
        return "the page view, for both"
    if phone == "not decided":
        return "no decision: the numbers to the owner, nothing removed"
    return VIEW[(phone, "tie" if desktop in (None, "not decided") else desktop)]


def chosen(phone: dict, desktop: dict | None) -> str:
    """The view from each device's read, its ties resolved."""
    return view(resolved(phone), desktop and resolved(desktop, "tie"))


def third_shape(ps: list[tuple[dict, dict]], measures: dict) -> bool:
    """§The third shape: the worker view loses ground on its own thread, idle, with that thread's gaps or slow uploads."""
    workers = [w for _, w in ps]
    idle_cost = (st.median(w.get("cine idle", 0) for w in workers) > 0
                 or measures.get("frame change idle", {}).get("interval", [0])[0] > SDM["frame change idle"])
    phases = [t for w in workers for t in w["thread"] if t["phase"] in ("cine idle", "steps idle")]
    uploads = [ms for t in phases for _, ms, up in t["paints"] if up]
    return idle_cost and (any(t["gaps"] for t in phases) or (bool(uploads) and st.median(uploads) > 100))


def read(run: Path, cells: tuple[str, ...], prefix: str = "") -> dict:
    out = {}
    for cell in cells:
        ps = pairs(run, cell, prefix)
        names = [m for m in SDM if any(m in p and m in w for p, w in ps)]
        out[cell] = {"pairs": len(ps), "measures": {m: measure(ps, m) for m in names}}
        out[cell]["third shape"] = third_shape(ps, out[cell]["measures"]) if ps else False
    measures = judged(out)
    return {"cells": out, "verdict": device(measures), "costs": costs(measures, memory(run, prefix))}


def judged(cells: dict) -> dict:
    """The measures a device is judged on: cell 3's or D's, and cell W's drag alone (its fill runs under the drags)."""
    return {m: v for cell, c in cells.items() for m, v in c["measures"].items() if cell != "W" or m == "drag"}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--phone", type=Path)
    ap.add_argument("--desktop", type=Path)
    ap.add_argument("--prefix", default="", help="round 1's files: plan-cell3.json, beacon-cell3.jsonl, … (--prefix -cell3)")
    a = ap.parse_args()
    phone = read(a.phone, ("3", "W"), a.prefix) if a.phone else None
    desktop = read(a.desktop, ("D",)) if a.desktop else None
    for name, r in (("phone", phone), ("desktop", desktop)):
        if not r:
            continue
        for cell, c in r["cells"].items():
            print(f"{name}, cell {cell}: {c['pairs']} pairs" + ("; the third shape is called for" if c["third shape"] else ""))
            for m, v in c["measures"].items():
                if "interval" in v:
                    print(f"  {m}: n {v['n']}, page {v['page']:.1f}, w − p {v['diff']:.1f} [{v['interval'][0]:.1f}, {v['interval'][1]:.1f}], SDM {v['sdm']}: {v['class']}")
                else:
                    print(f"  {m}: n {v['n']}: {v['class']}")
        print(f"{name}: {r['verdict']}")
        if r["costs"]:
            print(f"{name}, the worker costs more: {'; '.join(r['costs'])}" + (" (the tie read as page)" if resolved(r, "tie" if name == "desktop" else "not decided") != r["verdict"] else ""))
    if phone:
        print(f"the view: {chosen(phone, desktop)}")
    rows = memory_loads(a.phone, a.prefix) if a.phone else []
    for r in rows:
        each = ", ".join(f"{p.get('name', '?')} {p['rssMiB']} + {p['swapMiB']}" for p in r["chrome"])
        print(f"phone, cell M, load {r['load']} (repetition {r['repetition']}, {r['view']} {r['budget']}): Chrome rss {r['rssMiB']} + swap "
              f"{r['swapMiB']} = {r['rssMiB'] + r['swapMiB']} MiB ({each}); the phone: available {r['memAvailableMiB']}, swap used {r['swapUsedMiB']}")
    for (rep, budget), d in memory_pairs(rows).items():
        print(f"phone, cell M, repetition {rep}, budget {budget}: worker − page {d:+.0f} MiB")
    for arm, v in (stores(a.phone, a.prefix) if a.phone else {}).items():
        print(f"phone, cell S, {arm}: " + ", ".join(f"{x} {round(v[x], 1):g}" for x in v))
    for name, run in (("phone", a.phone), ("desktop", a.desktop)):
        if run and (run / "served.jsonl").exists():
            loads = code(run)
            asked = [k for k, c in sorted(loads.items()) if not c["files"]]
            wrong = {k: sorted(c["differ"]) for k, c in sorted(loads.items()) if c["differ"]}
            print(f"{name}, code: {len(loads)} loads; " + ("each asked for its code and was answered the commit's" if not asked and not wrong else
                  f"asked for none: {asked or '-'}; not the commit's: {wrong or '-'}"))


if __name__ == "__main__":
    main()
