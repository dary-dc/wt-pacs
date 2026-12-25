#!/usr/bin/env python3
"""One line per route and cell: each round's answer, and whether the rounds agree. verdict.py ROWS.jsonl..."""
import json
import sys
from collections import defaultdict


def short(v):
    if isinstance(v, dict) and "error" in v:
        return "error: " + v["error"][:60]
    return json.dumps(v, separators=(",", ":"))[:90]


def wt(attempt):
    if not attempt:
        return None
    if "error" in attempt:
        return short(attempt)
    return f"exact {attempt['bytes']} B" if attempt.get("exact") else f"inexact {attempt.get('bytes')} B"


def frames(attempt):
    if not attempt:
        return None
    if not attempt.get("ready"):
        return short(attempt)
    if attempt.get("exact"):
        return f"exact {attempt['exactFrames']} frames, {attempt['bytes']} B"
    return f"{attempt['exactFrames']} exact frames, then " + short({k: v for k, v in attempt.items() if k in ("error", "inexactFrame")})


def cells(row):
    if row.get("phase") == "read":
        k = row.get("kept") or {}
        return {"kept after relaunch": {s: k.get(s) == row["token"] for s in ("localStorage", "indexedDB", "cookie", "opfs")}
                if "error" not in k else short(k)}
    out = {"secure": row.get("isSecureContext"), "isolated": row.get("crossOriginIsolated")}
    if "av1" in row:
        a = row["av1"]
        out["n6 AV1"] = {n: short(v) if "error" in v else f"{v['preferSoftware']}/{v['noPreference']}/exact {v['exact']}"
                         for n, v in a.items()} if "error" not in a and "videoDecoder" not in a else short(a)
    if "webTransport" in row:
        w = row["webTransport"]
        out["n12 hashes"] = wt(w.get("withHashes")) or short(w)
        out["n12 trust"] = wt(w.get("byTrust"))
        out["n14 getStats"] = next((a.get("getStatsKeys") for a in w.values() if isinstance(a, dict) and "getStatsKeys" in a), None)
    if "series" in row:
        s = row["series"]
        out["n12 series hashes"] = frames(s.get("withHashes")) or short(s)
        out["n12 series trust"] = frames(s.get("byTrust"))
    if "engine" in row:
        out["Lockdown engine"] = row["engine"]
    if "storage" in row:
        s = row["storage"]
        e = s.get("estimate", s)
        out["n9 estimate"] = f"quota {'> 0' if (e.get('quota') or 0) > 0 else e.get('quota')}" if "error" not in e else short(e)
        out["n9 persist"] = short(s.get("persist"))
    if "fullscreen" in row:
        f = row["fullscreen"]
        out["n25 fullscreen"] = f"{f.get('fullscreenEnabled')}/{f.get('requestFullscreen')}/{f.get('webkitRequestFullscreen')}; {short(f.get('request'))}"
    if "beacon" in row:
        b = row["beacon"]
        out["n27 beacon"] = f"{short(b.get('sendBeacon'))} {short(b.get('sendBeaconArrived'))} B" if "error" not in b else short(b)
        out["n27 keepalive"] = f"{short(b.get('keepalive'))} {short(b.get('keepaliveArrived'))} B" if "error" not in b else None
    if "kept" in row:
        k = row["kept"]
        out["kept written"] = {s: v in (True, row["token"]) for s, v in k.items()} if "error" not in k else short(k)
    return out


table = defaultdict(dict)
for path in sys.argv[1:]:
    for line in open(path):
        if line.strip():
            row = json.loads(line)
            for cell, value in cells(row).items():
                table[(row.get("route"), cell)][row.get("round")] = json.dumps(value) if not isinstance(value, str) else value
for (route, cell), rounds in sorted(table.items(), key=lambda kv: (str(kv[0][0]), kv[0][1])):
    agree = "agree" if len(set(rounds.values())) == 1 and len(rounds) >= 3 else f"{len(rounds)} rounds, {len(set(rounds.values()))} answers"
    print(f"| {route} | {cell} | {rounds[min(rounds)]} | {agree} |")
