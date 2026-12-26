"""One idle visit's row from its idle.json: the next ask's wait in ms, the sessions dialled, why each ended, and the
radio lines of its radio.json.
  idle_rows.py DIR ARM"""
import json
import sys
from pathlib import Path


def main(dir, arm):
    path = Path(dir) / "idle.json"
    if not path.exists():
        print(json.dumps({"visit": Path(dir).name, "arm": arm, "missing": "idle.json"}))
        return
    rows = json.load(open(path))
    native = rows["native"]
    nxt = next((s for s in rows["steps"] if s["name"] == "next"), {})
    radio = Path(dir) / "radio.json"
    print(json.dumps({
        "visit": Path(dir).name, "arm": arm, "waitMs": nxt.get("waitMs"),
        "dials": sum(1 for e in native if e.get("ok")),
        "ended": [round(e["at"] / 1e3, 1) for e in native if "ended" in e],
        "polledMs": nxt.get("polledMs"), "errors": rows["errors"],
        "radio": json.load(open(radio)) if radio.exists() else None,
    }))


if __name__ == "__main__":
    main(*sys.argv[1:])
