#!/usr/bin/env python3
"""The three regions of W by link (derived): need N = R(m + a) + 2P, ceiling (W - 2P)/(m + a), the queue W allows (W - R m)/R."""
P, A = 65536, 0.025
WS = [("2 MiB", 2 << 20), ("4 MiB", 4 << 20), ("10 MB", 10_000_000)]
LINKS = [  # name, Mbit/s, shortest round trip ms
    ("5 Mbit/s, 40 ms", 5, 40), ("20 Mbit/s, 40 ms", 20, 40), ("cellular median", 103, 26),
    ("cellular p90", 309, 52), ("Wi-Fi median", 218, 10), ("Wi-Fi p90", 468, 26),
    ("cellular median, far server", 103, 150), ("US cellular p90", 625, 55),
]
print("| link | N, MB | " + " | ".join(f"W = {n}: region, ceiling Mbit/s, queue it allows s" for n, _ in WS) + " |")
print("| --- | --- |" + " --- |" * len(WS))
for name, mbit, ms in LINKS:
    r, m = mbit * 1e6 / 8, ms / 1e3
    need = r * (m + A) + 2 * P
    cells = []
    for _, w in WS:
        region = 1 if w < need else 2
        ceiling = (w - 2 * P) / (m + A) * 8 / 1e6
        queue = max(0.0, (w - r * m) / r)
        cells.append(f"{region}, {min(ceiling, mbit):.0f}{'' if ceiling < mbit else ' (full)'}, {queue:.2f}")
    print(f"| {name} | {need / 1e6:.2f} | " + " | ".join(cells) + " |")
