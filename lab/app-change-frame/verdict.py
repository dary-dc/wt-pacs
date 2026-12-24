"""Each change's reading of docs/app/evidence/change-with-frame-on-wire.md §Protocol, one JSON line per visit.
  verdict.py port ROWS.jsonl         the port's rows, as shell_change.sh appends them
  verdict.py compose OUT             Compose's OUT/<visit number>-<visit>/, as compose_change.sh leaves them"""
import json
import re
import sys
from pathlib import Path

ON_WIRE = 65536


def counts(status):
    m = re.search(r"received (\d+), exact (\d+), not exact (\d+)", status or "")
    return dict(zip(("received", "exact", "inexact"), map(int, m.groups()))) if m else None


def ask_reading(ask, before, twin):
    page = ask["result"].get("page", {})
    asked, after = page.get("asked", {}), counts(page.get("status"))
    sent = ask["bytes"]["settled"] - ask["bytes"]["asked"]
    reading = {"slice": ask["slice"], "painted": asked.get("painted"), "ms": asked.get("ms"), "number": asked.get("number"),
               "counts": after, "sent": sent}
    if before and after:
        reading["once"] = after["received"] - before["received"] == 1 and after["inexact"] == before["inexact"]
    if ask["bytes"]["changed"] is not None:
        left = ask["bytes"]["on_wire"] - ask["bytes"]["asked"]
        whole = twin["bytes"]["settled"] - twin["bytes"]["asked"] if twin else None
        reading["on_wire"] = left >= ON_WIRE and not ask["arrived_before_change"] and (whole is None or left < whole)
        reading["network"] = ask["network"]
        reading["sent_per_needed"] = round(sent / whole, 3) if whole else None
    return reading, after


def port(rows):
    rows = [json.loads(l) for l in open(rows) if l.strip()]
    for pair in (rows[i:i + 2] for i in range(0, len(rows), 2)):
        plain = next((r for r in pair if r["visit"] == "plain"), None)
        for r in pair:
            before = counts(r["first"].get("page", {}).get("status"))
            out = {"way": "port", "order": r["order"], "visit": r["visit"]}
            for name in ("lost", "back"):
                out[name], before = ask_reading(r[name], before, plain and r is not plain and plain[name])
            print(json.dumps(out))


def compose(out):
    visits = sorted(Path(out).glob("*-*/"), key=lambda d: int(d.name.split("-")[0]))
    sent = {}
    for d in visits:
        marks = {m["event"]: m for m in map(json.loads, open(d / "changes.jsonl"))}
        v = json.load(open(d / "visit.json")) if (d / "visit.json").exists() else {}
        fill = next((s for s in v.get("steps", []) if s["name"] == "fill"), {})
        sent[d.name] = marks["done"]["bytes"] - marks["go"]["bytes"]
        print(json.dumps({"way": "compose", "visit": d.name, "fill": fill.get("seen"), "fillMs": fill.get("fillMs"),
                          "dials": [n for n in v.get("native", []) if "dial" in n], "errors": v.get("errors"),
                          "sent": sent[d.name], "marks": {k: m["bytes"] for k, m in marks.items()}}))
    for a, b in zip(visits[::2], visits[1::2]):
        change, plain = (a, b) if a.name.endswith("change") else (b, a)
        marks = {m["event"]: m["bytes"] for m in map(json.loads, open(change / "changes.jsonl"))}
        left = {e: marks[e] - marks["go"] for e in ("wifi-disabled", "wifi-enabled") if e in marks}
        print(json.dumps({"pair": [a.name, b.name], "sent_per_needed": round(sent[change.name] / sent[plain.name], 3),
                          "on_wire": {e: ON_WIRE <= n < sent[plain.name] for e, n in left.items()}}))


if __name__ == "__main__":
    {"port": port, "compose": compose}[sys.argv[1]](sys.argv[2])
