#!/usr/bin/env python3
"""Each check of a net-check run placed in the server arm lab/host/arms.sh was serving: a check whose stamps lie inside one
slot, `margin_ms` clear of its ends (the two clocks' offset), takes that slot's arm; any other is dropped, said why.

  assign.py SWITCH_LOG ROWS [--margin-ms N] > rows.jsonl    ROWS: lab/net-client/read.sh's output
"""
import json
import re
import sys

STAMP = re.compile(r"round=(\d+) arm=(\S+) stamp t0=(\d+) t1=(\d+) rcvbuf_errors=(\d+) (\d+) exit=(\S+)")
LINE = re.compile(r"round=(\d+) arm=(\S+) (.*)")


def checks(lines):
    """Each stamped check with its run's job and region and the lines it printed."""
    found, job, region = [], None, None
    for line in lines:
        if line.startswith("job "):
            job = line.split()[1]
        elif line.startswith("region="):
            region = line.split()[0].split("=", 1)[1]
        elif m := STAMP.fullmatch(line.strip()):
            found.append({"job": job, "region": region, "round": int(m[1]), "client": m[2], "t0": int(m[3]), "t1": int(m[4]),
                          "rcvbuf_errors": int(m[6]) - int(m[5]), "exit": m[7], "lines": []})
        elif (m := LINE.fullmatch(line.strip())) and found and (found[-1]["round"], found[-1]["client"]) == (int(m[1]), m[2]):
            found[-1]["lines"].append(m[3])
            if m[3].startswith("jump "):
                found[-1]["jump"] = json.loads(m[3][len("jump "):])
    return found


def assigned(check, slots, margin_ms):
    """The check with its slot's arm, slot and block; or with why it was dropped."""
    for slot in slots:
        if slot["start"] + margin_ms <= check["t0"] and check["t1"] <= slot["end"] - margin_ms:
            return {**check, "arm": slot["arm"], "slot": slot["slot"], "block": slot["block"]}
    overlaps = [s for s in slots if check["t0"] < s["end"] and s["start"] < check["t1"]]
    return {**check, "dropped": "within a slot's margin or across a switch" if overlaps else "outside every slot"}


def main(argv):
    margin_ms = int(argv[argv.index("--margin-ms") + 1]) if "--margin-ms" in argv else 1000
    with open(argv[0]) as log:
        slots = [row for row in map(json.loads, log) if "arm" in row]
    with open(argv[1]) as rows:
        placed = [assigned(c, slots, margin_ms) for c in checks(rows)]
    for row in placed:
        print(json.dumps(row))
    kept = [r["arm"] for r in placed if "arm" in r]
    counts = ", ".join(f"{arm} {kept.count(arm)}" for arm in dict.fromkeys(s["arm"] for s in slots))
    print(f"{len(kept)} of {len(placed)} checks placed: {counts}; {len(placed) - len(kept)} dropped", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1:])
