"""The phone's verdict table from a sitting's visits, and the pass bar's outcome:
docs/app/evidence/link-total-cost.md §The S23 sitting.

  python3 -I table.py OUT SERIES.sbnd
"""
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import read  # noqa: E402
import wakes  # noqa: E402

BASE, BAR = "wt", "ws"
LEADERS = ("port", "journal")
WITHIN = 1.10
ASK_SLACK_MS = 1.0
# Tenths of a degree, as `dumpsys battery` gives them.
HOT = 400
LONGEST_S = 900
ROUNDS_NEEDED = 2
CONGESTION = "bbr-bound"


def counted(row: dict, visit: dict) -> bool:
    battery_before = (visit.get("battery") or [""])[0]
    temperature = next((int(f.split(":")[1]) for f in battery_before.split() if f.startswith("temperature:")), 0)
    return (not row["miss"] and temperature <= HOT and (row["visit_s"] or 0) <= LONGEST_S and "fills_window" in row
            and visit.get("congestion") == CONGESTION)


def cells(rows: list) -> dict:
    """Per (arm, decode): counted visits, the medians over them, and the processor's ratio to the same round's base."""
    out = {}
    for decode in (False, True):
        base = {r["round"]: r["fills_window"]["cpu_s_per_gib"] for r in rows if r["counted"] and r["decode"] == decode and r["arm"] == BASE}
        for arm in sorted({r["arm"] for r in rows if r["decode"] == decode}):
            mine = [r for r in rows if r["counted"] and r["decode"] == decode and r["arm"] == arm]
            med = lambda f: round(statistics.median(v), 3) if (v := [x for r in mine if (x := f(r)) is not None]) else None
            ratios = [r["fills_window"]["cpu_s_per_gib"] / base[r["round"]] for r in mine if base.get(r["round"])]
            out[arm, decode] = {
                "rounds": len({r["round"] for r in mine}),
                "misses": sum(1 for r in rows if r["decode"] == decode and r["arm"] == arm and not r["counted"]),
                "cpu": med(lambda r: r["fills_window"]["cpu_s_per_gib"]),
                "ratio": round(statistics.median(ratios), 3) if ratios else None,
                "range": (round(min(ratios), 3), round(max(ratios), 3)) if ratios else None,
                "ui": med(lambda r: r["fills_window"]["ui_s"] / (r["bytes"] / read.GIB)),
                "renderer": med(lambda r: r["fills_window"]["renderer_main_s"] / (r["bytes"] / read.GIB)),
                "pss": med(lambda r: r["peak_pss_mib"]),
                "ask": med(lambda r: r["ask_ms"]),
            }
    return out


def outcome(c: dict) -> str:
    short = [f"{a} decode {'on' if d else 'off'}" for a in (BASE, BAR, *LEADERS) for d in (False, True)
             if c.get((a, d), {}).get("rounds", 0) < ROUNDS_NEEDED]
    if short:
        return "not decided: under two counted rounds for " + ", ".join(short) + f" (a visit counts only under the server's {CONGESTION})"
    failed = off_bar(c, BAR)
    if not failed:
        return f"{BAR} stays on the bar: the first version keeps the local socket"
    held = [a for a in LEADERS if not off_bar(c, a)]
    if not held:
        return f"{BAR} is off the bar ({'; '.join(failed)}), and so are {' and '.join(LEADERS)}: the first version keeps the local socket"
    leader = min(held, key=lambda a: c[a, True]["cpu"])
    return f"{BAR} is off the bar ({'; '.join(failed)}): {leader} leads, the lower processor a GiB decode on of those on the bar"


def off_bar(c: dict, arm: str) -> list:
    """The halves of the bar `arm` fails against the base, decode off and on."""
    failed = []
    for d in (False, True):
        mine, base = c[arm, d], c[BASE, d]
        if mine["ratio"] is None or mine["ratio"] > WITHIN:
            failed.append(f"processor decode {'on' if d else 'off'} {mine['ratio']} × {BASE}")
        if mine["ask"] is None or mine["ask"] > max(base["ask"] * WITHIN, base["ask"] + ASK_SLACK_MS):
            failed.append(f"asked frame decode {'on' if d else 'off'} {mine['ask']} ms against {base['ask']}")
    return failed


def table(c: dict) -> str:
    head = "| decode | arm | rounds | misses | processor s a GiB | × wt (range) | UI thread s a GiB | renderer main s a GiB | peak PSS MiB | asked frame ms |"
    lines = [head, "|" + " --- |" * (head.count(" | ") + 1)]
    for (arm, d), v in sorted(c.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        rng = f" ({v['range'][0]}–{v['range'][1]})" if v["range"] else ""
        lines.append(f"| {'on' if d else 'off'} | {arm} | {v['rounds']} | {v['misses']} | {v['cpu']} | {v['ratio']}{rng} | "
                     f"{v['ui']} | {v['renderer']} | {v['pss']} | {v['ask']} |")
    return "\n".join(lines)


def main(out: str, sbnd: str) -> None:
    root = Path(out)
    clk_tck = next((int(l.split("=")[1]) for l in (root / "device-arms.txt").read_text().splitlines() if l.startswith("clk_tck=")), 100)
    fill = read.series_bytes(Path(sbnd))
    rows = []
    for d in sorted(root.glob("*-*-d[01]")):
        if (d / "visit.json").exists():
            row = wakes.visit_row(d, clk_tck, fill)
            row["counted"] = counted(row, json.loads((d / "visit.json").read_text()))
            rows.append(row)
    c = cells(rows)
    print(table(c))
    print()
    print(outcome(c))


if __name__ == "__main__":
    main(*sys.argv[1:])
