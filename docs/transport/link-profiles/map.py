#!/usr/bin/env python3
"""Derive link-profiles.md §5: each delivery's time to a whole viewable series, per profile, device and size."""
MB = 1e6
# Series: exact bytes, frames, view share of exact, level-1 prefix share (None where the frame does not shrink 2x).
SERIES = {
    "dbts_a1": (67.81 * MB, 56, 4.64 / 67.81, None),
    "dbts_b1": (107.41 * MB, 50, 0.2161, 0.271),
    "1 GB, b1's frames": (1000 * MB, 466, 0.2161, 0.271),
    "4 GB, b1's frames": (4000 * MB, 1862, 0.2161, 0.271),
}
# Effective decode seconds a frame (all decoders): view, exact; level-1 assumed a quarter of exact (theory).
DEVICES = {
    "phone": {"dbts_b1": (2.41 / 50, 1.74 / 50), "dbts_a1": (2.41 / 50 * 52.6 / 207.1, 1.74 / 50 * 16.1 / 46.2)},
    "desktop stand-in": {"dbts_b1": (0.2071 / 2, 0.0462 / 2), "dbts_a1": (0.0526 / 2, 0.0161 / 2)},
}
PROFILES = [  # name, goodput Mbit/s a session might see (low, middle, high), label
    ("home Wi-Fi, measured", (600, 600, 600)),
    ("home Wi-Fi, world", (40, 218, 468)),
    ("hospital Wi-Fi (assumed)", (50, 100, 200)),
    ("wired hospital LAN (assumed)", (100, 500, 940)),
    ("public Wi-Fi", (101, 101, 101)),
    ("4G/LTE, one far stream", (7, 27, 85)),
    ("5G sub-6", (31, 218, 557)),
    ("5G mmWave", (20, 167, 1467)),
]


def decode(device, name):
    table = DEVICES[device]
    return table.get(name, table["dbts_b1"])


def times(name, device, g_mbit):
    exact, n, view, level = SERIES[name]
    d_v, d_e = decode(device, name)
    g = g_mbit * 1e6 / 8
    t = {"view": max(exact * view / g, n * d_v), "exact": max(exact / g, n * d_e)}
    t["resolution"] = max(exact * level / g, n * d_e / 4) if level else None
    return t


def crossovers(name, device):
    exact, n, view, level = SERIES[name]
    d_v, d_e = decode(device, name)
    b_e = exact / n * 8 / 1e6
    out = {"G_view_decode": b_e * view / d_v, "G_exact_over_view": b_e / d_v}
    if level:
        out["G_resolution_over_view"] = b_e * level / d_v
    return out


if __name__ == "__main__":
    for device in DEVICES:
        for name in ("dbts_a1", "dbts_b1"):
            print(device, name, {k: round(v) for k, v in crossovers(name, device).items()})
    for device in DEVICES:
        print(f"\n{device}\n| profile | G low · mid · high | " + " | ".join(SERIES) + " |")
        print("| --- | --- |" + " --- |" * len(SERIES))
        for prof, gs in PROFILES:
            cells = []
            for name in SERIES:
                parts = []
                for g in gs[1:2]:
                    t = times(name, device, g)
                    best = min((v, k) for k, v in t.items() if v is not None)
                    fmt = lambda k: f"{t[k]:.1f}" if t[k] is not None else "—"
                    parts.append(f"V {fmt('view')} · E {fmt('exact')} · R {fmt('resolution')} → **{best[1][0].upper()}**")
                cells.append(" ".join(parts))
            print(f"| {prof} | {gs[0]} · {gs[1]} · {gs[2]} | " + " | ".join(cells) + " |")
