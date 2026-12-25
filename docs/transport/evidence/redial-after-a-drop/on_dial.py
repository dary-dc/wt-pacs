"""Per loss in native_gain.py's tries.jsonl, page tries: the first `change` to a type not `none` after the drop, the
first dial after it, the open session's close; `on the dial` when the dial is at or before that change + 100 ms."""
import json
import sys

LATE_MS = 100


def first(events, kind, at, test=lambda e: True):
    return next((e for e in events if e["kind"] == kind and e["at"] >= at and test(e)), None)


def loss(row):
    res = row.get("result") or {}
    events = sorted(res.get("events") or [], key=lambda e: e["at"])
    drop, back = row["switches"][0]["at"], (row["switches"] + [{"at": float("inf")}] * 2)[1]["at"]
    change = first(events, "change", drop, lambda e: (e.get("link") or {}).get("type") not in (None, "none"))
    dial = first(events, "dial", drop)
    closed = first(events, "closed", drop)
    out = {"round": row["round"], "cycle": row["cycle"],
           "change": change and round(change["at"] - drop), "dial": dial and round(dial["at"] - drop),
           "closed": closed and round(closed["at"] - drop),
           "dials_after_back": sum(e["kind"] == "dial" and e["at"] >= back for e in events)}
    if change is None or dial is None:
        out["verdict"] = "not seen"
    else:
        out["verdict"] = "on the dial" if dial["at"] <= change["at"] + LATE_MS else "kept"
    return out


for line in open(sys.argv[1]):
    row = json.loads(line)
    if row.get("arm") == "page" and row.get("switches"):
        print(json.dumps(loss(row)))
