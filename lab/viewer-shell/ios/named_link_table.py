"""The tables of docs/app/evidence/iphone-named-buffer-link.md from named-link.sh's rows: named_link_table.py ROWS."""
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from verdict import exact_fill  # noqa: E402

MIB = 1 << 20


def carried(native):
    c = native.get("carried") or {}
    ring = (c.get("buffer") or {}).get("counts") or {}
    return {"ring": ring.get("bytes", 0), "scheme": c.get("schemeBytes", 0), "fullWaits": ring.get("fullWaits", 0),
            "maxOwed": ring.get("maxOwed", 0), "overwrites": ring.get("overwrites", 0), "slotWrites": ring.get("slotWrites", 0)}


def main(path):
    checks, loads = [], defaultdict(list)
    for line in open(path):
        row = json.loads(line)
        r = row["result"] if isinstance(row["result"], dict) else {}
        if row["visit"].startswith("check"):
            page, native = r.get("page") or {}, r.get("native") or {}
            checks.append({"visit": row["visit"], "round": row["round"], "link": native.get("link"), "exact": exact_fill(page, "ios"),
                           "n": page.get("n"), "received": page.get("received"), "exactFrames": page.get("exact"), "error": page.get("error"),
                           **carried(native), "busyMs": (native.get("mainMeter") or {}).get("busyMs"),
                           "spanMs": (native.get("mainMeter") or {}).get("spanMs"), "page": native.get("carried", {}).get("bufferPage")})
        elif row["visit"].startswith("load"):
            for p in (r.get("page") or {}).get("phases") or []:
                gaps = sorted(p.get("frameGaps") or [0])
                loads[(row["visit"], p["name"])].append({"shown": p.get("shown"), "longGapMs": round(sum(p.get("longGaps") or []), 1),
                                                         "frameP50": gaps[len(gaps) // 2], "frameMax": gaps[-1]})
    bytes_ = statistics.median([c["ring"] or c["scheme"] for c in checks if c["exact"] and (c["ring"] or c["scheme"])] or [0])
    for c in checks:
        mib = (c["ring"] or c["scheme"] or bytes_) / MIB
        c["busyMsPerMiB"] = round(c["busyMs"] / mib, 2) if c["busyMs"] and mib else None
        if c["page"] and c["page"].get("bytes"):
            c["passMsPerMiB"] = round((c["page"]["stringMs"] + c["page"]["passMs"]) / (c["page"]["bytes"] / MIB), 3)
        print(json.dumps({k: v for k, v in c.items() if k != "page"}))
    for (visit, phase), rows in sorted(loads.items()):
        print(json.dumps({"visit": visit, "phase": phase, "rounds": rows}))


if __name__ == "__main__":
    main(sys.argv[1])
