"""The checks of docs/native/evidence/under-page-whole.md §Protocol over android/whole.sh's or ios/whole.sh's OUT: each
visit's, and whether each mutant was caught. Prints one line a visit and writes OUT/verdict.json.
  python3 -I lab/viewer-shell/whole/verdict.py OUT"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "ios"))
from under_verdict import keep_as_png, read_png, write_png  # noqa: E402

# iOS's status bar and home indicator, points; Android hides its bars.
TOP_PT, BOTTOM_PT = 62, 40
MARGIN = 6
SAME, DRAWN = 2, 16
# What a gesture sends, by drive.js and touch.js (theory): a slice each 8 px, a display a finger a move.
SENT = {"step": ("show", 1), "scroll": ("show", 24), "jump": ("show", 1), "contrast": ("display", 10), "zoom": ("display", 20),
        "pan": ("display", 20), "reset": ("display", 1), "lossless": ("exact", 1)}
KEPT = re.compile(r"^/client/(transport/|paint/(?!voi\.js|reference\.js)|decode/(?!depth-cut\.js|wasm-glue\.js))")


def compare(stem, mark, page, native, ios):
    """Inside the app's view, outside the controls the picture shows through; inside them it does not."""
    shot, painted, raw = Path(f"{stem}-{mark}.png"), Path(f"{stem}-{mark}-readback.png"), Path(f"{stem}-{mark}.rgba")
    s = native["surface"]
    if raw.exists() and raw.stat().st_size == round(s["width"]) * round(s["height"]) * 4:
        write_png(painted, round(s["width"]), round(s["height"]), 4, raw.read_bytes())
        raw.unlink()
    if not shot.exists() or not painted.exists():
        return {"error": "no shot" if not shot.exists() else "no read-back"}
    w, h, _, rgb = read_png(shot)
    pw, ph, _, rgba = read_png(painted)
    scale = w / page["innerWidth"]
    left, top = (round(page["picture"]["left"] * scale), round(page["picture"]["top"] * scale)) if ios else (s["left"], s["top"])
    if (pw, ph) != (round(page["picture"]["width"] * scale), round(page["picture"]["height"] * scale)) and (pw, ph) != (s["width"], s["height"]):
        return {"error": f"read-back {pw}x{ph}, the view {s['width']}x{s['height']}"}
    boxes = {k: [round((c["left"] - MARGIN) * scale), round((c["top"] - MARGIN) * scale), round((c["left"] + c["width"] + MARGIN) * scale),
                 round((c["top"] + c["height"] + MARGIN) * scale)] for k, c in page["controls"].items()}
    lo, hi = (round(TOP_PT * scale), h - round(BOTTOM_PT * scale)) if ios else (0, h)
    out_n = out_same = largest = 0
    drawn = {k: [0, 0] for k in boxes}
    for y in range(0, ph, 2):
        sy = top + y
        if not lo <= sy < hi:
            continue
        for x in range(0, pw, 2):
            sx = left + x
            if not 0 <= sx < w:
                continue
            diff = max(abs(rgb[3 * (sy * w + sx) + i] - rgba[4 * (y * pw + x) + i]) for i in range(3))
            hit = [k for k, b in boxes.items() if b[0] <= sx < b[2] and b[1] <= sy < b[3]]
            for k in hit:
                drawn[k][0] += 1
                drawn[k][1] += diff > DRAWN
            if not hit:
                out_n += 1
                out_same += diff <= SAME
                largest = max(largest, diff)
    return {"screen": [w, h], "view": [left, top, pw, ph], "pictureThrough": round(out_same / max(out_n, 1), 5), "largestDiff": largest,
            "controlsDrawn": {k: round(v[1] / v[0], 4) for k, v in drawn.items() if v[0]}}


def mark_checks(row, mark, stem):
    rec = row.get(mark)
    if not isinstance(rec, dict):
        return {"error": rec}
    page, native = rec["page"], rec["native"]
    state, ios = native["state"] or {}, row["system"] == "ios"
    log = page["log"]
    c = {"screen": compare(stem, mark, page, native, ios)}
    scr = c["screen"]
    c["pictureThrough"] = scr.get("pictureThrough", 0) >= 0.99
    c["controlsOver"] = bool(scr.get("controlsDrawn")) and all(v >= 0.05 for v in scr["controlsDrawn"].values())
    painted_events = sum(1 for m in log if m[1] == "received" and m[2] == "shown" and m[7])
    c["everyShowPainted"] = {"painter": state.get("painted"), "shownPainted": painted_events, "ok": state.get("painted") == painted_events}
    c["neverAway"] = not any(m[2] == "away" for m in log)
    steps = {s["name"]: s for s in page["steps"]}
    on_demand = row["visit"] in ("on-demand", *EXACT_DOWN)
    server_down = row["visit"] in EXACT_DOWN
    for name, s in steps.items():
        kind, n = SENT.get(name, (None, None))
        sent = s["messages"].get(f"sent {kind}", {}).get("n", 0) if kind else None
        settled = not s["seen"]["number"].endswith("…")
        r = {"sent": s["messages"], "shown": s["shown"], "differing": s["differing"], "qualities": s["qualities"], "seen": s["seen"]}
        if name == "lossless" and server_down:
            r["ok"] = sent == n and s["differing"] == 0
        elif name == "lossless":
            r["ok"] = sent == n and "lossless" in s["qualities"] and s["seen"]["quality"] == "✓ Lossless" and s["differing"] == 0
        elif name == "cine":
            shows = s["messages"].get("sent show", {}).get("n", 0)
            r["ok"] = shows >= 10 and (on_demand or s["shown"] >= shows - 1) and s["differing"] == 0
        elif on_demand:
            r["ok"] = sent == n and settled and s["differing"] == 0
        else:
            r["ok"] = sent == n and s["shown"] == n and s["painted"] == n and settled and s["differing"] == 0
        c[name] = r
    if mark == "before":
        asked = native.get("asked", [])
        c["modules"] = {"kept": [a for a in asked if a.startswith("200 ") and KEPT.match(a[4:])], "refused": [a for a in asked if a.startswith("404 ")],
                        "ok": not any(a.startswith("200 ") and KEPT.match(a[4:]) for a in asked)}
        held, count = state.get("held"), state.get("count")
        c["loaded"] = (held < count if on_demand else held == count) and (server_down or not state.get("failed"))
        c["jumpTo"] = steps["jump"]["lastShown"] == page["n"] * 2 // 3
    else:
        rep = native.get("repainted") or []
        c["repainted"] = native["counts"]["repaints"] == 1 and any(m.get("event") == "shown" and m.get("painted") and m.get("differing") == 0 for m in rep)
    return c


# The longest wait between frames a network change may cost on the emulator: behaviour, not a phone's time.
CHANGE_GAP_MS = 5000


def change(row):
    """Whether Wi-Fi went off inside the fill, and whether the fill ended whole after it without waiting on the idle timeout."""
    ch, rec = row.get("change"), row.get("before")
    if not isinstance(ch, dict) or not isinstance(rec, dict):
        return {"error": "no change or no before"}
    state = rec["native"]["state"]
    t0, off = state["connectedEpochMs"], ch["wifiOffMs"]
    after = [t for t, _ in state["landed"] if t0 + t > off]
    landed = [t for t, _ in state["landed"]]
    first_after = min(after, default=None)
    times = sorted(t for t in landed if t0 + t > off - 2000)
    gap = max((b - a for a, b in zip(times, times[1:])), default=None)
    return {"framesAfterOff": len(after), "fillMs": state["fillMs"], "offAtMs": off - t0, "firstAfterOffMs": first_after,
            "longestGapMs": None if gap is None else round(gap), "sessions": state.get("sessions"),
            "failed": state["failed"], "ended": state["ended"], "network": [ch.get("before"), ch.get("after")], "inFill": bool(after),
            "ok": bool(after) and state["fillMs"] is not None and not state["failed"] and gap is not None and gap < CHANGE_GAP_MS}


def server_end(row):
    """Whether an ask met the view's ended session, and whether the fill ended whole after it with nothing failed and the view kept."""
    ch, rec = row.get("change"), row.get("before")
    if not isinstance(ch, dict) or not isinstance(rec, dict):
        return {"error": "no server end or no before"}
    state = rec["native"]["state"]
    end = ch["serverEndMs"] - state["connectedEpochMs"]
    sessions = state.get("sessions") or []
    met = [what for _, what in sessions if what.startswith("view ended: write FoD")]
    after = [t for t, _ in state["landed"] if t > end]
    return {"endAtMs": end, "askMetEnded": met, "framesAfterEnd": len(after), "fillMs": state["fillMs"], "sessions": sessions,
            "failed": state["failed"], "ended": state["ended"],
            "ok": bool(met) and bool(after) and state["fillMs"] is not None and not state["failed"] and state["ended"] is None}


# The visits whose exact series' server is ended before the lossless press: the trial, then its mutant.
EXACT_DOWN = ("exact-down", "dial-awaited")
# The step a dial to a server that does not answer may hold on the emulator before it is caught: behaviour, not a phone's time.
STEP_HELD_MS = 5000


def exact_down(row):
    """Whether each step after the lossless press was shown, and a view frame landed, while the exact series' dial could not
    end, and that frame alone failed."""
    rec = row.get("before")
    if not isinstance(row.get("change"), dict) or not isinstance(rec, dict):
        return {"error": "no exact server end or no before"}
    state = rec["native"]["state"]
    after = [s for s in rec["page"]["steps"] if s["name"].startswith("after-")]
    shown = [{"ms": s["ms"], "shown": s["shown"], "seen": s["seen"]["number"]} for s in after]
    held = max((s["ms"] for s in after), default=None)
    failed = state["failed"]
    end = row["change"]["serverEndMs"] - state["connectedEpochMs"]
    dial_failed = min((t for t, what in state.get("sessions") or [] if what.startswith("exact dial failed")), default=None)
    if dial_failed is None:
        return {"error": "no exact dial failed", "sessions": state.get("sessions")}
    during = [i for t, i in state["landed"] if end < t < dial_failed]
    return {"steps": shown, "longestStepMs": held, "failed": failed, "sessions": state.get("sessions"),
            "dialFailedAfterEndMs": round(dial_failed - end), "landedDuringDial": during,
            "ok": len(after) == 5 and all(s["shown"] >= 1 and not s["seen"]["number"].endswith("…") for s in after) and held < STEP_HELD_MS
            and len(failed) == 1 and ": lossless: " in failed[0] and bool(during)}


# The idle timeout a session with nothing heard waits out, less its margin: a restart arm holding this long was not reset.
HELD_MS = 25000
RESTARTS = ("restarted", "restarted-gap", "killed", "killed-gap", "unkeyed-restarted", "unkeyed-killed")


def restart(row):
    """How long the view's session outlived its server's end; ok when it ended within 1 s and the fill whole within 5 s of the new server's start."""
    ch, rec = row.get("change"), row.get("before")
    if not isinstance(ch, dict) or not isinstance(rec, dict):
        return {"error": "no server end or no before"}
    state = rec["native"]["state"]
    end = ch["serverEndMs"] - state["connectedEpochMs"]
    up = ch.get("serverUpMs", ch["serverEndMs"]) - state["connectedEpochMs"]
    sessions = state.get("sessions") or []
    heard, why = min(((t, what) for t, what in sessions if t > end and what.startswith("view ended")), default=(None, None))
    heard_ms = None if heard is None else round(heard - end)
    return {"endAtMs": round(end), "upAtMs": round(up), "heardMs": heard_ms, "fillMs": state["fillMs"], "sessions": sessions,
            "endedBy": why and why.removeprefix("view ended: ").removeprefix("connection lost: "),
            "failed": state["failed"], "ended": state["ended"],
            "ok": heard is not None and heard - up <= 1000 and state["fillMs"] is not None and state["fillMs"] - up <= 5000
                  and not state["failed"] and state["ended"] is None}


# The visits whose view server accepts each session and closes it: the trial, then its mutant.
REFUSED = ("refused", "wait-on-writes")
# Each dial after one that landed no frame waits 1 s: at most one dial a second, the first at 0 (theory).
REFUSED_WINDOW_MS, REFUSED_DIALS = 10_000, 11


def refused(row):
    """Whether the app dialled a server that accepts and closes at most once a second over the window, and landed nothing."""
    rec = row.get("refused")
    if not isinstance(rec, dict):
        return {"error": rec}
    native = rec["native"]
    state = native["state"] or {}
    sessions = state.get("sessions") or []
    dials = [round(t) for t, what in sessions if what == "view dialled" and t <= REFUSED_WINDOW_MS]
    covered = native["at"] - state.get("connectedEpochMs", native["at"]) >= REFUSED_WINDOW_MS
    return {"dials": len(dials), "dialMs": dials[:20], "ends": sum(what.startswith("view ended") for _, what in sessions),
            "failedDials": sum(what.startswith("view dial failed") for _, what in sessions),
            "landed": len(state.get("landed") or []), "covered": covered,
            "ok": covered and 1 <= len(dials) <= REFUSED_DIALS and not state.get("landed")}


def passed(c):
    flat = [v for k, v in c.items() if isinstance(v, bool)] + [v["ok"] for v in c.values() if isinstance(v, dict) and "ok" in v]
    return "error" not in c and all(flat)


def main():
    out = Path(sys.argv[1])
    keep_as_png(out / "shots")
    rows = [json.loads(l) for l in (out / "rows.jsonl").read_text().splitlines() if l.strip()]
    verdict, failures, held = [], 0, {}
    for row in rows:
        stem = str(out / "shots" / f"{row['runtime']}-{row['round']}-{row['visit']}")
        c = {"refused": refused(row)} if row["visit"] in REFUSED else {m: mark_checks(row, m, stem) for m in ("before", "return")}
        if row["visit"] in ("change", "unwired"):
            c["change"] = change(row)
        if row["visit"] in ("ended", "dead-ask"):
            c["serverEnd"] = server_end(row)
        if row["visit"] in EXACT_DOWN:
            c["exactDown"] = exact_down(row)
        if row["visit"] in RESTARTS:
            c["restart"] = restart(row)
        ok = {m: passed(v) for m, v in c.items()}
        role = "mutant" if row["visit"] in ("opaque", "drop", "unwired", "dead-ask", "dial-awaited", "wait-on-writes") or row["visit"].startswith("unkeyed-") else "trial"
        if row["visit"].startswith("unkeyed-"):
            heard = c["restart"].get("heardMs")
            state = "NOT RUN" if "error" in c["restart"] else "held" if heard is None or heard >= HELD_MS else "not held"
        elif role == "trial":
            state = "passed" if all(ok.values()) else "FAILED"
        elif any("error" in x for x in ({"dead-ask": [c.get("serverEnd")], "dial-awaited": [c.get("exactDown")],
                                                       "wait-on-writes": [c.get("refused")]}.get(row["visit"]) or c.values())):
            state = "NOT RUN"
        else:
            caught = {"opaque": lambda x: not x["pictureThrough"], "drop": lambda x: not x["everyShowPainted"]["ok"],
                      "unwired": lambda x: (x.get("longestGapMs") or 0) >= CHANGE_GAP_MS, "dead-ask": lambda x: x.get("ended") is not None,
                      "dial-awaited": lambda x: (x.get("longestStepMs") or 0) >= STEP_HELD_MS or not x.get("landedDuringDial", True),
                      "wait-on-writes": lambda x: x.get("covered") and x.get("dials", 0) > REFUSED_DIALS}[row["visit"]]
            state = "killed" if any(caught(x) for x in c.values()) else "SURVIVED"
        failures += state in ("FAILED", "NOT RUN", "SURVIVED")
        held.setdefault(row["visit"], []).append(state == "held")
        verdict.append({"runtime": row["runtime"], "round": row["round"], "visit": row["visit"], "role": role, "state": state, "checks": c})
        failed = [f"{m}.{k}" for m, x in c.items() for k, v in x.items() if v is False or (isinstance(v, dict) and v.get("ok") is False)]
        print(f"{row['runtime']} {row['round']} {row['visit']}: {state}{' ' + ' '.join(failed) if failed else ''}")
    for visit, rounds in held.items():
        if visit.startswith("unkeyed-"):
            print(f"{visit}: held {sum(rounds)} of {len(rounds)}: {'killed' if any(rounds) else 'SURVIVED'}")
            failures += visit == "unkeyed-killed" and not any(rounds)
    (out / "verdict.json").write_text(json.dumps(verdict, indent=1, ensure_ascii=False))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
