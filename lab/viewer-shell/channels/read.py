"""Each cell of a channels visit: sent, arrived, exact, order, p50 and p95 latency (ms). port-to-worker.md §Protocol.

    python3 read.py OUT/android.json OUT/ios-*.json
"""
import json
import math
import sys


def nearest_rank(values: list[float], p: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    return ordered[max(0, math.ceil(p / 100 * len(ordered)) - 1)]


def offset(pings: list[list[float]]) -> tuple[float, float]:
    """Worker time minus app time at the ping with the least round trip, and that round trip."""
    t0, tw, t1 = min((p for p in pings if p[0] is not None), key=lambda p: p[2] - p[0])
    return tw - (t0 + t1) / 2, t1 - t0


def socket_offset(run: dict, half: int) -> float | None:
    """The clocks joined again over the socket's own first ping series: a check on the stream's offset."""
    pings = run.get("socketPings", [])[:half]
    return offset(pings)[0] if any(p[0] is not None for p in pings) else None


def cells(run: dict) -> list[dict]:
    plan = run["plan"]
    half = plan["pings"]
    before, rtt = offset(run["pings"][:half])
    after = offset(run["pings"][half:])[0] if len(run["pings"]) > half else None
    sent = {(b, s): t for b, s, t in run["sends"]}
    arrivals: dict[int, list] = {}
    for block, seq, t, length, exact, via in run["page"]["arrivals"]:
        arrivals.setdefault(block, []).append((seq, t, length, exact, via))
    rows: dict[tuple, dict] = {}
    for b in plan["blocks"]:
        key = (b["arm"], b["load"], b["size"])
        row = rows.setdefault(key, {"arm": b["arm"], "load": b["load"], "size": b["size"], "sent": 0, "arrived": 0,
                                    "exact": 0, "blocks": 0, "in_order": 0, "latency": []})
        got = arrivals.get(b["block"], [])
        row["sent"] += sum(1 for (blk, _s) in sent if blk == b["block"])
        row["arrived"] += len(got)
        row["exact"] += sum(1 for _s, _t, length, exact, via in got if exact and length == b["bytes"] and via == b["arm"])
        row["blocks"] += 1
        seqs = [s for s, *_ in got]
        row["in_order"] += seqs == sorted(seqs)
        row["latency"] += [t - before - sent[(b["block"], s)] for s, t, *_ in got if (b["block"], s) in sent]
    out = []
    for row in rows.values():
        lat = row.pop("latency")
        out.append(row | {"p50_ms": nearest_rank(lat, 50), "p95_ms": nearest_rank(lat, 95)})
    by_socket = socket_offset(run, half)
    meta = {"least_rtt_ms": rtt, "offset_drift_ms": None if after is None else after - before,
            "socket_offset_minus_ms": None if by_socket is None else by_socket - before}
    return [r | meta for r in sorted(out, key=lambda r: (r["size"], r["load"], r["arm"]))]


def main(paths: list[str]) -> None:
    for path in paths:
        run = json.load(open(path))
        if "plan" not in run:
            print(f"{path}: no result: {json.dumps(run)[:300]}")
            continue
        rows = cells(run)
        print(f"\n{path}: {run['system']}, least round trip {rows[0]['least_rtt_ms']:.2f} ms, offset drift {rows[0]['offset_drift_ms']}, socket offset − stream offset {rows[0]['socket_offset_minus_ms']}")
        print("| size | load | arm | sent | arrived | exact | blocks in order | p50 ms | p95 ms |")
        print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for r in rows:
            p50, p95 = (f"{v:.2f}" if v is not None else "—" for v in (r["p50_ms"], r["p95_ms"]))
            print(f"| {r['size']} | {r['load']} | {r['arm']} | {r['sent']} | {r['arrived']} | {r['exact']} | {r['in_order']}/{r['blocks']} | {p50} | {p95} |")


if __name__ == "__main__":
    main(sys.argv[1:])
