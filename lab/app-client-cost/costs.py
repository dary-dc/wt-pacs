"""Each visit's cost from its samples, and the ratios between arms per round: costs.py OUT > rows.jsonl, the verdict on stderr.

OUT holds <round>-<arm>/ as run.sh leaves them. docs/app/evidence/client-cost-emulated.md §Order and counting
"""
import json
import re
import statistics
import sys
from pathlib import Path

ARMS = ("kept", "compose", "browser")
MEASURES = ("peak_kb", "after_kb", "cpu_ticks")
KILL = re.compile(r"\b(am_kill|killinfo)\s*: \[(.*)\]")


def arms_own(samples: list, before: set) -> list:
    """The samples less the processes alive before the launch (`before.jsonl`'s pids): other apps' web view processes."""
    return [{**s, "procs": [p for p in s["procs"] if p["pid"] not in before]} for s in samples]


def cost(samples: list) -> dict:
    """Peak and last summed PSS; processor ticks summed per pid, less what a pid already had in the first sample."""
    sums = [sum(p["pss_kb"] for p in s["procs"]) for s in samples]
    first = {p["pid"]: p.get("ticks", 0) for p in samples[0]["procs"]} if samples else {}
    last = {}
    for s in samples:
        for p in s["procs"]:
            if "ticks" in p:
                last[p["pid"]] = p["ticks"]
    return {
        "peak_kb": max(sums, default=0),
        "after_kb": sums[-1] if sums else 0,
        "cpu_ticks": sum(t - first.get(pid, 0) for pid, t in last.items()),
        "samples": len(samples),
        "names": sorted({p["name"] for s in samples for p in s["procs"]}),
    }


def kills(events: str, samples: list, result) -> list:
    """The system's kills of the arm's processes, by pid or its main process's package, and the shell's lost renderer.

    A web view's processes are shared by every app, so they count by pid only: §On a phone's kill rule.
    """
    pids = {p["pid"] for s in samples for p in s["procs"]}
    packages = {p["name"] for s in samples for p in s["procs"] if ":" not in p["name"]}
    found = []
    for line in events.splitlines():
        m = KILL.search(line)
        f = m.group(2).split(",") if m else []
        if m and m.group(1) == "killinfo" and f[0].isdigit() and int(f[0]) in pids:
            found.append(line.strip())
        elif m and m.group(1) == "am_kill" and len(f) >= 5 and f[1].isdigit() and (int(f[1]) in pids or f[2].partition(":")[0] in packages):
            reason = ",".join(f[4:])
            if "isolated not needed" not in reason and not reason.startswith("stop "):
                found.append(line.strip())
    native = result.get("native") if isinstance(result, dict) else None
    events = native.get("events", []) if isinstance(native, dict) else []
    found += [e for e in events if isinstance(e, str) and "render process gone" in e]
    return found


def exact_page(result: dict) -> bool:
    """Every frame the fill took matched; the fill whole, or ended at the page's memory window (its status's `fill N ms`)."""
    p = (result or {}).get("page") or {}
    n, got = p.get("n"), p.get("received")
    whole = got == n or (bool(got) and " · fill " in (p.get("status") or ""))
    return bool(n) and whole and not p.get("error") and not p.get("errors") and p.get("exact") == got and p.get("inexact") == 0


def read_samples(path: Path) -> list:
    return [json.loads(line) for line in path.read_text().splitlines() if line.startswith("{")] if path.exists() else []


def rows(out: Path):
    verdicts = {}
    verdict_file = out / "compose-verdict.jsonl"
    if verdict_file.exists():
        for line in verdict_file.read_text().splitlines():
            if line.startswith("{"):
                v = json.loads(line)
                verdicts[v.get("visit", "").split("-")[0]] = v.get("pass") is True
    visits = [d for d in out.glob("*-*") if d.name.partition("-")[0].isdigit() and d.name.partition("-")[2] in ARMS]
    for d in sorted(visits, key=lambda d: (int(d.name.partition("-")[0]), d.name)):
        rnd, _, arm = d.name.partition("-")
        samples = arms_own(read_samples(d / "samples.jsonl"), {p["pid"] for s in read_samples(d / "before.jsonl") for p in s["procs"]})
        visit = json.loads((d / "visit.json").read_text())
        exact = verdicts.get(rnd, False) if arm == "compose" else exact_page(visit.get("result"))
        events = (d / "events.txt").read_text(errors="replace") if (d / "events.txt").exists() else ""
        killed = kills(events, samples, visit.get("result"))
        yield {"round": int(rnd), "arm": arm, "exact": exact and not killed, "killed": killed, **visit, **cost(samples)}


def ratios(all_rows: list) -> dict:
    """Per measure, each arm over Compose's in the rounds where both visits were exact: median and range."""
    by = {(r["round"], r["arm"]): r for r in all_rows if r["exact"]}
    out = {}
    for arm in ("kept", "browser"):
        for m in MEASURES:
            rs = [by[(n, arm)][m] / by[(n, "compose")][m] for n in sorted({r for r, _ in by})
                  if (n, arm) in by and (n, "compose") in by and by[(n, "compose")][m]]
            out[f"{arm}/compose {m}"] = {"rounds": len(rs), "median": round(statistics.median(rs), 3) if rs else None,
                                         "range": [round(min(rs), 3), round(max(rs), 3)] if rs else None}
    return out


def main(out: str) -> None:
    all_rows = list(rows(Path(out)))
    for r in all_rows:
        print(json.dumps(r))
    misses = [f"{r['round']}-{r['arm']}" for r in all_rows if not r["exact"]]
    killed = [f"{r['round']}-{r['arm']}" for r in all_rows if r["killed"]]
    print(json.dumps({"misses": misses, "killed": killed, "ratios": ratios(all_rows)}, indent=1), file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:])
