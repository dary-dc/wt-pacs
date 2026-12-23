#!/usr/bin/env python3
"""Reads a first_version.py --depths run against docs/native/evidence/nearby-depth.md: one line a run into
OUT/depth.tsv, then each prediction's count on standard output.

  nearby_depth_rows.py OUT    (OUT/k1, OUT/k2 as first_version.py --depths 1,2 writes them)
"""
import sys
from pathlib import Path

from first_version_rows import first, rows, steps

OWED = 4  # the read cells switch after frame 4's ask
BAND_S = (0.304, 0.342)  # a late frame at k = 1 only at φ inside, the page's N2 and N3
SURE_S = (0.314, 0.332)  # and one in every round at φ inside
COLUMNS = ["depth", "cell", "round", "arm", "phi_s", "owed_wait_s", "owed_slack_s", "late_n", "late_max_s", "end"]


def one(run, depth, cell, arm, rnd):
    """A run's line: the frame owed at the switch (asked again) and its wait from Wi-Fi lost, its due less its last
    byte (negative: late), and every frame's lateness."""
    rs = rows(run / "rows.tsv")
    st = steps(run / "switch.tsv")
    clock = float(first(rs, "clock")[4].split("=")[1]) / 1e9
    line = dict.fromkeys(COLUMNS, "")
    line.update(depth=depth, cell=cell, round=rnd, arm=arm)
    end = first(rs, "end")
    line["end"] = end[4].split()[0] if end else "none"
    if "wifi_lost" not in st:
        line["end"] = "no-switch"
        return line
    lost = st["wifi_lost"][0] - clock
    asks = [t for t, e, f, _, _ in rs if e == "ask" and f == OWED]
    line["phi_s"] = lost - asks[0]
    due = {f: t for t, e, f, _, _ in rs if e == "due"}
    whole = {f: t for t, e, f, _, _ in rs if e == "last_byte"}
    if line["end"] == "done" and any(f not in whole for f in due):
        line["end"] = "frame-never-whole"
    if len(asks) > 1 and OWED in whole:
        line["owed_wait_s"] = whole[OWED] - lost
        line["owed_slack_s"] = due[OWED] - whole[OWED]
    late = [whole[f] - due[f] for f in due if f in whole and whole[f] > due[f]]
    line["late_n"], line["late_max_s"] = len(late), max(late, default=0.0)
    return line


def load(out):
    lines = []
    for order in sorted(out.glob("k*/*/order.tsv")):
        depth, cell = int(order.parent.parent.name[1:]), order.parent.name
        for entry in order.read_text().splitlines():
            if entry.startswith("#"):
                continue
            rnd, arm, _, code = entry.split("\t")
            line = one(order.parent / f"{int(rnd):02d}-{arm}", depth, cell, arm, int(rnd))
            if code != "0" and line["end"] == "done":
                line["end"] = f"exit-{code}"
            lines.append(line)
    return lines


def summary(lines):
    out = []
    say = out.append
    done = [x for x in lines if x["end"] == "done"]
    misses = [x for x in lines if x["end"] != "done"]
    say(f"runs {len(lines)}, misses {len(misses)}: " + ", ".join(
        f"k{m['depth']}/{m['cell']}/{m['round']}/{m['arm']} {m['end']}" for m in misses))
    for key in sorted({(x["depth"], x["cell"], x["arm"]) for x in done}):
        runs = [x for x in done if (x["depth"], x["cell"], x["arm"]) == key]
        late = [x for x in runs if x["late_n"]]
        waits = [x["owed_wait_s"] for x in runs if x["owed_wait_s"] != ""]
        slack = [x["owed_slack_s"] for x in runs if x["owed_slack_s"] != ""]
        say(f"k{key[0]} {key[1]} {key[2]}: late in {len(late)} of {len(runs)} rounds"
            f" (phi, by: {[(round(x['phi_s'], 3), round(x['late_max_s'], 3)) for x in late]});"
            f" owed frame's wait {fmt_range(waits)}, its slack {fmt_range(slack)}")
    k2_late = [x for x in done if x["depth"] == 2 and x["late_n"]]
    say(f"N1 k2: late in {len(k2_late)} runs (refuted if any)")
    k1 = [x for x in done if x["depth"] == 1 and x["arm"] != "move"]
    outside = [x for x in k1 if x["late_n"] and not BAND_S[0] < x["phi_s"] < BAND_S[1]]
    missed = [x for x in k1 if not x["late_n"] and SURE_S[0] < x["phi_s"] < SURE_S[1]]
    say(f"N2/N3 k1 reconnect arms: late outside phi {BAND_S}: {len(outside)}; on time inside {SURE_S}: {len(missed)}"
        f" (refuted if either)")
    moved = [x for x in done if x["arm"] == "move" and x["late_n"]]
    say(f"N4 move: late in {len(moved)} runs (refuted if any)")
    return out


def fmt_range(xs):
    return f"{min(xs):.4f}-{max(xs):.4f} s ({len(xs)})" if xs else "none"


def main():
    out = Path(sys.argv[1])
    lines = load(out)
    fmt = lambda v: f"{v:.4f}" if isinstance(v, float) else str(v)  # noqa: E731
    with open(out / "depth.tsv", "w") as f:
        f.write("\t".join(COLUMNS) + "\n")
        for line in lines:
            f.write("\t".join(fmt(line[c]) for c in COLUMNS) + "\n")
    print("\n".join(summary(lines)))


if __name__ == "__main__":
    main()
