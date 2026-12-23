#!/usr/bin/env python3
"""One visit's start, read from Chrome's net log and the server's controller and path traces. lab/wt-start-mode/README.md

    python3 lab/wt-start-mode/reduce.py NETLOG CC_TRACE PATH_TRACE FRAME0_BYTES [VISIT_MONO_MS]   # JSON on stdout

Times are milliseconds on CLOCK_MONOTONIC, the server's clock and the net log's, from the WebTransport client's creation
in the net log, or without one from VISIT_MONO_MS, the driver's clock as it asked the page for the visit.
"""
import json
import sys
from pathlib import Path

BIN_MS = 25
BINS_TO_MS = 1000
H3_CONTROL = 3
DATA_STARTED_BYTES = 20_000
SMALL_WINDOW = 1_000_000


def load_netlog(path):
    text = Path(path).read_text()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return json.loads(text.rstrip().rstrip(",") + "]}")


def jsonl(path):
    p = Path(path)
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []


def netlog_events(netlog):
    names = {v: k for k, v in netlog["constants"]["logEventTypes"].items()}
    return [(int(e["time"]), names[e["type"]], e.get("phase"), e.get("params", {})) for e in netlog["events"]]


def client_side(events):
    quic = [e for e in events if e[1].startswith("QUIC_SESSION")]
    alive = [t for t, n, ph, _ in quic if n == "QUIC_SESSION_WEBTRANSPORT_CLIENT_ALIVE" and ph == 1]
    if not quic:
        return None, {}
    t0 = alive[0] if alive else quic[0][0]
    at = lambda name, pred=lambda p: True: next((t - t0 for t, n, _, p in quic if n == name and pred(p)), None)
    ready = at("QUIC_SESSION_WEBTRANSPORT_SESSION_READY")
    received = [(t - t0, p.get("size", 0)) for t, n, _, p in quic if n == "QUIC_SESSION_PACKET_RECEIVED"]
    ask = next((t - t0 for t, n, _, p in quic if n == "QUIC_SESSION_STREAM_FRAME_SENT" and ready is not None and t - t0 >= ready), None)
    first_media = at("QUIC_SESSION_STREAM_FRAME_RECEIVED", lambda p: p["stream_id"] % 4 == 3 and p["stream_id"] != H3_CONTROL)
    resent = [{"t": t - t0, "level": p.get("encryption_level"), "type": p.get("transmission_type")}
              for t, n, _, p in quic if n == "QUIC_SESSION_PACKET_SENT" and p.get("transmission_type") != "NOT_RETRANSMISSION"]
    gaps_seen = [t - t0 for t, n, _, p in quic if n == "QUIC_SESSION_ACK_FRAME_SENT" and p.get("missing_packets")]
    blocked = [(t - t0, n) for t, n, _, _ in quic if "BLOCKED" in n and n.endswith("RECEIVED")]
    updates = [t - t0 for t, n, _, _ in quic if n.endswith("_FRAME_SENT") and ("WINDOW_UPDATE" in n or "MAX_STREAMS" in n)]
    bins = [0] * (BINS_TO_MS // BIN_MS)
    for t, size in received:
        if 0 <= t < BINS_TO_MS:
            bins[t // BIN_MS] += size
    end = (first_media if first_media is not None else BINS_TO_MS) + 400
    span = [t for t, _ in received if t <= end]
    gap = max(((b - a, a) for a, b in zip(span, span[1:])), default=(None, None))
    return t0, {
        "firstSent": at("QUIC_SESSION_PACKET_SENT"),
        "firstReceived": received[0][0] if received else None,
        "handshakeDone": at("QUIC_SESSION_HANDSHAKE_DONE_FRAME_RECEIVED"),
        "ready": ready,
        "askSent": ask,
        "firstMedia": first_media,
        "resent": resent,
        "acksWithGaps": len(gaps_seen),
        "firstAckWithGap": gaps_seen[0] if gaps_seen else None,
        "blockedReceived": sorted({n for _, n in blocked}),
        "firstBlocked": blocked[0][0] if blocked else None,
        "windowUpdatesSent": len(updates),
        "firstWindowUpdate": updates[0] if updates else None,
        "largestReceiveGap": {"ms": gap[0], "from": gap[1]},
        "receivedBytesPer25ms": bins,
    }


def server_side(cc, path, frame0_bytes, t0):
    if not cc:
        return {}
    start_ms = cc[0]["start_ns"] / 1e6
    on_client = lambda t_us: round(start_ms - t0 + t_us / 1e3, 3) if t0 is not None else None
    row = lambda r: r and {"t": on_client(r["t_us"]), "latestMs": r["latest_us"] / 1e3, "srttMs": r["srtt_us"] / 1e3,
                           "window": r["window"], "inFlight": r["in_flight"], "delivered": r["delivered"], "lost": r["lost"], "mode": r["mode"]}
    frame0 = next((r for r in cc if r["delivered"] >= frame0_bytes), None)
    closed = next((p for p in path if p.get("closed")), path[-1] if path else None)
    to_frame0 = [r for r in cc if r["delivered"] >= DATA_STARTED_BYTES and (frame0 is None or r["t_us"] <= frame0["t_us"])]
    small = sum(b["t_us"] - a["t_us"] for a, b in zip(to_frame0, to_frame0[1:]) if a["window"] < SMALL_WINDOW)
    return {
        "connectionStart": on_client(0),
        "firstAck": row(cc[0]),
        "largestSampleMsBeforeFrame0": max((r["latest_us"] / 1e3 for r in cc if frame0 is None or r["t_us"] <= frame0["t_us"]), default=None),
        "atFrame0": row(frame0),
        "modesToFrame0": list(dict.fromkeys(r["mode"] for r in cc if frame0 is None or r["t_us"] <= frame0["t_us"])),
        "smallWindowMsBeforeFrame0": small / 1e3,
        "end": row(cc[-1]),
        "path": closed and {k: closed[k] for k in ("rtt_us", "min_rtt_us", "cwnd", "congestion_events", "lost_packets", "sent_packets", "current_mtu")},
    }


def reduce(netlog_path, cc_path, path_path, frame0_bytes, visit_mono_ms=None):
    t0, client = client_side(netlog_events(load_netlog(netlog_path))) if Path(netlog_path).exists() else (visit_mono_ms, {})
    return {"client": client, "server": server_side(jsonl(cc_path), jsonl(path_path), frame0_bytes, t0)}


if __name__ == "__main__":
    print(json.dumps(reduce(*sys.argv[1:4], int(sys.argv[4]), float(sys.argv[5]) if len(sys.argv) > 5 else None)))
