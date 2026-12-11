#!/usr/bin/env python3
"""The ranked sitting's rule (docs/queue/PHONE-ROUND-SITTING-RANKED.md §Rule), fixed before any row: per cell, arm of the cell
and measure, A's k-th open against B's k-th in block order, by the kit's own interval and verdict.

  ranked_read.py KIT SITTING      KIT: the kit's tree (for lab/devices/release_read.py); SITTING: the blocks' folder
"""
import json
import sys
from pathlib import Path
from statistics import median

# blocks: a mobile cell's <cell><k>-<arm> (B, A, A, B), survival's s<k>-<arm> (A, B, B, A)
MOBILE = [f"{c}{k}-{arm}" for c in "JDT" for k, arm in zip("1234", "BAAB")]
SURVIVAL = ["s1-A", "s2-B", "s3-B", "s4-A"]
# last night's spread (cellular sitting, six opens): the larger of 1 - min/median and max/median - 1
NOISE = {("T", "webtransport", "fill of the window, ms"): 0.07, ("T", "webtransport", "first picture, ms"): 0.13,
         ("T", "websocket", "fill of the window, ms"): 0.25, ("T", "websocket", "first picture, ms"): 0.20,
         ("D", "view", "fill of the window, ms"): 0.24, ("D", "view", "first picture, ms"): 0.34,
         ("D", "exact", "fill of the window, ms"): 0.15, ("D", "level", "fill of the window, ms"): 0.12,
         ("J", "filled", "Lossless on frame 0, ms"): 0.10, ("J", "filled", "fill of the window, ms"): 0.10,
         ("J", "filling", "Lossless on frame 0, ms"): 0.13, ("J", "filling", "first picture, ms"): 0.10}


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()] if path.exists() else []


def series(lines, start, end):
    """The rise of a cumulative counter's samples `utc_ms value…` (column 1) between two times, or None."""
    inside = [(t, v) for t, v in lines if start <= t <= end]
    return inside[-1][1] - inside[0][1] if len(inside) >= 2 else None


def counters(path, column=1):
    out = []
    for line in path.read_text().splitlines() if path.exists() else []:
        parts = line.split()
        if len(parts) > column:
            out.append((int(parts[0]), int(parts[column])))
    return out


def quic_bytes(path_rows, start, end):
    """Sent (with retransmissions) and lost bytes of the QUIC sessions that closed inside the open's span."""
    closed = [r for r in path_rows if r.get("closed") and start <= r.get("unix_ms", 0) <= end + 2000]
    if not closed:
        return None, None
    get = lambda r, *keys: next((r[k] for k in keys if k in r), 0)
    return (sum(get(r, "udp_tx_bytes", "sent_bytes") for r in closed), sum(get(r, "lost_bytes") for r in closed))


def main(kit, sitting):
    sys.path.insert(0, str(Path(kit) / "lab/devices"))
    import release_read as rr

    tx = counters(sitting / "host-tx.log")
    phone = counters(sitting / "phone-bytes.log")
    opens = {arm: {} for arm in "AB"}
    failed = {arm: [] for arm in "AB"}
    for block in MOBILE:
        arm = block[-1]
        block_rows = rows(sitting / block / "rows.jsonl")
        path_rows = rows(sitting / block / "path.jsonl")
        for r in block_rows:
            if r.get("kind") == "open" and not r["ok"]:
                failed[arm].append((block, r["cell"], r["pair"], r["arm"], r.get("failure")))
        for cell, arms in rr.ARMS.items():
            for pair in rr.pairs(block_rows, cell):
                for name, r in zip(arms, pair):
                    m = dict(rr.measures(r))
                    start, end = int((r["at"] - r["seconds"]) * 1000), int(r["at"] * 1000)
                    sent, lost = quic_bytes(path_rows, start, end)
                    for label, value in (("host bytes sent", series(tx, start, end)), ("server QUIC bytes sent", sent),
                                         ("server QUIC bytes lost", lost), ("phone mobile bytes received", series(phone, start, end)),
                                         ("page wire bytes", r.get("wireBytes"))):
                        if value is not None:
                            m[label] = (value, None)
                    opens[arm].setdefault((cell, name), []).append(m)
    for arm in "AB":
        print(f"arm {arm}: {sum(len(v) for v in opens[arm].values())} opens in whole pairs; failed: {len(failed[arm])}")
        for f in failed[arm]:
            print(f"  {f}")
    for (cell, name), b in sorted(opens["B"].items()):
        a = opens["A"].get((cell, name), [])
        n = min(len(a), len(b))
        print(f"\n{cell} {name}: {n} pairs (A then B in block order)")
        for measure in [k for k in b[0] if all(k in x for x in a[:n] + b[:n])]:
            av, bv = [x[measure][0] for x in a[:n]], [x[measure][0] for x in b[:n]]
            fixed = b[0][measure][1]
            kit = rr.TENTH * median(bv) if fixed is None else fixed
            noise = NOISE.get((cell, name, measure), 0) * median(bv)
            print(rr.compared(f"{measure} (B, then A)", bv, av, max(kit, noise)))
    print("\nsurvival (each run's own readings; the rule's cost: any withheld frame or incomplete fill of A, or A's every `back` above B's)")
    for block in SURVIVAL:
        for r in rows(sitting / block / "rows.jsonl"):
            if r.get("cell") in ("O", "O-press"):
                keep = {k: r.get(k) for k in ("cell", "run", "length", "noticedMs", "backMs", "withheld", "fillCompleted", "fillMs", "ok")}
                print(f"  {block} {json.dumps(keep)}")


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))
