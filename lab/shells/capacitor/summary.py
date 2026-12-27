"""One line per visit of lab/shells/capacitor/shell/{android,ios}/run.sh's rows: docs/app/evidence/shell-capacitor.md §Results.

    python3 lab/shells/capacitor/summary.py ROWS.jsonl...
"""
import json
import re
import sys


def page(result):
    return (result or {}).get("page") or {}


def check(result):
    if "timeout" in result:
        return "timed out: " + " | ".join(str(e) for e in (result["timeout"] or [])[-2:])
    r = page(result).get("result") or {}
    if "error" in r:
        return f"error: {r['error']}"
    worst = [b.get("worst", b.get("error")) for b in r.get("readbacks", [])]
    painted = [b.get("sha256", "")[:8] for b in r.get("readbacks", [])]
    size = sorted({b.get("size") for b in r.get("readbacks", [])} - {None})
    cine = f", cine showed {r['cine']}" if "cine" in r else ""
    return f"{r.get('exact')} / {r.get('received')} exact of {r.get('n')}, readbacks' worst |Δ| {worst} sha256 {painted} at {size}{cine}"


def asked(step):
    a = page(step).get("asked") or {}
    return f"slice {a.get('frame')} painted {a.get('painted')} in {a.get('ms')} ms" if a else f"none: {str(step)[:120]}"


def quic(q):
    if "udp_of_uid" in q:
        held = [f"port {u['local_port']} in main process {u['in_main_process']}" for u in q["udp_of_uid"]]
        return f"pid {q['pid']} {q['process']}, UDP of its uid: {held or 'none'}, fds read {q['fds_read']}"
    return f"UDP held: {q.get('udp')}"


def line(row):
    v, r = row["visit"], row["result"]
    if v in ("fill", "on-demand"):
        what = check(r)
    elif v == "return":
        b = page(r["before"])
        what = (f"first {b.get('first')}, jump {(b.get('jump') or {}).get('painted')}, scroll "
                f"{[s.get('painted') for s in b.get('scroll', [])]}; doors {r['doors']}; "
                f"after 60 s away: {asked(r['after'])}; QUIC: {quic(r['quic'])}")
    else:
        what = (f"first {page(r['first']).get('first')}; Wi-Fi off ({r['off']['default']}): {asked(r['slice20'])}; "
                f"Wi-Fi on ({r['on']['default']}): {asked(r['slice40'])}")
    origin = page(row.get("origin")) if isinstance(row.get("origin"), dict) else None
    return f"{row['arm']} round {row['round']} {v}: {what}" + (f"; page {origin}" if origin else "")


for path in sys.argv[1:]:
    print(f"== {path}")
    for text in open(path):
        # The setup run 51994865487's plain rows hold run-as's complaint where the origin goes.
        print(line(json.loads(re.sub(r'"origin": cat: [^,]*,', '"origin": null,', text))))
