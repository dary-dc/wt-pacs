"""Each WebTransport dial in a round's Chrome net-log, on the host's clock from the restore (R): its start, its packets
before the first one answered, its states and how it closed. Usage: netlog.py RUN [ORDER...]; netlog.py --trim RUN
keeps of each net-log its dials' events alone, gzipped.
docs/transport/evidence/redial-after-a-drop.md §4"""
import gzip
import json
import sys
from pathlib import Path

SHOWN = ("STATE_CHANGED", "CLOSED", "CERT", "SSL", "ERROR", "HANDSHAKE")


def read(path):
    text = gzip.decompress(path.read_bytes()).decode() if path.suffix == ".gz" else path.read_text()
    # A browser that did not exit cleanly leaves the events' list open.
    return json.loads(text if text.rstrip().endswith("}") else text.rstrip().rstrip(",") + "]}")


def trim(path):
    log = read(path)
    c = log["constants"]
    kinds = {c["logSourceType"][k] for k in ("WEB_TRANSPORT_CLIENT", "CERT_VERIFIER_JOB")}
    kept = {"constants": {k: c[k] for k in ("logEventTypes", "logSourceType", "logEventPhase", "timeTickOffset")},
            "events": [e for e in log["events"] if e["source"]["type"] in kinds]}
    Path(f"{path}.gz").write_bytes(gzip.compress(json.dumps(kept).encode()))
    path.unlink()


def dials(run, order):
    row = next(r for r in map(json.loads, (run / "rows.jsonl").read_text().splitlines()) if r["order"] == order)
    log = read(next(run.glob(f"netlog-{order}.json*")))
    c = log["constants"]
    types = {v: k for k, v in c["logEventTypes"].items()}
    client = c["logSourceType"]["WEB_TRANSPORT_CLIENT"]
    at = lambda e: (int(e["time"]) + int(c["timeTickOffset"]) - row["restoredAt"]) / 1000
    print(f"order {order} {row['browser']} {row['cut']}: cut R{(row['cutAt'] - row['restoredAt']) / 1000:+.2f}s, "
          f"painted R{(row['paintedAt'] - row['restoredAt']) / 1000:+.2f}s" if row.get("paintedAt") else "")
    for e in log["events"]:
        error = e.get("params", {}).get("net_error")
        if types.get(e["type"]) == "CERT_VERIFIER_JOB" and error:
            print(f"  certificate check R{at(e):+.3f}s net_error {error}")
    by_dial = {}
    for e in log["events"]:
        if e["source"]["type"] == client:
            by_dial.setdefault(e["source"]["id"], []).append(e)
    for events in by_dial.values():
        if at(events[-1]) < (row["cutAt"] - row["restoredAt"]) / 1000:
            continue  # ended before the cut: the round's opening
        names = [types.get(e["type"], "?") for e in events]
        sent = [f"{at(e):+.2f}" for e, n in zip(events, names) if n == "QUIC_SESSION_PACKET_SENT"]
        heard = next((at(e) for e, n in zip(events, names) if n == "QUIC_SESSION_PACKET_RECEIVED"), None)
        url = events[0].get("params", {}).get("url", "")
        print(f"  dial R{at(events[0]):+.3f}s {url.split('/', 3)[-1] or '/'}; first answer "
              f"{'none' if heard is None else f'R{heard:+.3f}s'}; packets sent before it {len([s for s in sent if heard is None or float(s) < heard])}"
              f" at R {' '.join(sent[:8]) if heard is None else ''}")
        for e, n in zip(events, names):
            if any(k in n for k in SHOWN):
                p = e.get("params", {})
                detail = p.get("error", p).get("details") if isinstance(p.get("error", p), dict) else None
                state = f"{p.get('last_state')}->{p.get('next_state')}" if "next_state" in p else ""
                print(f"    R{at(e):+.3f}s {n.removeprefix('QUIC_SESSION_')} {state} {detail or json.dumps(p)[:160]}")


if sys.argv[1] == "--trim":
    for p in Path(sys.argv[2]).glob("netlog-*.json"):
        trim(p)
    sys.exit()
run = Path(sys.argv[1])
orders = [int(o) for o in sys.argv[2:]] or sorted(int(p.name.split("-")[1].split(".")[0]) for p in run.glob("netlog-*.json*"))
for o in orders:
    dials(run, o)
