"""The checks of docs/native/evidence/view-while-hidden.md §Prediction and §The fix's prediction over android/whole.sh's OUT
run with HIDDEN: what the view sent and tried while the app was away, by the app's notes, the host's capture at the view
server's port and the process's state. Prints one line a visit and writes OUT/hidden.json; exits 1 when a visit has no record.
  python3 -I lab/viewer-shell/whole/hidden.py OUT"""
import json
import re
import sys
from pathlib import Path

# Android cuts a backgrounded uid's network 5 s after it leaves (AOSP, quoted in the page); the slack a poll and the clocks take.
CUT_MS = 5_000
SLACK_MS = 3_000
# quinn's default idle timeout, ms.
IDLE_MS = 30_000
# AOSP's freezer debounce, 10 s, and a poll each 5 s.
FROZEN_BY_MS = 25_000
# The measured freeze at home, 71-76 s: the previous app's 60 s, the debounce's 10 s, a poll and slack.
FROZEN_HOME_BY_MS = 90_000
DIAL_AFTER = re.compile(r"^view dial after (\d+) ms$")
CAPTURED = re.compile(r"^(\d+\.\d+) IP6? \S+?\.(\d+) > \S+?\.(\d+):")


def captured(out, port):
    """Each datagram at the view server's port, host ms and whether it went to the server."""
    path = out / "host" / "udp.txt"
    lines = path.read_text().splitlines() if path.exists() else []
    return [(float(m[1]) * 1000, int(m[3]) == port) for m in map(CAPTURED.match, lines) if m]


def polls(out, stem):
    """Each poll of the process: host ms, frozen, adj."""
    path = out / "logs" / f"{stem}.proc"
    rows = []
    for line in path.read_text().splitlines() if path.exists() else []:
        at, _, rest = line.partition(" ")
        frozen = re.search(r"isFrozen=(\w+)", rest)
        adj = re.search(r"(?:^| )cur=(-?\d+)", rest)
        rows.append((int(at), bool(frozen and frozen[1] == "true" or "cgroupFreeze=1" in rest), adj and int(adj[1])))
    return rows


def event_ms(native, what, after=0):
    """The app's first event `what` after `after`, epoch ms by the emulator's clock."""
    return next((int(at) for at, e in (x.split(" ", 1) for x in native.get("events", [])) if e == what and int(at) > after), None)


def dial_starts(notes):
    """Each view dial's start, epoch ms: its note's time plus its wait, but a dial aborted in its wait; None for a build
    that does not note its dials."""
    aborted = [t for t, what in notes if what.startswith("view dial aborted")]
    waits = [(t, int(m[1])) for t, m in ((t, DIAL_AFTER.match(what)) for t, what in notes) if m]
    return [t + w for t, w in waits if not any(t <= a < t + w for a in aborted)] if waits else None


def visit(out, row, capture):
    away, back = row["change"], row["return"]
    if not isinstance(back, dict) or not isinstance(away, dict):
        return {"error": "no return record"}
    native = back["native"]
    state = native["state"]
    epoch = state["connectedEpochMs"]
    paused = event_ms(native, "pause")
    resumed = paused and event_ms(native, "resume", paused)
    if not resumed:
        return {"error": "no pause or resume"}
    notes = [(epoch + t, what) for t, what in state.get("sessions") or []]
    hidden = [(round(t - paused), what) for t, what in notes if paused <= t < resumed]
    after = [(round(t - resumed), what) for t, what in notes if resumed <= t < resumed + 30_000]
    left, came = away["leftMs"], away["backMs"]
    sent = [t for t, to in capture if to]
    read = [t for t, to in capture if not to]
    p = polls(out, f"{row['runtime']}-{row['round']}-{row['visit']}")
    frozen_at = next((round(t - left) for t, f, _ in p if f), None)
    owed = row["visit"].endswith("-owed")
    held_before = row["before"]["native"]["state"]["held"]
    dials_hidden = [t for t, what in hidden if what in ("view dialled",) or what.startswith("view dial failed")]
    ended_hidden = [t for t, what in hidden if what.startswith("view ended")]
    c = {
        "awayMs": came - left, "heldAtLeaving": held_before, "count": state["count"], "heldAtReturn": state["held"],
        "frozenAtMs": frozen_at, "frozenPolls": sum(f for _, f, _ in p), "polls": len(p), "adj": sorted({a for *_, a in p if a is not None}),
        "toServer": {"first5s": sum(left <= t < left + CUT_MS for t in sent), "afterCut": sum(left + CUT_MS + SLACK_MS <= t < came for t in sent),
                     "afterCutMs": [round(t - left) for t in sent if left + CUT_MS + SLACK_MS <= t < came][:20],
                     "return30s": sum(came <= t < came + 30_000 for t in sent)},
        "fromServer": {"first5s": sum(left <= t < left + CUT_MS for t in read), "afterCut": sum(left + CUT_MS + SLACK_MS <= t < came for t in read)},
        "hiddenNotes": hidden, "returnNotes": after, "dialsHidden": len(dials_hidden), "endsHidden": ended_hidden,
        "fillMs": state["fillMs"], "returnFill": back["page"].get("fill"),
    }
    home = row["visit"].startswith("home")
    checks = {"networkCut": c["toServer"]["afterCut"] == 0 and c["fromServer"]["afterCut"] == 0,
              "frozen": (frozen_at is not None and frozen_at <= FROZEN_BY_MS and p[-1][1]) if home else c["frozenPolls"] == 0}
    if owed:
        checks["owedAtLeaving"] = held_before < state["count"]
        checks["dials"] = c["dialsHidden"] == 0 if home else c["dialsHidden"] >= 3
        checks["dialAtReturn"] = any(what == "view dialled" for _, what in after)
    else:
        checks["noDial"] = c["dialsHidden"] == 0 and not any(what == "view dialled" for _, what in after)
        checks["sessionEnd"] = (not ended_hidden) if home else (len(ended_hidden) == 1 and CUT_MS + IDLE_MS - 10_000 <= ended_hidden[0] <= CUT_MS + IDLE_MS + 10_000)
    c["predicted"] = checks
    starts = dial_starts(notes)
    if starts is not None:
        c["dialStartsHidden"] = [round(t - paused) for t in starts if paused <= t < resumed]
        c["dialStartsReturn"] = [round(t - resumed) for t in starts if resumed <= t < resumed + 30_000]
        c["fix"] = fix_checks(c, row["visit"], home, owed, ended_hidden, frozen_at, p)
    return c


def fix_checks(c, name, home, owed, ended_hidden, frozen_at, p):
    """§The fix's prediction: no dial begun while hidden, one begun within 1 s of the return; the mutant dials hidden."""
    checks = {"noneSent": c["toServer"]["afterCut"] == 0,
              "frozen": (frozen_at is not None and frozen_at <= FROZEN_HOME_BY_MS and p[-1][1]) if home else c["frozenPolls"] == 0}
    if "unchecked" in name:
        checks["owedAtLeaving"] = c["heldAtLeaving"] < c["count"]
        checks["dialsHidden"] = len(c["dialStartsHidden"]) >= (1 if home else 3)
    elif owed:
        checks["owedAtLeaving"] = c["heldAtLeaving"] < c["count"]
        checks["noDialHidden"] = not c["dialStartsHidden"]
        checks["dialAtReturn"] = any(t <= 1_000 for t in c["dialStartsReturn"])
        checks["fillWhole"] = c["heldAtReturn"] == c["count"]
    else:
        checks["noDial"] = not c["dialStartsHidden"] and not c["dialStartsReturn"]
        checks["sessionEnd"] = len(ended_hidden) == 1 and CUT_MS + IDLE_MS - 10_000 <= ended_hidden[0] <= CUT_MS + IDLE_MS + 10_000
    return checks


def main():
    out = Path(sys.argv[1])
    rows = [json.loads(l) for l in (out / "rows.jsonl").read_text().splitlines() if l.strip()]
    capture = captured(out, 4433)
    verdict, missing = [], 0
    for row in rows:
        c = visit(out, row, capture)
        missing += "error" in c
        checks = c.get("fix", c.get("predicted", {}))
        state = "NOT RUN" if "error" in c else "as predicted" if all(checks.values()) else "NOT as predicted"
        off = [k for k, v in checks.items() if not v]
        verdict.append({"round": row["round"], "visit": row["visit"], "state": state, "checks": c})
        print(f"{row['round']} {row['visit']}: {state}{' ' + ' '.join(off) if off else ''}")
    (out / "hidden.json").write_text(json.dumps(verdict, indent=1, ensure_ascii=False))
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
