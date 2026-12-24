"""E's LOSS J1 tail, visit by visit, from a run with tail-trace.patch: docs/client/evidence/exact-frames-as-further-indexes.md §E's LOSS J1 tail traced.

    python3 lab/one-bundle/tail.py rows.jsonl
"""
import json
import statistics
import sys

TAIL_MS = 1200
JUMP = (48, 49)


def frames(row):
    """Each frame's client stamps (ms from the jump): head and last byte."""
    out = {}
    for e in row["trace"]:
        if e["type"] == "arrived" and e.get("stamps"):
            s = e["stamps"]
            out[e["i"]] = {k: s[k] - row["jumpAt"] for k in ("head", "lastByte") if s.get(k)}
    return out


def visit(row):
    serial, at = row["serial"], row["jumpAt"]
    written = {w["frame"]: w for w in serial.get("written", []) if w["ask"]}
    acked = {a["frame"]: a for a in serial.get("acked", [])}
    start, end = written.get(JUMP[0]), max((acked[f] for f in JUMP if f in acked), key=lambda a: a["t"], default=None)
    f = frames(row)
    view = [i for i in (40, 41, 42, 43) if i in f and "lastByte" in f[i]]
    exact = [w for i, w in written.items() if i >= 50 and w["t"] < at]
    return {
        "arm": row["label"], "round": row["round"], "j1": round(row["jumpMs"]), "tail": row["jumpMs"] > TAIL_MS,
        "cwnd_at_jump": start and start["cwnd"],
        "lost_before": start and start["lost"],
        "lost_over_jump": start and end and end["lost"] - start["lost"],
        "sent_over_jump": start and end and end["sent"] - start["sent"],
        "ce_over_jump": start and end and end["ce"] - start["ce"],
        "head48": round(f.get(48, {}).get("head", float("nan"))),
        "last48": round(f.get(48, {}).get("lastByte", float("nan"))),
        "last49": round(f.get(49, {}).get("lastByte", float("nan"))),
        "exact_acked_or_stopped": [round(acked[w["frame"]]["t"] - at) if w["frame"] in acked else None for w in exact],
        "view_before_49": [i for i in view if f[i]["lastByte"] < f.get(49, {}).get("lastByte", 0)],
        "ranks": {i: serial["asks"][str(i)].get("priority") for i in (48, 49, 40, 41) if str(i) in serial["asks"]},
    }


def main(path):
    rows = [json.loads(line) for line in open(path)]
    visits = [visit(r) for r in rows if "jumpMs" in r and not r.get("void")]
    for v in visits:
        print(json.dumps(v))
    for arm in sorted({v["arm"] for v in visits}):
        for tail in (True, False):
            g = [v for v in visits if v["arm"] == arm and v["tail"] == tail]
            if not g:
                continue
            med = lambda k: statistics.median(v[k] for v in g if v[k] is not None)
            print(f"{arm} {'tail' if tail else 'rest'} n={len(g)} J1 {med('j1')} lost over jump {med('lost_over_jump')}"
                  f" of {med('sent_over_jump')} sent, ce {med('ce_over_jump')}, cwnd {med('cwnd_at_jump')}, lost before {med('lost_before')},"
                  f" head48 {med('head48')} last48 {med('last48')} last49 {med('last49')}")


if __name__ == "__main__":
    main(sys.argv[1])
