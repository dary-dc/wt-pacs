"""One idle visit's row from its idle.json: the next ask's wait in ms, the sessions dialled, why each ended.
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
    print(json.dumps({
        "visit": Path(dir).name, "arm": arm, "waitMs": nxt.get("waitMs"),
        "dials": sum(1 for e in native if e.get("ok")),
        "ended": [round(e["at"] / 1e3, 1) for e in native if "ended" in e],
        "errors": rows["errors"],
    }))


if __name__ == "__main__":
    main(*sys.argv[1:])
