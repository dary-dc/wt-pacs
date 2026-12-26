"""Each asked frame's losses at both ends, inside its own window: docs/native/evidence/asked-frame-steps.md §What is read.

  python3 -I losses.py OUT > losses.jsonl 2> losses-verdict.json   OUT/congestion and OUT/drain too
"""
import gzip
import json
import statistics
import sys
from pathlib import Path

SERVER_PORT = 4433
SHELL_UID = 2000
# An ask this much over its decode's fastest tenth is in a step: half the ~30 ms step, the page's figure.
STEP_MS = 15
PAUSE_MS = 300


def windows(asks: list) -> list:
    """Each ask's window in epoch ms: from its post to the next ask's, the last closed a pause after its receipt."""
    starts = [a["at"] for a in asks]
    ends = starts[1:] + [asks[-1]["at"] + asks[-1]["ms"] + PAUSE_MS] if asks else []
    return list(zip(starts, ends))


def socket_class(local: str, remote: str, uid: int) -> str:
    port = lambda a: int(a.rsplit(":", 1)[1], 16)
    if port(local) == SERVER_PORT:
        return "server"
    if uid == SHELL_UID:
        return "relay"
    return "app_connected" if port(remote) == SERVER_PORT else "app_unconnected"


def socket_series(path: Path) -> dict:
    """Per socket class, `[(epoch ms, inode, drops)]` in order: each line a socket's drops as they changed."""
    out, t = {}, None
    if not path.exists():
        return out
    for line in path.read_text().splitlines():
        f = line.split()
        if f[:1] == ["t"]:
            t = int(f[1]) / 1e6 if f[1].isdigit() else None
        elif len(f) == 5 and t is not None:
            out.setdefault(socket_class(f[1], f[2], int(f[3])), []).append((t, f[0], int(f[4])))
    return out


def drops_in(series: list, start: float, end: float) -> int | None:
    """The drops of a class's sockets over `[start, end)`, None if no socket of it was seen by `end`."""
    at = lambda t: {inode: d for when, inode, d in series if when < t}
    before, after = at(start), at(end)
    return sum(d - before.get(inode, 0) for inode, d in after.items()) if after else None


def server_rows(out: Path) -> dict:
    """The server's path samples by session, from the folder's own file or the one above (a server for each visit)."""
    path = next((p for p in (out / "path.jsonl.gz", out.parent / "path.jsonl.gz") if p.exists()), None)
    rows = {}
    if path:
        for line in gzip.open(path, "rt"):
            r = json.loads(line)
            rows.setdefault(r["session_id"], []).append(r)
    return rows


def busiest(sessions: dict, start: float, end: float) -> list:
    """The session that sent the most over `[start, end)`: the visit's own connection to the server."""
    sent = lambda rs: max((r["sent_packets"] for r in rs if r["unix_ms"] < end), default=0) - max(
        (r["sent_packets"] for r in rs if r["unix_ms"] < start), default=0)
    return max(sessions.values(), key=sent, default=[])


def server_in(rows: list, start: float, end: float) -> dict | None:
    """The connection's counters over `[start, end)`: the last sample before each edge, None without one before both."""
    last = lambda t: max((r for r in rows if r["unix_ms"] < t), key=lambda r: r["unix_ms"], default=None)
    a, b = last(start), last(end)
    if a is None or b is None or a is b:
        return None
    keys = ("lost_packets", "lost_bytes", "congestion_events", "sent_packets", "sent_bytes")
    return {k: b[k] - a[k] for k in keys} | {"cwnd": b["cwnd"], "rtt_us": b["rtt_us"]}


def carrier_drops(stamps: list, start: float, end: float) -> int | None:
    """The carrier socket's drops from its ask written (hop 4) to the frame whole (hop 6), each its first in the window."""
    lo, hi = start * 1000, end * 1000
    written = next((s for s in stamps if s[0] == 4 and lo <= s[1] <= hi and len(s) > 2), None)
    whole = written and next((s for s in stamps if s[0] == 6 and written[1] <= s[1] <= hi), None)
    if not whole or written[2] is None or whole[2] is None:
        return None
    return whole[2] - written[2]


def visit_rows(d: Path, sessions: dict) -> list:
    result = json.loads((d / "visit.json").read_text()).get("result") or {}
    page = result.get("page") or {}
    asks = [a for a in page.get("asks") or [] if "at" in a]
    stamps = sorted(result.get("stamps") or [], key=lambda s: s[1])
    sockets = socket_series(d / "socket-drops.txt")
    spans = windows(asks)
    conn = busiest(sessions, spans[0][0], spans[-1][1]) if spans else []
    rows = []
    for k, (ask, (start, end)) in enumerate(zip(asks, spans)):
        row = {"visit": d.name, "arm": d.name.split("-", 1)[1].rsplit("-d", 1)[0], "decode": page.get("decode"), "ask": k, "ms": ask["ms"],
               "bytes": ask["bytes"], "server": server_in(conn, start, end), "carrier_drops": carrier_drops(stamps, start, end),
               "socket_drops": {c: drops_in(s, start, end) for c, s in sorted(sockets.items())}}
        rows.append(row)
    return rows


def mark_steps(rows: list) -> None:
    """An ask is in a step when over its decode's fastest tenth, every arm's, by STEP_MS."""
    for decode in {r["decode"] for r in rows}:
        mine = sorted(r["ms"] for r in rows if r["decode"] == decode)
        floor = mine[len(mine) // 10]
        for r in rows:
            if r["decode"] == decode:
                r["step"] = r["ms"] > floor + STEP_MS


def share(rows: list, test) -> str:
    known = [r for r in rows if test(r) is not None]
    return f"{sum(1 for r in known if test(r))} of {len(known)}"


def summary(rows: list) -> dict:
    out = {}
    lost = lambda r: r["server"]["lost_packets"] > 0 if r["server"] else None
    for key in sorted({(r["arm"], r["decode"]) for r in rows}, key=str):
        mine = [r for r in rows if (r["arm"], r["decode"]) == key]
        visits = {}
        for r in mine:
            visits.setdefault(r["visit"], []).append(r["step"])
        counted = [r for r in mine if r["server"] and r["bytes"]]
        sent = [r["server"]["sent_bytes"] / r["bytes"] for r in counted]
        out[f"{key[0]} d{int(bool(key[1]))}"] = {
            "asks": len(mine),
            "visits_in_steps": f"{sum(1 for v in visits.values() if sum(v) * 2 > len(v))} of {len(visits)}",
            "stepped": share(mine, lambda r: r["step"]),
            "stepped_with_server_loss": share([r for r in mine if r["step"]], lost),
            "fast_with_server_loss": share([r for r in mine if not r["step"]], lost),
            "stepped_with_carrier_drops": share([r for r in mine if r["step"]], lambda r: None if r["carrier_drops"] is None else r["carrier_drops"] > 0),
            "fast_with_carrier_drops": share([r for r in mine if not r["step"]], lambda r: None if r["carrier_drops"] is None else r["carrier_drops"] > 0),
            "sent_per_byte_needed_median": round(statistics.median(sent), 3) if sent else None,
            "sent_per_byte_needed_sum": round(sum(r["server"]["sent_bytes"] for r in counted) / sum(r["bytes"] for r in counted), 3) if counted else None,
            "server_lost_packets": sum(r["server"]["lost_packets"] for r in counted),
            "carrier_drops_in_asks": sum(r["carrier_drops"] or 0 for r in mine),
            "wait_ms_median": round(statistics.median(r["ms"] for r in mine), 1),
            "socket_drops_in_asks": {c: sum(r["socket_drops"].get(c) or 0 for r in mine) for c in sorted({c for r in mine for c in r["socket_drops"]})},
        }
    return out


def main(out: Path) -> None:
    sessions = server_rows(out)
    visits = sorted(p for p in out.iterdir() if (p / "visit.json").exists())
    rows = [r for d in visits for r in visit_rows(d, server_rows(d) if (d / "path.jsonl.gz").exists() else sessions)]
    mark_steps(rows)
    for r in rows:
        print(json.dumps(r))
    json.dump(summary(rows), sys.stderr, indent=1)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
