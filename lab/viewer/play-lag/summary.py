"""run.mjs's rows, one line a run and one a cell: docs/client/evidence/play-outruns-decode.md §Protocol, *Read*.

    python3 lab/viewer/play-lag/summary.py ROWS.jsonl [--frames]   --frames: also every played frame's split, ms
"""
import json
import statistics
import sys
from collections import defaultdict

LATE_MS = 50  # a step whose paint ends this long after its tick found its frame not ready


def med(xs):
    return round(statistics.median(xs), 1) if xs else None


def run(r):
    n, step = r["n"], r["step_ms"]
    g = int(r["label"].split()[1][1:])
    cine = r["cine"]
    ticks = {c["i"] % n: c["tick"] for c in cine}
    reader = sorted((c["tick"], c["i"] % n) for c in cine)

    def at(t):
        """The frame the reader's clock had reached at t, None before the play."""
        here = None
        for tick, i in reader:
            if tick > t:
                break
            here = i
        return here

    late = [c for c in cine if c["end"] - c["tick"] > LATE_MS]
    clock = [x["t"] - x["due"] for x in r["tap"] if x["k"] == "tick"]
    landed = {}
    for x in r.get("step_tap", []):
        if x["k"] == "in":
            landed.setdefault(x["i"] % n, x["t"])
    owed_at_key = [k["i"] in landed and landed[k["i"]] > k["t"] for k in r.get("keys", [])]
    skipped = cine[-1]["i"] + 1 - len(cine) if cine else 0
    ins = [x for x in r["tap"] if x["k"] == "in" and x["stamps"].get("decodeEnd")]
    acks = {}
    for x in r["tap"]:
        if x["k"] == "ack":
            acks.setdefault(x["i"], x["t"])
    split = []
    for x in ins:
        s, i = x["stamps"], x["i"] % n
        read = s.get("cacheRead")
        split.append({
            "i": i,
            "cache_read": read - s["ask"] if read else None,
            "hand_over": s["dispatched"] - (read or s["lastByte"] or s["ask"]),
            "to_decoder": s["decodeStart"] - s["dispatched"],
            "decode": s["decodeEnd"] - s["decodeStart"],
            "to_view": x["t"] - s["decodeEnd"],
            "ack": acks[x["i"]] - x["t"] if x["i"] in acks else None,
            "ready_vs_tick": x["t"] - ticks[i] if i in ticks else None,
            "behind_at_dispatch": i < (at(s["dispatched"]) if at(s["dispatched"]) is not None else -1),
            # Its whole group passed too: no frame ahead needs it as a reference.
            "group_behind_at_dispatch": i - i % g + g - 1 < (at(s["dispatched"]) if at(s["dispatched"]) is not None else -1),
        })
    played = [x for x in split if x["ready_vs_tick"] is not None]
    return {
        "label": r["label"], "step_ms": step, "cached_all": r["cached_all"], "errors": len(r["errors"]),
        "refill_per_s": [f["per_s"] for f in r["refills"][1:]],
        "refill_decode_ms": med([d for f in r["refills"][1:] for d in f["decode_ms"]]),
        "steps": len(cine), "late": len(late), "skipped": skipped, "worst_ms": round(max((c["end"] - c["tick"] for c in cine), default=0)),
        "decoded_in_play": len(split), "decoded_behind": sum(x["behind_at_dispatch"] for x in split),
        "group_behind": sum(x["group_behind_at_dispatch"] for x in split),
        "landed_after_tick": sum(x["ready_vs_tick"] > 0 for x in played),
        **{f"{k}_ms": med([x[k] for x in split if x[k] is not None]) for k in ["cache_read", "hand_over", "to_decoder", "decode", "to_view", "ack"]},
        "clock_late": sum(d > LATE_MS for d in clock), "clock_worst_ms": round(max(clock, default=0)),
        "steps_late_owed": sum(o and (w is None or w > LATE_MS) for o, w in zip(owed_at_key, r["step_waits"])),
        "steps_late": sum(w is None or w > LATE_MS for w in r["step_waits"]), "step_worst_ms": max((w for w in r["step_waits"] if w is not None), default=None),
        "link_frames": r["link_frames"], "frames": split,
    }


def main():
    raw = [json.loads(line) for line in open(sys.argv[1]) if line.strip()]
    print("void runs:", [r["label"] for r in raw if r.get("void")])
    rows = [run(r) for r in raw if not r.get("void")]
    keys = [k for k in rows[0] if k != "frames"]
    print("\t".join(keys))
    for r in rows:
        print("\t".join(str(r[k]) for k in keys))
        if "--frames" in sys.argv:
            for f in r["frames"]:
                print("  ", {k: (round(v) if isinstance(v, float) else v) for k, v in f.items()})
    cells = defaultdict(list)
    for r in rows:
        cells[r["label"]].append(r)
    print("\ncell\truns\tlate ticks\tskipped\tdecoded behind\tits group behind\tlanded after its tick\trefill /s\tdecode ms\thand-over ms\tcache read ms\tlate key steps\tclock fired late\tlate steps owed")
    for label, rs in sorted(cells.items()):
        print("\t".join(map(str, [label, len(rs), [r["late"] for r in rs], [r["skipped"] for r in rs], [r["decoded_behind"] for r in rs], [r["group_behind"] for r in rs],
                                  [r["landed_after_tick"] for r in rs], med([v for r in rs for v in r["refill_per_s"]]),
                                  med([r["decode_ms"] for r in rs]), med([r["hand_over_ms"] for r in rs]), med([r["cache_read_ms"] for r in rs]), [r["steps_late"] for r in rs],
                                  [r["clock_late"] for r in rs], [r["steps_late_owed"] for r in rs]])))


if __name__ == "__main__":
    main()
