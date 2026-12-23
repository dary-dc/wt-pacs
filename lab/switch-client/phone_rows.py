#!/usr/bin/env python3
"""One line per switch of each cycle phone.py ran, each wait by emulated_rows.py's rule, then per ask, cellular
presence, switch and arm the medians, and D1 − E-os by round:
docs/native/evidence/native-migration.md §5.3 reads them.

  phone_rows.py OUT_DIR...   each a phone.py --out directory
"""
import json
import sys
from pathlib import Path
from statistics import median

from emulated_rows import _ms, rows, wait_columns, waited

UNSTRADDLED = "no frame in flight at the switch"  # NM §5.3: such a fill round is reported, not counted
SWITCH = {"svc wifi disable": "lost", "svc wifi enable": "back"}
COLS = ["cycle", "block", "ask", "setting", "cellular", "arm", "attempt", "exit", "switch", "end", "conns", "os_ms",
        "frame", "a_ms", "wait_ms", "land_ms", "part_bytes", "frame_bytes", "part", "note"]


def cycles(out_dir):
    return [c for c in map(json.loads, (out_dir / "rounds.jsonl").read_text().splitlines()) if c["event"] == "cycle"]


def lines(out_dir, cycle):
    r = rows(out_dir / cycle["rows"])
    end = next((n for t, e, f, b, n in r if e == "end"), "none")
    about = {"cycle": cycle["cycle"], "block": cycle["block"], "ask": cycle["ask"], "setting": cycle["always_on"],
             "cellular": int(cycle["cellular_present"]), "arm": cycle["arm"], "attempt": cycle["attempt"],
             "exit": cycle["exit"], "end": end.split()[0],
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
        if cycle.get("straddles") is False:
            out.append({**line, "note": UNSTRADDLED})
            continue
        frame, t_ask, t_last, size = timed
        line.update(wait_columns(frame, t_ask, t_last, t_sw))
        part = [b for t, e, f, b, n in r if e == "broken" and f == frame]
        if switch == "lost" and part:
            line.update(part_bytes=sum(part), frame_bytes=size, part=f"{sum(part) / size:.3f}")
        out.append(line)
    return out


def settings(values):
    return ",".join(sorted({str(v) for v in values}))


def print_summary(found):
    last = {}
    for line in found:
        # a round is one block's (ask, setting); §5.3 groups it by the cellular presence its cycles logged
        key = (line["ask"], line["setting"], line.get("switch"), line["arm"], line["block"])
        if line["attempt"] >= last.get(key, {"attempt": 0})["attempt"]:
            last[key] = line
    groups, pairs, apart = {}, {}, {}
    for (ask, setting, switch, arm, block), line in last.items():
        groups.setdefault((ask, line["cellular"], switch, arm), []).append(line)
        eos = last.get((ask, setting, switch, "E-os", block), {})
        if arm != "D1" or not eos:
            continue
        cellular = line["cellular"] if line["cellular"] == eos["cellular"] else "mixed"
        if UNSTRADDLED in (line.get("note"), eos.get("note")):
            apart[(ask, cellular, switch)] = apart.get((ask, cellular, switch), 0) + 1
        elif "wait_ms" in line and "wait_ms" in eos:
            pairs.setdefault((ask, cellular, switch), []).append((setting, line["wait_ms"] - eos["wait_ms"]))
    print("\n# ask\tcellular\tswitch\tarm\tsettings\tcycles\tdone\twaits\tmedian_wait_ms\tmedian_land_ms\treported",
          file=sys.stderr)
    for (ask, cellular, switch, arm), group in sorted(groups.items(), key=str):
        counted = [g for g in group if g.get("note") != UNSTRADDLED]
        waits = [g["wait_ms"] for g in counted if "wait_ms" in g]
        lands = [g["land_ms"] for g in counted if "land_ms" in g]
        print(f"{ask}\t{cellular}\t{switch}\t{arm}\t{settings(g['setting'] for g in counted)}\t{len(counted)}\t"
              f"{sum(g['end'] == 'done' for g in counted)}\t{len(waits)}\t{median(waits) if waits else ''}\t"
              f"{median(lands) if lands else ''}\t{len(group) - len(counted)}", file=sys.stderr)
    print("\n# ask\tcellular\tswitch\tsettings\trounds\tmedian_D1_minus_E-os_wait_ms\tpositive\treported",
          file=sys.stderr)
    for key in sorted(pairs.keys() | apart.keys(), key=str):
        paired = pairs.get(key, [])
        diffs = [d for _, d in paired]
        print("\t".join(map(str, key)) + f"\t{settings(s for s, _ in paired)}\t{len(diffs)}\t"
              f"{median(diffs) if diffs else ''}\t{sum(d > 0 for d in diffs)}\t{apart.get(key, 0)}", file=sys.stderr)


def main():
    found = [line for out_dir in map(Path, sys.argv[1:]) for c in cycles(out_dir) for line in lines(out_dir, c)]
    print("\t".join(COLS))
    for line in found:
        print("\t".join(str(line.get(c, "")) for c in COLS))
    print_summary(found)


if __name__ == "__main__":
    main()
