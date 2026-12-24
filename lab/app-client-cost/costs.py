"""Each visit's cost from its samples, and the ratios between arms per round: costs.py OUT > rows.jsonl, the verdict on stderr.

OUT holds <round>-<arm>/ as run.sh leaves them. docs/app/evidence/client-cost-emulated.md §Order and counting
"""
import json
import statistics
import sys
from pathlib import Path

PACKAGES = {"kept": "net.wtpacs.viewershell", "compose": "net.wtpacs.composeapp", "browser": "com.android.chrome"}
ARMS = tuple(PACKAGES)
MEASURES = ("peak_kb", "after_kb", "cpu_ticks")


def cost(samples: list, before: dict) -> dict:
    """Peak and last summed PSS; processor ticks summed per pid, less what `before` (pid: ticks before the launch) held."""
    sums = [sum(p["pss_kb"] for p in s["procs"]) for s in samples]
    last = {}
    for s in samples:
        for p in s["procs"]:
            if "ticks" in p:
                last[p["pid"]] = p["ticks"]
    return {
        "peak_kb": max(sums, default=0),
        "after_kb": sums[-1] if sums else 0,
        "cpu_ticks": sum(t - before.get(pid, 0) for pid, t in last.items()),
        "samples": len(samples),
        "names": sorted({p["name"] for s in samples for p in s["procs"]}),
    }


def before_launch(visit_dir: Path, arm: str, samples: list) -> dict:
    """Each pid's ticks in the sample taken before the launch; a run without one, the first sample less the arm's package,
    which run.sh force-stops before every launch."""
    pre = visit_dir / "before.jsonl"
    procs = json.loads(pre.read_text())["procs"] if pre.exists() else [
        p for p in (samples[0]["procs"] if samples else []) if not p["name"].startswith(PACKAGES[arm])]
    return {p["pid"]: p.get("ticks", 0) for p in procs}


def exact_page(result: dict) -> bool:
    p = (result or {}).get("page") or {}
    n = p.get("n")
    return bool(n) and not p.get("error") and not p.get("errors") and p.get("received") == n and p.get("exact") == n and p.get("inexact") == 0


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
        samples = [json.loads(line) for line in (d / "samples.jsonl").read_text().splitlines() if line.startswith("{")]
        visit = json.loads((d / "visit.json").read_text())
        exact = verdicts.get(rnd, False) if arm == "compose" else exact_page(visit.get("result"))
        yield {"round": int(rnd), "arm": arm, "exact": exact, **visit, **cost(samples, before_launch(d, arm, samples))}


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
    print(json.dumps({"misses": misses, "ratios": ratios(all_rows)}, indent=1), file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:])
