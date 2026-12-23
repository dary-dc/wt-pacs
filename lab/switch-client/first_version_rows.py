#!/usr/bin/env python3
"""Reads first_version.py's runs against docs/native/evidence/first-version.md §5: one line a run into OUT/runs.tsv,
then each prediction's count over the rounds on standard output.

  first_version_rows.py OUT
"""
import re
import sys
from pathlib import Path

from emulated_rows import server_lines

FRAME = 593 * 1024 + 8  # the envelope's length as the client counts it
RATE_BPS = 20e6
X_F = FRAME * 8 / RATE_BPS
LATE_LINE_S = 0.100
COLUMNS = ["cell", "round", "arm", "phi_s", "d_rt_s", "ready_s", "late_n", "late_s", "jump_wait_s", "half_f",
           "dx_s", "lost_s", "end"]


def rows(path):
    out = []
    for line in path.read_text().splitlines()[1:]:
        t, event, frame, size, note = line.split("\t")
        out.append((int(t) / 1e6, event, None if frame == "-" else int(frame), None if size == "-" else int(size), note))
    return sorted(out, key=lambda r: r[0])


def steps(path):
    """The switch's steps: name to (seconds on CLOCK_MONOTONIC, seconds on CLOCK_REALTIME)."""
    out = {}
    for line in path.read_text().splitlines():
        mono, real, name = line.split("\t")
        out.setdefault(name.split()[0], (int(mono) / 1e9, int(real) / 1e9, name))
    return out


def first(rs, event, note="", frame=None, after=-1.0):
    return next((r for r in rs if r[1] == event and note in r[4] and (frame is None or r[2] == frame) and r[0] > after),
                None)


def one(run, cell, arm, rnd):
    """A run's line; `end` names a miss (no switch, no end row, a frame never whole)."""
    rs = rows(run / "rows.tsv")
    st = steps(run / "switch.tsv")
    clock = float(first(rs, "clock")[4].split("=")[1]) / 1e9
    on_rows = lambda name: st[name][0] - clock if name in st else None  # noqa: E731
    line = dict.fromkeys(COLUMNS, "")
    line.update(cell=cell, round=rnd, arm=arm)
    end = first(rs, "end")
    line["end"] = end[4].split()[0] if end else "none"
    t_switch = on_rows("wifi_lost") if cell.startswith("W") else on_rows("new_path")
    t_new = on_rows("new_path")
    if t_switch is None:
        line["end"] = "no-switch"
        return line
    change = first(rs, "change", "src=", after=t_new - 0.05)
    line["d_rt_s"] = change[0] - t_new if change else ""
    ready = first(rs, "move", after=t_switch) if arm == "move" else first(rs, "handshake", "conn=1")
    line["ready_s"] = ready[0] - t_switch if ready else ""
    ask = first(rs, "ask", frame=4)
    if "read" in cell or cell == "B-dead":
        line["phi_s"] = t_switch - ask[0]
    due = {r[2]: r[0] for r in rs if r[1] == "due"}
    whole = {r[2]: r[0] for r in rs if r[1] == "last_byte"}
    if line["end"] == "done" and any(f not in whole for f in due):
        line["end"] = "frame-never-whole"
    late = [whole[f] - due[f] for f in due if f in whole and whole[f] > due[f]]
    jump = first(rs, "jump")
    if jump:
        line["jump_wait_s"] = whole.get(jump[2], float("nan")) - jump[0]
        half = first(rs, "half", frame=jump[2], after=jump[0])
        line["half_f"] = half[3] / FRAME if half else ""
        late = [whole[f] - due[f] for f in due if f in whole and whole[f] > due[f] and f != jump[2]]
    line["late_n"], line["late_s"] = len(late), sum(late)
    flight = first(rs, "in_flight", after=t_switch - 0.05)
    if flight and flight[4] != "-":
        line["dx_s"] = sum(int(fb.split(":")[1]) for fb in flight[4].split(",")) * 8 / RATE_BPS
    else:
        line["dx_s"] = 0.0
    real_switch = st["wifi_lost" if cell.startswith("W") else "new_path"][1]
    lost = [real for real, text in server_lines(run / "server.log", real_switch, real_switch + 30) if "packets lost" in text]
    line["lost_s"] = lost[0] - real_switch if lost else ""
    return line


def load(out):
    lines = []
    for order in sorted(out.glob("*/order.tsv")):
        cell = order.parent.name
        for entry in order.read_text().splitlines():
            if entry.startswith("#"):
                continue
            rnd, arm, _, code = entry.split("\t")
            line = one(order.parent / f"{int(rnd):02d}-{arm}", cell, arm, int(rnd))
            if code != "0" and line["end"] == "done":
                line["end"] = f"exit-{code}"
            lines.append(line)
    return lines


def by_round(lines, cell):
    rounds = {}
    for line in lines:
        if line["cell"] == cell:
            rounds.setdefault(line["round"], {})[line["arm"]] = line
    return [r for _, r in sorted(rounds.items())]


def ok(line):
    return line["end"] == "done"


def summary(lines):
    """Each prediction's counts as §5 words them; `None` where a cell has no complete round."""
    out = []
    say = out.append
    misses = [line for line in lines if not ok(line)]
    say(f"runs {len(lines)}, misses {len(misses)}: " + ", ".join(f"{m['cell']}/{m['round']}/{m['arm']} {m['end']}" for m in misses))
    for cell in ("W-read", "B-read"):
        for arm in ("reconnect", "make-before-break", "move"):
            runs = [r[arm] for r in by_round(lines, cell) if arm in r and ok(r[arm])]
            late = [r for r in runs if r["late_n"]]
            early = [r for r in late if r["phi_s"] < 0.30 - (r["d_rt_s"] or 0)]
            say(f"P1 {cell} {arm}: late in {len(late)} of {len(runs)} rounds"
                f" (phi {[round(r['phi_s'], 3) for r in late]}), under 0.30 s - D_rt: {len(early)}")
    jumps = [r for r in by_round(lines, "W-jump") if all(a in r and ok(r[a]) for a in ("move", "make-before-break"))]
    d = [r["move"]["jump_wait_s"] - r["make-before-break"]["jump_wait_s"] for r in jumps]
    say(f"P2 W-jump move - make-before-break (s): {[round(x, 3) for x in d]}; outside -0.16..-0.04: "
        f"{sum(not -0.16 <= x <= -0.04 for x in d)} of {len(d)}; below -0.10: {sum(x < -0.10 for x in d)}; "
        f"half_f {[round(r['move']['half_f'], 2) for r in jumps]}")
    for cell, key in (("B-jump", "jump_wait_s"), ("B-read", "late_s")):
        rs = [r for r in by_round(lines, cell) if all(a in r and ok(r[a]) for a in ("move", "make-before-break"))]
        d = [r["make-before-break"][key] - r["move"][key] for r in rs]
        say(f"P3 {cell} make-before-break - move {key}: {[round(x, 3) for x in d]}; move faster by > 0.1 s: "
            f"{sum(x > LATE_LINE_S for x in d)} of {len(d)}")
    rs = [r for r in by_round(lines, "B-jump") if all(a in r and ok(r[a]) for a in ("reconnect", "make-before-break"))]
    d = [r["reconnect"]["jump_wait_s"] - r["make-before-break"]["jump_wait_s"] for r in rs]
    pred = [0.28 + r["reconnect"]["d_rt_s"] for r in rs]
    say(f"P4 B-jump reconnect - make-before-break (s): {[round(x, 3) for x in d]}, predicted "
        f"{[round(x, 3) for x in pred]}; over 0.1 s: {sum(x > LATE_LINE_S for x in d)} of {len(d)}")
    rs = [r for r in by_round(lines, "B-dead") if all(a in r and ok(r[a]) for a in ("reconnect", "make-before-break"))]
    for r in rs:
        r["apart"] = any(r[a]["d_rt_s"] != "" and r[a]["d_rt_s"] >= 0.5 for a in ("reconnect", "make-before-break"))
    d = [r["reconnect"]["late_s"] - r["make-before-break"]["late_s"] for r in rs if not r["apart"]]
    pred = [r["reconnect"]["d_rt_s"] + 0.47 + r["reconnect"]["phi_s"] for r in rs if not r["apart"]]
    mbb_late = sum(r["make-before-break"]["late_n"] > 0 for r in rs if not r["apart"])
    say(f"P4 B-dead reconnect - make-before-break late sum (s): {[round(x, 3) for x in d]}, predicted "
        f"{[round(x, 3) for x in pred]}; over 0.1 s: {sum(x > LATE_LINE_S for x in d)} of {len(d)}; "
        f"make-before-break late in {mbb_late}; rounds apart (D_rt >= 0.5 s): {sum(r['apart'] for r in rs)}; "
        f"ready (s) mbb {[round(r['make-before-break']['ready_s'], 3) for r in rs]}")
    rs = [r for r in by_round(lines, "W-early") if all(a in r and ok(r[a]) for a in ARMS)]
    for arm in ("reconnect", "make-before-break"):
        d = [r[arm]["late_s"] - r["move"]["late_s"] for r in rs]
        allow = [LATE_LINE_S + r[arm]["dx_s"] for r in rs]
        say(f"P5 W-early {arm} - move late sum (s): {[round(x, 3) for x in d]}, allowed {[round(x, 3) for x in allow]};"
            f" move better by more: {sum(x > a for x, a in zip(d, allow))} of {len(d)}")
    return out


ARMS = ("reconnect", "make-before-break", "move")


def main():
    out = Path(sys.argv[1])
    lines = load(out)
    fmt = lambda v: f"{v:.4f}" if isinstance(v, float) else str(v)  # noqa: E731
    with open(out / "runs.tsv", "w") as f:
        f.write("\t".join(COLUMNS) + "\n")
        for line in lines:
            f.write("\t".join(fmt(line[c]) for c in COLUMNS) + "\n")
    print("\n".join(summary(lines)))


if __name__ == "__main__":
    main()
