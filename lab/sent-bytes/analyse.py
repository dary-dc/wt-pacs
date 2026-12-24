#!/usr/bin/env python3
"""The per-arm medians sent-bytes.md §6 predicts on, from the rows: the ratio and its split, offered ÷ crossed at the
link, the controller's late window ÷ P, the share of lost bytes sent in Startup, the server's CPU, the count check.

    python3 lab/sent-bytes/analyse.py ROWS.jsonl [ROWS.jsonl ...]
"""
import json
import statistics
import sys
from pathlib import Path

PATH_HOLDS = {"c150": 625_000, "c150-q400": 1_375_000, "c150-kernel": 625_000}


def med(values):
    v = [x for x in values if x is not None]
    return statistics.median(v) if v else None


def fmt(x, spec=".2f"):
    return "—" if x is None else format(x, spec)


def per_visit(r):
    s, link = r.get("sent") or {}, (r.get("relay") or {}).get("bytes", {}).get("server->client")
    cc = (r.get("server") or {}).get("cc") or {}
    lost = sum(m["lost"] for m in cc.get("byMode", {}).values())
    need = s.get("needed")
    return {
        "ratio": s.get("ratio"),
        "offered/crossed": link and (link["sent"] + link["lost"] + link["overflowed"] + link["codel"]) / link["sent"],
        "resent": s.get("resent") is not None and s["resent"] / need,
        "unshown": s.get("unshown") is not None and s["unshown"] / need,
        "headers": s.get("headers") is not None and s["headers"] / need,
        "window/P": cc.get("late", {}).get("window") and cc["late"]["window"] / PATH_HOLDS.get(r["form"], 625_000),
        "Startup lost": lost and cc["byMode"].get("Startup", {}).get("lost", 0) / lost,
        "cpu ms": (r.get("server") or {}).get("cpuMs"),
        "count Δ": s.get("relayOffered") and s.get("server") and s["server"] / s["relayOffered"] - 1,
    }


def main(files):
    rows = [json.loads(line) for f in files for line in Path(f).read_text().splitlines() if line.strip()]
    keys = list(per_visit(rows[0]))
    for form in dict.fromkeys(r["form"] for r in rows):
        for kind in ("plain", "jump"):
            mine = [r for r in rows if r["form"] == form and r["kind"] == kind and not r.get("crash") and not r.get("void")]
            if not mine:
                continue
            print(f"### {form} · {kind} · {len(mine)} visits not VOID\n\n| arm | n | " + " | ".join(keys) + " |\n|" + " --- |" * (len(keys) + 2))
            for arm in dict.fromkeys(r["arm"] for r in mine):
                v = [per_visit(r) for r in mine if r["arm"] == arm]
                cells = [fmt(med([x[k] if x[k] is not False else None for x in v]), ".0f" if k == "cpu ms" else ".3f") for k in keys]
                print(f"| {arm} | {len(v)} | " + " | ".join(cells) + " |")
            print()


if __name__ == "__main__":
    main(sys.argv[1:])
