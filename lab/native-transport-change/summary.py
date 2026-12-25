#!/usr/bin/env python3
"""run.py's visits read as §12.5 of docs/transport/evidence/native-transport-arms.md says: each visit's F, end, A, G
and checks, then the rule per arm. Standard library only.

  summary.py SERIES_DIR VISITS.jsonl [...]   markdown on stdout; --visits FILE writes a JSON line a visit
"""
import argparse
import hashlib
import json
import statistics
from pathlib import Path

import wire

FRAMES = 16
PLATFORM = ("HE3", "HE2", "OK2", "OKWS")
OURS = ("NQR", "NQM")
PROTOCOL = {"HE3": "proto=h3 status=206", "HE3-off": "proto=h3 status=206", "HE2": "proto=h2 status=206",
            "OK2": "proto=h2 status=206", "OKWS": "proto=websocket status=101"}
BAR_S = 0.5


def expected(series):
    index = json.loads((series / "series.index.json").read_text())
    data = (series / "series.bin").read_bytes()
    return [(length, hashlib.sha256(data[off:off + length]).hexdigest()) for off, length in index["ranges"][:FRAMES]]


def frames_whole(rows):
    done = {}
    for t, event, frame, size, note in rows:
        if event == "last_byte" and frame is not None and frame not in done:
            done[frame] = (t, size, note)
    return done


def protocol_ok(v):
    rows = v["rows"]
    if v["arm"] in OURS:
        return any(r[1] == "handshake" for r in rows)
    answers = [r[4] for r in rows if r[1] == "response"]
    return bool(answers) and all(n == PROTOCOL[v["arm"]] for n in answers)


def bytes_ok(v, want):
    for frame, (_, size, note) in frames_whole(v["rows"]).items():
        length, digest = want[frame]
        if size != length or (v["arm"] not in OURS and note != f"sha256={digest}"):
            return False
    return True


def ending(v):
    rows = v["rows"]
    if len(frames_whole(rows)) < FRAMES:
        return "failed"
    if v["arm"] in OURS:
        return "carried" if sum(r[1] == "dial" for r in rows) == 1 else "recovered"
    end = next((r[4] for r in rows if r[1] == "end"), "")
    return "carried" if "asks=1 " in end + " " and "errors=0" in end else "recovered"


def path(v):
    port = "4434" if v["arm"].startswith("HE3") else "4433"
    if v["arm"] in ("HE2", "OK2"):
        return f"tcp:{len(v['wire']['tcp']['8443']['syn_ports'])}"
    if v["arm"] == "OKWS":
        return f"tcp:{len(v['wire']['tcp']['4433']['syn_ports'])}"
    return wire.quic_path(v["wire"]["udp"][port])


def read(series, files):
    want = expected(series)
    visits = [json.loads(line) for f in files for line in open(f)]
    out = []
    for v in visits:
        r = {k: v.get(k) for k in ("label", "round", "slot", "arm", "kind", "mutate", "switch_s")}
        r["void"] = v.get("void")
        if not r["void"] and not protocol_ok(v):
            r["void"] = "protocol"
        if r["void"]:
            out.append(r)
            continue
        done = frames_whole(v["rows"])
        times = sorted(t for t, _, _ in done.values())
        r.update(end=ending(v), bytes_ok=bytes_ok(v, want), path=path(v),
                 F=times[-1] / 1e6 if len(times) == FRAMES else None,
                 G=max(b - a for a, b in zip([0] + times, times)) / 1e6 if times else None,
                 moved="move" in {row[1] for row in v["rows"]} if v["arm"] in OURS else None)
        out.append(r)
    for r in out:
        plain = [p["F"] for p in out if p["arm"] == r["arm"] and p["kind"] == "plain" and p.get("F") and p["label"] == r["label"]]
        if r["kind"] == "switch" and r.get("F") and plain:
            r["A"] = r["F"] - statistics.median(plain)
    return out


def verdicts(visits):
    def switches(arm):
        return [v for v in visits if v["arm"] == arm and v["kind"] == "switch"]

    def median_a(arm):
        a = [v["A"] for v in switches(arm) if v.get("A") is not None]
        return statistics.median(a) if a else None
    ours = [m for m in (median_a(arm) for arm in OURS) if m is not None]
    best = min(ours) if ours else None
    out = {}
    for arm in sorted({v["arm"] for v in visits}):
        s = switches(arm)
        whole = sum(v.get("end") in ("carried", "recovered") for v in s)
        void = sum(bool(v["void"]) for v in s)
        a = median_a(arm)
        carries = len(s) > 0 and whole >= 0.9 * len(s) and void <= 2
        out[arm] = {"switches": len(s), "whole": whole, "void": void, "median_A": a, "carries": carries,
                    "as_well": arm in PLATFORM and carries and a is not None and best is not None and a <= best + BAR_S}
    return out, best


def check_migration(visits, arm, label):
    s = [v for v in visits if v["arm"] == arm and v["kind"] == "switch" and not v["void"] and v["label"] == label]
    return sum(v.get("path") == "moved" for v in s), len(s)


def markdown(visits, label):
    rows = [v for v in visits if v["label"] == label]
    table, best = verdicts(rows)
    print(f"### {label}\n")
    print("| arm | plain F, median s | switch: carried · recovered · failed · void | A, median (range) s | G at switch, median s | wire at switch | bytes | does as well |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for arm, t in table.items():
        plain = [v["F"] for v in rows if v["arm"] == arm and v["kind"] == "plain" and v.get("F")]
        s = [v for v in rows if v["arm"] == arm and v["kind"] == "switch"]
        ends = [sum(v.get("end") == e for v in s) for e in ("carried", "recovered", "failed")] + [t["void"]]
        a = sorted(v["A"] for v in s if v.get("A") is not None)
        g = [v["G"] for v in s if v.get("G") is not None]
        paths = sorted({v.get("path") for v in s if v.get("path")})
        paths = ", ".join(f"{p} {sum(v.get('path') == p for v in s)}" for p in paths)
        ok = all(v.get("bytes_ok", True) for v in rows if v["arm"] == arm)
        fmt = (lambda x: f"{x:.2f}")
        print(f"| {arm} | {fmt(statistics.median(plain)) if plain else '—'} | {' · '.join(map(str, ends))} | "
              f"{fmt(t['median_A']) + f' ({fmt(a[0])}–{fmt(a[-1])})' if a else '—'} | {fmt(statistics.median(g)) if g else '—'} | "
              f"{paths or '—'} | {'exact' if ok else 'WRONG'} | {'yes' if t['as_well'] else ('—' if arm not in PLATFORM else 'no')} |")
    moved, n = check_migration(rows, "HE3", label)
    outcome = [arm for arm, t in table.items() if t["as_well"]]
    print(f"\nOurs, the better median A: {best if best is None else round(best, 3)} s; bar {BAR_S} s. "
          f"Check 3, HE3 moved: {moved} of {n}. Outcome: {'L-' + ', L-'.join(outcome) if outcome else 'O'}.\n")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("series", type=Path)
    p.add_argument("files", nargs="+")
    p.add_argument("--visits", type=Path)
    a = p.parse_args()
    visits = read(a.series, a.files)
    if a.visits:
        a.visits.write_text("".join(json.dumps(v) + "\n" for v in visits))
    for label in sorted({v["label"] for v in visits}):
        markdown(visits, label)


if __name__ == "__main__":
    main()
