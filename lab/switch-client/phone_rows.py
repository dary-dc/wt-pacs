#!/usr/bin/env python3
"""One line per switch of each cycle phone.py ran, each wait by emulated_rows.py's rule, then per condition, switch and
arm the medians, and D1 − E-os by block: docs/native/evidence/native-migration.md §5.3 reads them.

  phone_rows.py OUT_DIR...   each a phone.py --out directory
"""
import json
import sys
from pathlib import Path
from statistics import median

from emulated_rows import _ms, rows, wait_columns, waited

SWITCH = {"svc wifi disable": "lost", "svc wifi enable": "back"}
COLS = ["cycle", "block", "condition", "arm", "attempt", "exit", "switch", "end", "conns", "os_ms", "frame", "a_ms",
        "wait_ms", "land_ms", "part_bytes", "frame_bytes", "part", "note"]


def cycles(out_dir):
    return [c for c in map(json.loads, (out_dir / "rounds.jsonl").read_text().splitlines()) if c["event"] == "cycle"]


def lines(out_dir, cycle):
    r = rows(out_dir / cycle["rows"])
    end = next((n for t, e, f, b, n in r if e == "end"), "none")
    about = {"cycle": cycle["cycle"], "block": cycle["block"], "condition": f"{cycle['ask']}-{cycle['always_on']}",
             "arm": cycle["arm"], "attempt": cycle["attempt"], "exit": cycle["exit"], "end": end.split()[0],
             "conns": end.split("conns=")[1].split()[0] if "conns=" in end else "?"}
    switches = [(t, SWITCH.get(n, n)) for t, e, f, b, n in r if e == "switch"]
    if not switches:
        return [{**about, "note": "no switch row"}]
    out = []
    for t_sw, switch in switches:
        line = {**about, "switch": switch}
        line["os_ms"] = _ms(next((t for t, e, f, b, n in r if e == "netlink" and t >= t_sw), None), t_sw)
        timed = waited(r, t_sw)
        if timed is None:
            out.append({**line, "note": "no frame landed after the switch"})
            continue
        frame, t_ask, t_last, size = timed
        line.update(wait_columns(frame, t_ask, t_last, t_sw))
        part = [b for t, e, f, b, n in r if e == "broken" and f == frame]
        if switch == "lost" and part:
            line.update(part_bytes=sum(part), frame_bytes=size, part=f"{sum(part) / size:.3f}")
        out.append(line)
    return out


def print_summary(found):
    print("\n# condition\tswitch\tarm\tcycles\tdone\tmedian_wait_ms\tmedian_land_ms", file=sys.stderr)
    last = {}
    for line in found:
        key = (line["condition"], line.get("switch"), line["arm"], line["block"])
        if line["attempt"] >= last.get(key, {"attempt": 0})["attempt"]:
            last[key] = line
    groups = {}
    for (condition, switch, arm, _), line in last.items():
        groups.setdefault((condition, switch, arm), []).append(line)
    for (condition, switch, arm), group in sorted(groups.items(), key=str):
        waits = [g["wait_ms"] for g in group if "wait_ms" in g]
        lands = [g["land_ms"] for g in group if "land_ms" in g]
        print(f"{condition}\t{switch}\t{arm}\t{len(group)}\t{sum(g['end'] == 'done' for g in group)}\t"
              f"{median(waits) if waits else ''}\t{median(lands) if lands else ''}", file=sys.stderr)
    print("\n# condition\tswitch\tblocks\tmedian_D1_minus_E-os_wait_ms\tpositive", file=sys.stderr)
    for condition, switch in sorted({(c, s) for c, s, _, _ in last}, key=str):
        diffs = [last[(condition, switch, "D1", b)]["wait_ms"] - last[(condition, switch, "E-os", b)]["wait_ms"]
                 for c, s, a, b in last if (c, s, a) == (condition, switch, "D1")
                 and "wait_ms" in last[(c, s, a, b)] and "wait_ms" in last.get((c, s, "E-os", b), {})]
        if diffs:
            print(f"{condition}\t{switch}\t{len(diffs)}\t{median(diffs)}\t{sum(d > 0 for d in diffs)}", file=sys.stderr)


def main():
    found = [line for out_dir in map(Path, sys.argv[1:]) for c in cycles(out_dir) for line in lines(out_dir, c)]
    print("\t".join(COLS))
    for line in found:
        print("\t".join(str(line.get(c, "")) for c in COLS))
    print_summary(found)


if __name__ == "__main__":
    main()
