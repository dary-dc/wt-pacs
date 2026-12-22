"""The stop on the product's viewer: medians and slow-mode counts per arm, and §8's rule. docs/transport/evidence/a-jump-during-a-fill.md §8

    python3 lab/jump-stop-viewer/summary.py ROWS.jsonl [...]
"""
import json
import statistics
import sys

SLOW_MS = 900
ARMS = ("N", "N2", "S", "W", "WS", "WC")
RULE = (("S", "N"), ("WC", "W"), ("WS", "W"))


def wait(row):
    return row["steps"][-1] if row["cell"] == "JUMP" else sum(row["steps"])


def main(paths):
    rows = [json.loads(line) for p in paths for line in open(p) if line.strip()]
    kept = [r for r in rows if not r.get("error") and not r.get("void") and r.get("steps")]
    print(f"{len(rows)} visits, {len(kept)} kept, {len(rows) - len(kept)} void or failed")
    stat = {}
    print("\n| cell | arm | n | median ms | slow mode | fast mode's median | MB |\n| --- | --- | --- | --- | --- | --- | --- |")
    for cell in ("JUMP", "SCROLL"):
        for a in ARMS:
            waits = [wait(r) for r in kept if r["cell"] == cell and r["label"] == a]
            if not waits:
                continue
            mb = statistics.median((r.get("arrivals") or {}).get("bytes", 0) / 1e6 for r in kept if r["cell"] == cell and r["label"] == a)
            slow = sum(w >= SLOW_MS for w in waits)
            fast = [w for w in waits if w < SLOW_MS]
            stat[cell, a] = (statistics.median(waits), slow, len(waits))
            fast_median = f"{statistics.median(fast):.0f}" if fast else "—"
            print(f"| {cell} | {a} | {len(waits)} | {statistics.median(waits):.0f} | {slow if cell == 'JUMP' else '—'} | {fast_median if cell == 'JUMP' else '—'} | {mb:.1f} |")
    if ("JUMP", "N") not in stat or ("JUMP", "N2") not in stat:
        return
    (m_n, s_n, _), (m_n2, s_n2, _) = stat["JUMP", "N"], stat["JUMP", "N2"]
    floor_ms, floor_slow = max(30, abs(m_n2 - m_n)), max(2, abs(s_n2 - s_n))
    print(f"\nJUMP's noise: median {floor_ms:.0f} ms, slow-mode count {floor_slow}")
    worse = {}
    for arm, ref in RULE:
        if ("JUMP", arm) not in stat or ("JUMP", ref) not in stat:
            continue
        (m, s, _), (m_r, s_r, _) = stat["JUMP", arm], stat["JUMP", ref]
        worse[arm] = m - m_r > floor_ms or s - s_r > floor_slow
        print(f"{arm} against {ref}: median {m - m_r:+.0f} ms, slow mode {s - s_r:+d}: {'worse' if worse[arm] else 'no worse'}")
    if "S" in worse and "WC" in worse:
        print("outcome:", "DROP" if worse["S"] else "NEARBY" if worse["WC"] else "KEEP")


if __name__ == "__main__":
    main(sys.argv[1:])
