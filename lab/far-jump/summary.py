"""The far jump's two modes: the diagnosis per visit, and the controllers' medians per cell against N.
docs/client/evidence/far-jump-two-modes.md §3, §4

    python3 lab/far-jump/summary.py diag ROWS.jsonl DROPS_DIR
    python3 lab/far-jump/summary.py arms ROWS.jsonl
"""
import json
import re
import statistics
import sys

ONE_STEP = {"JUMP", "RETURN"}
SLOW_MS = 900  # the jump's two modes: no jump of the keep-ahead rows or of these falls between 877 and 1 016 ms
CELLS = ["SCROLL", "SIL17", "SIL30", "JUMP", "RETURN"]


def wait(row):
    return row["steps"][-1] if row["cell"] in ONE_STEP else sum(row["steps"])


def overflowed(row):
    """Server-to-client datagrams the relay's queue dropped over the visit."""
    return int(re.search(r"server->client sent \d+ lost \d+ overflowed (\d+)", row["udp"]).group(1))


def rows_of(path):
    return [json.loads(line) for line in open(path) if line.strip()]


def diag(path, drops):
    print("| round | arm | jump ms | drops before / after the input | 48's last byte | 49's last byte | 49 decoded | 49 painted |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    split = {"fast": [], "slow": []}
    for r in rows_of(path):
        if r.get("void") or not r.get("steps"):
            print(f"| {r['round']} | {r['label']} | void | | | | | |")
            continue
        t0 = r["stepAt"]
        at = [int(line.split()[0]) / 1e6 - r["monoLessEpochMs"] for line in open(f"{drops}/{r['round']}-JUMP-{r['label']}.txt")]
        before = sum(t < t0 for t in at)
        s = {x["i"]: x for x in r.get("stamps") or []}
        rel = lambda i, k: round(s[i][k] - t0) if i in s and k in s[i] else None
        cols = [rel(48, "lastByte"), rel(49, "lastByte"), rel(49, "decodeEnd"), rel(49, "painted")]
        print(f"| {r['round']} | {r['label']} | {wait(r)} | {before} / {len(at) - before} | " + " | ".join("—" if c is None else str(c) for c in cols) + " |")
        if s:
            split["slow" if wait(r) >= SLOW_MS else "fast"].append((cols[1], cols[2] - cols[1], cols[3] - cols[2]))
    print("\n| mode | D visits | 49's last byte | decode end − last byte | paint − decode end |  (medians, ms from the input)\n| --- | --- | --- | --- | --- |")
    for mode, got in split.items():
        if got:
            print(f"| {mode} | {len(got)} | " + " | ".join(f"{statistics.median(c):.0f}" for c in zip(*got)) + " |")


def arms(path):
    rows = rows_of(path)
    done = [r for r in rows if not r.get("error") and r.get("steps")]
    labels = [a for a in ("N", "N2", "C", "B") if any(r["label"] == a for r in done)]
    print(f"{len(rows)} visits, {len(done)} finished, {sum(bool(r.get('void')) for r in done)} of them void by the relay's self-timing")
    for name, keep in (("kept (void left out)", lambda r: not r.get("void")), ("every finished visit", lambda r: True)):
        med = {}
        print(f"\n**{name}**\n\n| cell | arm | n | wait ms | − N | visits with 1 000+ overflowed | MB |\n| --- | --- | --- | --- | --- | --- | --- |")
        for c in CELLS:
            for a in labels:
                got = [r for r in done if r["cell"] == c and r["label"] == a and keep(r)]
                if not got:
                    continue
                w = statistics.median(wait(r) for r in got)
                med[c, a] = w
                mb = statistics.median(r["arrivals"]["bytes"] / 1e6 for r in got)
                flood = sum(overflowed(r) >= 1000 for r in got)
                print(f"| {c} | {a} | {len(got)} | {w:.0f} | {w - med.get((c, 'N'), w):+.0f} | {flood} | {mb:.1f} |")
        print(f"\n| arm | JUMP in the slow mode (≥ {SLOW_MS} ms) | the fast mode's median |\n| --- | --- | --- |")
        for a in labels:
            jumps = [wait(r) for r in done if r["cell"] == "JUMP" and r["label"] == a and keep(r)]
            fast = [j for j in jumps if j < SLOW_MS]
            print(f"| {a} | {len(jumps) - len(fast)} of {len(jumps)} | {statistics.median(fast) if fast else '—'} |")
        print("\nThe rule (§4): the slow share falls, and no cell's median worsens beyond max(30 ms, N2's gap to N).")
        for a in ("C", "B"):
            worse = []
            for c in CELLS:
                if (c, a) in med and (c, "N") in med:
                    floor = max(30, abs(med.get((c, "N2"), med[c, "N"]) - med[c, "N"]))
                    if med[c, a] - med[c, "N"] > floor:
                        worse.append(f"{c} {med[c, a] - med[c, 'N']:+.0f} (floor {floor:.0f})")
            print(f"{a}: worse in {', '.join(worse) or 'no cell'}")


if __name__ == "__main__":
    {"diag": diag, "arms": arms}[sys.argv[1]](*sys.argv[2:])
