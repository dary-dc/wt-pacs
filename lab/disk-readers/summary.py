#!/usr/bin/env python3
"""The asked-frame readers' rows, checked and paired: docs/disk-access/evidence/asked-frame-readers.md §Protocol.
The paced fills' rows, printed without a verdict: docs/disk-access/evidence/what-binds-first.md §What the runs add.

    lab/disk-readers/summary.py ROWS.tsv forced|past-ram
    lab/disk-readers/summary.py FILLS.tsv fills
"""
import csv
import statistics
import sys

RING = {"A4", "A5", "A5aa"}
SLOTS = {"A1": 1, "A1aa": 1, "A2": 1, "A3": 4, "A4": 1, "A5": 4, "A5aa": 4}
# Arms that warm nothing ahead: a miss share under the floor means the region was not cold.
COLD_FLOOR_ARMS = {"A1", "A1aa", "A3", "A4", "A5", "A5aa"}
# Each path's A/A: the copy, then the arm it copies.
AA = {"pool": ("A1aa", "A1"), "ring": ("A5aa", "A5")}
SATURATED = 0.9
# Each contrast answers one question; a pair differs in that factor alone.
CONTRASTS = [
    ("reads at once, pool: 4 against 1", "A3", "A1"),
    ("reads at once, ring: 4 against 1", "A5", "A4"),
    ("ring against pool, 1 at once", "A4", "A1"),
    ("ring against pool, 4 at once", "A5", "A3"),
    ("names advised against none, pool, 1 at once", "A2", "A1"),
    ("names advised (1 at once) against 4 slots, pool", "A2", "A3"),
]
WAIT = {"p50_ns", "p99_ns"}
METRICS = [("p50_ns", 1e-6, "p50 ms"), ("p99_ns", 1e-6, "p99 ms"), ("cpu_ns_per_ask", 1e-3, "CPU µs/frame"),
           ("threads_peak", 1, "threads"), ("rss_per_session", 1, "RSS KiB/session"), ("miss_share", 1, "miss share"),
           ("server_use", 1, "server use"), ("client_use", 1, "client use")]


def path_of(arm):
    return "ring" if arm in RING else "pool"


def load(path):
    rows = list(csv.DictReader(open(path), delimiter="\t"))
    for r in rows:
        n = int(r["label"].lstrip("sfil"))
        r["sessions"] = n
        r["rss_per_session"] = str(float(r["rss_kib"]) / n) if r["rss_kib"] != "-" else "nan"
        reads = int(r["hits"]) + int(r["misses"])
        r["miss_share"] = str(int(r["misses"]) / reads if reads else 0)
        wall = float(r["wall_ns"]) or 1
        server = float(r["cpu_ns_per_ask"]) * int(r["asks"]) if r["cpu_ns_per_ask"] != "-" else float("nan")
        r["server_use"] = str(server / wall / int(r["server_cores"]))
        r["client_use"] = str(float(r["client_cpu_ns"]) / wall / int(r["client_cores"]))
    return rows


def checks(rows, regime):
    """A row that is not cold, or whose arm took another path or read more at once than its slots, is left out."""
    floor = 1.0 if regime == "forced" else 0.95
    fill = lambda r: r["label"].startswith("fill")
    cold = {(r["label"], r["round"]) for r in rows
            if r["arm"] == "A1" and float(r["miss_share"]) >= floor}
    bad = []
    for r in rows:
        rings = int(r["rings"])
        why = []
        if r["arm"] in COLD_FLOOR_ARMS and not fill(r) and float(r["miss_share"]) < floor:
            why.append(f"miss share {float(r['miss_share']):.2f}")
        if r["arm"] == "A2" and (r["label"], r["round"]) not in cold:
            why.append("its cell's A1 row was not cold")
        if rings != (r["sessions"] if r["arm"] in RING and not fill(r) else 0):
            why.append(f"rings {rings}")
        if not fill(r) and r["named"] not in ("-", "") and int(r["named"]) > SLOTS[r["arm"]]:
            why.append(f"named {r['named']} past {SLOTS[r['arm']]} slots")
        if why:
            bad.append((r, ", ".join(why)))
    return bad


def saturated_counts(rows):
    """Session counts where any cell had the server or the client at ≥ 0.9 of its pinned cores."""
    return {r["label"] for r in rows if max(float(r["server_use"]), float(r["client_use"])) >= SATURATED}


def by_round(rows, label, arm, key):
    return {r["round"]: float(r[key]) for r in rows if r["label"] == label and r["arm"] == arm}


def resolution(rows, label, path, key):
    """The p90 over rounds of |copy ÷ arm − 1| for that path's A/A, or None with too few."""
    copy, ref = (by_round(rows, label, arm, key) for arm in AA[path])
    noise = sorted(abs(copy[k] / ref[k] - 1) for k in copy if k in ref and ref[k])
    return noise[min(len(noise) - 1, round(0.9 * (len(noise) - 1)))] if len(noise) >= 3 else None


def pair(rows, label, a, b, key):
    """Per-round ratio a/b, judged against the A/A of the path the two arms take (the larger where they differ)."""
    x, y = by_round(rows, label, a, key), by_round(rows, label, b, key)
    ratios = [x[k] / y[k] for k in x if k in y and y[k]]
    noises = [resolution(rows, label, p, key) for p in {path_of(a), path_of(b)}]
    if len(ratios) < 3 or None in noises:
        return "too few rounds"
    res = max(noises)
    med = statistics.median(ratios) - 1
    agree = max(sum(r > 1 for r in ratios), sum(r < 1 for r in ratios)) / len(ratios)
    verdict = "RESOLVED" if abs(med) > res and agree >= 0.8 else "tie"
    return f"{verdict} {med:+.1%} (resolution {res:.1%}, signs {agree:.0%})"


def main(path, regime):
    rows = load(path)
    bad = checks(rows, regime)
    for r, why in bad:
        print(f"LEFT OUT {r['label']} {r['arm']} {r['round']}: {why}")
    rows = [r for r in rows if all(r is not b[0] for b in bad)]
    labels = sorted({r["label"] for r in rows}, key=lambda l: (l.startswith("fill"), int(l.lstrip("sfil"))))
    saturated = saturated_counts(rows)
    print(f"\nmedians over rounds ({regime}); use is CPU ÷ wall ÷ pinned cores, SATURATED at ≥ {SATURATED}")
    print("cell\tarm\trounds\t" + "\t".join(m[2] for m in METRICS))
    for label in labels:
        for arm in ["A1", "A1aa", "A2", "A3", "A4", "A5", "A5aa"]:
            mine = [r for r in rows if r["label"] == label and r["arm"] == arm]
            if not mine:
                continue
            vals = [statistics.median(float(r[k]) for r in mine) * scale for k, scale, _ in METRICS]
            print(f"{label}\t{arm}\t{len(mine)}\t" + "\t".join(f"{v:.3g}" for v in vals))
    for label in sorted(saturated, key=lambda l: (l.startswith("fill"), int(l.lstrip("sfil")))):
        print(f"SATURATED {label}: no wait contrast judged")
    print("\ncontrasts, each round paired; each path's A/A (A1aa ÷ A1, A5aa ÷ A5) sets the resolution")
    for label in labels:
        if label.startswith("fill"):
            continue
        for name, a, b in CONTRASTS:
            for key, _, title in METRICS[:3]:
                verdict = "SATURATED" if key in WAIT and label in saturated else pair(rows, label, a, b, key)
                print(f"{label}\t{name}\t{title}\t{verdict}")
    fills = [l for l in labels if l.startswith("fill")]
    if fills:
        print("\nfill miss share, no verdict: a 16-frame session opens with 1 to 2 misses (page §The fill)")
        for label in fills:
            share = statistics.median(float(r["miss_share"]) for r in rows if r["label"] == label)
            print(f"{label}\tmiss share {share:.2%}")


def ratio(r, num, den, scale=1.0):
    try:
        return float(r[num]) / float(r[den]) * scale
    except (ValueError, ZeroDivisionError):
        return float("nan")


FILL_METRICS = [
    ("RSS MB/session", lambda r: ratio(r, "rss_kib", "sessions", 1 / 1024)),
    ("fill miss share", lambda r: ratio(r, "fill_misses", "fill_reads")),
    ("warm miss share", lambda r: ratio(r, "warm_misses", "warm_reads")),
    ("warm p50 ms", lambda r: ratio(r, "warm_p50_ns", "one", 1e-6)),
    ("worst run's warm p99 ms", lambda r: ratio(r, "warm_max_p99_ns", "one", 1e-6)),
    ("read twice", lambda r: ratio(r, "dev_bytes", "read_once")),
    ("device MB/s", lambda r: ratio(r, "dev_bytes", "wall_ns", 1e3)),
    ("device busy", lambda r: ratio(r, "dev_busy_ms", "wall_ns", 1e6)),
]


def read_ahead_overhang(rows):
    """Bytes a fill's last advised window reads and never serves, a session, at the open pass's fewest sessions."""
    least = min(r["sessions"] for r in rows if r["pass"] == "open")
    try:
        return statistics.median((int(r["dev_bytes"]) - int(r["fill_bytes"])) / least
                                 for r in rows if r["pass"] == "open" and r["sessions"] == least)
    except ValueError:
        return float("nan")


def fills(path):
    """Medians over rounds per pass, session count and arm; no contrast is judged (none is pre-registered yet)."""
    rows = list(csv.DictReader(open(path), delimiter="\t"))
    for r in rows:
        r["sessions"] = int(r["label"].removeprefix("fills"))
        r["fill_reads"] = int(r["fill_hits"]) + int(r["fill_misses"])
        r["warm_reads"] = int(r["warm_hits"]) + int(r["warm_misses"])
        r["one"] = 1
    overhang = read_ahead_overhang(rows)
    for r in rows:
        r["read_once"] = int(r["fill_bytes"]) + r["sessions"] * overhang
    print("medians over rounds; device counters are host-wide; no verdict; refaults and activations raw only")
    print(f"read twice: device bytes over fill bytes + sessions x {overhang / 1e6:.3g} MB read ahead unserved, "
          "taken from the open pass's fewest sessions (1.0 there by construction)")
    print("pass\tcell\tarm\trounds\t" + "\t".join(m[0] for m in FILL_METRICS))
    for key in sorted({(r["pass"], r["sessions"], r["arm"]) for r in rows}):
        mine = [r for r in rows if (r["pass"], r["sessions"], r["arm"]) == key]
        vals = [statistics.median(f(r) for r in mine) for _, f in FILL_METRICS]
        print(f"{key[0]}\tfills{key[1]}\t{key[2]}\t{len(mine)}\t" + "\t".join(f"{v:.3g}" for v in vals))


if __name__ == "__main__":
    fills(sys.argv[1]) if sys.argv[2] == "fills" else main(*sys.argv[1:3])
