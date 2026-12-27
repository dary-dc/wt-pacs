"""Each forced death of a gone run, and the frames the relay sent twice within its round.

gone_read.py OUT/gone.jsonl, each row's relay log beside it (OUT/<host>/relay.log): docs/app/evidence/route-a-process-gone.md
§4. A death is proved by a process
id gone after it and by the shell's event (`life` counts the deaths its handler saw); a recovery when the slice asked
back is painted.
"""
import json
import os
import re
import sys
from collections import defaultdict


def relay_sessions(path):
    sessions = defaultdict(lambda: {"opened": None, "to": set(), "ended": ""})
    for line in open(path):
        m = re.match(r"([\d.]+) session (\d+) (.*)", line.rstrip())
        if not m:
            continue
        s = sessions[int(m[2])]
        if m[3].startswith("opened"):
            s["opened"] = float(m[1])
        elif f := re.fullmatch(r"to the page: frame (\d+)", m[3]):
            s["to"].add(int(f[1]))
        elif m[3].startswith("ended"):
            s["ended"] = m[3][7:55]
    return sorted((s for s in sessions.values() if s["opened"]), key=lambda s: s["opened"])


def sends(path):
    return [(float(m[1]), int(m[2])) for line in open(path)
            if (m := re.match(r"([\d.]+) session \d+ to the page: frame (\d+)$", line.rstrip()))]


def around_kill(sent, start_s, r, until_s):
    before = {f for t, f in sent if start_s < t <= r["at"] / 1000}
    after = {f for t, f in sent if r["at"] / 1000 < t <= until_s}
    return f"at the kill {len(before)} frames sent; after it {len(after)}, {len(after & before)} of them again"


def twice(sessions, start_s, end_s):
    seen, again, each = set(), set(), []
    for s in sessions:
        if start_s < s["opened"] <= end_s:
            again |= s["to"] & seen
            seen |= s["to"]
            each.append(f"{len(s['to'])} ({s['ended']})")
    return len(seen), len(again), each


def verdict(r, life_before):
    which = "app" if r["cause"] == "app" else "renderers"
    before, after = r[which]["before"], r[which]["after"]
    life = (r.get("slice") or {}).get("life")
    ended = bool(set(before.split()) - set(after.split())) or (which == "renderers" and (life or 0) > life_before)
    page = r["result"].get("page", {}) if isinstance(r["result"], dict) else {}
    step = page.get("asked", {}) if isinstance(page, dict) else {}
    back = isinstance(step, dict) and step.get("painted") is True and step.get("frame") == r["result"].get("asked")
    if r["cause"] == "memory":
        ended = False
        back = (r.get("slice") or {}).get("shown") is not None
    return ended, back, step


def main():
    rows = [json.loads(line) for line in open(sys.argv[1])]
    rounds = defaultdict(list)
    for r in rows:
        rounds[(r["host"], r["round"])].append(r)
    last_end = defaultdict(float)
    for key, rs in rounds.items():
        log = os.path.join(os.path.dirname(sys.argv[1]), key[0], "relay.log")
        sessions = relay_sessions(log) if os.path.exists(log) else []
        sent = sends(log) if os.path.exists(log) else []
        print(" ".join(map(str, key)))
        life = 0
        for i, r in enumerate(rs):
            ended, back, step = verdict(r, life)
            life = (r.get("slice") or {}).get("life") or 0
            events = [e.split(" ", 1)[1] for e in ((r.get("result") or {}).get("native") or (r.get("slice") or {})).get("events", [])][-4:] \
                if isinstance(r.get("result"), dict) else []
            print(f"  {r['cause']:6} ended {ended!s:5} back {back!s:5} kept {(r.get('slice') or {}).get('kept')} "
                  f"shown {(r.get('slice') or {}).get('shown')!r} life {(r.get('slice') or {}).get('life')} "
                  f"step {step.get('ms') if isinstance(step, dict) else None} ms; {'; '.join(events)}")
            if r["cause"] == "fill" and sent:
                until = rs[i + 1]["at"] / 1000 if i + 1 < len(rs) else max(x["end"] for x in rs) / 1000
                print(f"    {around_kill(sent, last_end[key[0]], r, until)} (until the next cause)")
            if r["recover"] == "none" and r["system"] == "android":
                print("    the app's id is read before the shell starts it, so `ended` cannot show its end: the crash log does")
        if sessions:
            end = max(r["end"] for r in rs) / 1000
            total, again, each = twice(sessions, last_end[key[0]], end)
            print(f"  relay: {total} frames to the page this round, {again} of them sent again; by session: {', '.join(each)}")
            last_end[key[0]] = end


main()
