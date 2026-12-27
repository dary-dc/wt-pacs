"""Each forced death of a gone run, and the frames the relay sent twice within its round.

gone_read.py GONE.jsonl [RELAY.log]: docs/app/evidence/route-a-process-gone.md §Reading. A death is proved when the
process it ended has a new id after (or none, the handler removed); a recovery when the slice asked back is painted.
"""
import json
import re
import sys
from collections import defaultdict


def relay_sessions(path):
    sessions = defaultdict(lambda: {"opened": None, "to": set()})
    for line in open(path):
        m = re.match(r"([\d.]+) session (\d+) (.*)", line.rstrip())
        if not m:
            continue
        s = sessions[int(m[2])]
        if m[3].startswith("opened"):
            s["opened"] = float(m[1])
        elif f := re.fullmatch(r"to the page: frame (\d+)", m[3]):
            s["to"].add(int(f[1]))
    return sorted((s for s in sessions.values() if s["opened"]), key=lambda s: s["opened"])


def twice(sessions, start_s, end_s):
    seen, again = set(), set()
    for s in sessions:
        if start_s < s["opened"] <= end_s:
            again |= s["to"] & seen
            seen |= s["to"]
    return len(seen), len(again)


def verdict(r):
    which = "app" if r["cause"] == "app" else "renderers"
    before, after = r[which]["before"], r[which]["after"]
    ended = bool(before) and not set(before.split()) & set(after.split())
    page = r["result"].get("page", {}) if isinstance(r["result"], dict) else {}
    step = page.get("asked", {}) if isinstance(page, dict) else {}
    back = isinstance(step, dict) and step.get("painted") is True and step.get("frame") == r["result"].get("asked")
    if r["cause"] == "memory":
        ended = False
        back = (r.get("slice") or {}).get("shown") is not None
    return ended, back, step


def main():
    rows = [json.loads(line) for line in open(sys.argv[1])]
    sessions = relay_sessions(sys.argv[2]) if len(sys.argv) > 2 else []
    rounds = defaultdict(list)
    for r in rows:
        rounds[(r["system"], r["runtime"], r["link"], r["recover"], r["round"])].append(r)
    last_end = 0
    for key, rs in rounds.items():
        print(" ".join(map(str, key)))
        for r in rs:
            ended, back, step = verdict(r)
            events = [e.split(" ", 1)[1] for e in ((r.get("result") or {}).get("native") or (r.get("slice") or {})).get("events", [])][-4:] \
                if isinstance(r.get("result"), dict) else []
            print(f"  {r['cause']:6} ended {ended!s:5} back {back!s:5} kept {(r.get('slice') or {}).get('kept')} "
                  f"shown {(r.get('slice') or {}).get('shown')!r} life {(r.get('slice') or {}).get('life')} "
                  f"step {step.get('ms') if isinstance(step, dict) else None} ms; {'; '.join(events)}")
        if sessions:
            end = max(r["end"] for r in rs) / 1000
            sent, again = twice(sessions, last_end, end)
            print(f"  relay: {sent} frames to the page this round, {again} of them sent again after a death")
            last_end = end


main()
