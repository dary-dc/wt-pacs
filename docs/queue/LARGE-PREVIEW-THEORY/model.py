"""LARGE-PREVIEW-THEORY: bytes and times of previewing a large series, by link profile and size.

Every input is labelled in notes.md §2; every output is derived. Run: python3 -I model.py
"""
MB = 1e6

# series: name, exact coded bytes B, frames N, megapixels a frame, label
SERIES = [
    ("dbts_b1", 107.41 * MB, 50, 8.52, "measured"),
    ("largest open DBT volume", 1444.96 * MB * 0.126, 53, 13.63, "derived: as stored x 0.126"),
    ("1 GB of b1's frames", 1000 * MB, 466, 8.52, "assumed shape"),
    ("4 GB of b1's frames", 4000 * MB, 1862, 8.52, "assumed shape"),
]
V_SHARE, L_SHARE = 0.2161, 0.271
# effective decode a frame, seconds, at dbts_b1's 8.52 Mpx; scaled by pixels (theory)
DEVICES = {
    "phone": {"V": 0.048, "E": 0.0348, "L": 0.0348 / 4},
    "desktop stand-in": {"V": 0.1036, "E": 0.0231, "L": 0.0231 / 4},
}
PROFILES = [  # name, low, mid, high goodput Mbit/s (link-profiles.md section 5)
    ("home Wi-Fi, measured", 600, 600, 600),
    ("home Wi-Fi, world", 40, 218, 468),
    ("hospital Wi-Fi (assumed)", 50, 100, 200),
    ("public Wi-Fi", 101, 101, 101),
    ("4G/LTE", 7, 27, 85),
    ("5G sub-6", 31, 218, 557),
    ("5G mmWave", 20, 167, 1467),
]
PACE, BURST = 9.4, 25.0  # slices a second: a DBT reader (WINDOW-V1-READER), a burst
T_KEEP = 30.0  # seconds of link the window keeps ahead (WINDOW-V1-DESIGN rule 5)
W_FRAMES = 16  # decoded frames held (the 256 MiB window, dbts_b1)


def wire_s(nbytes, g):
    return nbytes * 8 / (g * 1e6)


def main():
    print("## A. Whole preview on the wire, seconds (decode follows the reader)")
    print("| profile, G mid | " + " | ".join(f"{s[0]}: V · R · E" for s in SERIES) + " |")
    print("|---|" + "---|" * len(SERIES))
    for name, lo, mid, hi in PROFILES:
        cells = []
        for _, b, n, mp, _ in SERIES:
            cells.append(f"{wire_s(V_SHARE*b, mid):.1f} · {wire_s(L_SHARE*b, mid):.1f} · {wire_s(b, mid):.1f}")
        print(f"| {name}, {mid} | " + " | ".join(cells) + " |")

    print("\n## B. Goodput a first pass needs, Mbit/s (wire), and the pace each decode allows on the phone")
    print("| series | MB a frame V · R · E | Mbit/s at 9.4/s V · R · E | at 25/s V · R · E | phone decode pace V · R · E, slices/s |")
    print("|---|---|---|---|---|")
    for name, b, n, mp, _ in SERIES:
        f = b / n
        per = [V_SHARE * f, L_SHARE * f, f]
        d = DEVICES["phone"]
        k = mp / 8.52
        pace = [1 / (d["V"] * k), 1 / (d["L"] * k), 1 / (d["E"] * k)]
        print(f"| {name} | " + " · ".join(f"{x/MB:.2f}" for x in per)
              + " | " + " · ".join(f"{x*8*PACE/1e6:.0f}" for x in per)
              + " | " + " · ".join(f"{x*8*BURST/1e6:.0f}" for x in per)
              + " | " + " · ".join(f"{x:.0f}" for x in pace) + " |")

    print("\n## C. Bytes an open costs when the reader leaves at once, MB: whole preview vs the window (W + G*T)")
    print("| series | whole V · R | window V at G 27 · 218 · 600 | window R at G 27 · 218 · 600 |")
    print("|---|---|---|---|")
    for name, b, n, mp, _ in SERIES:
        f = b / n
        def win(share, g):
            return min(share * b, W_FRAMES * share * f + g * 1e6 / 8 * T_KEEP)
        print(f"| {name} | {V_SHARE*b/MB:.0f} · {L_SHARE*b/MB:.0f} | "
              + " · ".join(f"{win(V_SHARE, g)/MB:.0f}" for g in (27, 218, 600)) + " | "
              + " · ".join(f"{win(L_SHARE, g)/MB:.0f}" for g in (27, 218, 600)) + " |")

    print("\n## D. Read through once at 9.4/s: seconds of reading, and the share of the series a 30 s keep part covers")
    for name, b, n, mp, _ in SERIES:
        print(f"* {name}: {n/PACE:.0f} s a pass; frames reached in 30 s at 9.4/s: {min(n, PACE*30):.0f} of {n}; at 25/s: {min(n, BURST*30):.0f}")

    print("\n## E. Ending exact: bytes if every frame ends exact, and if only the frames rested on do (k of N)")
    for name, b, n, mp, _ in SERIES:
        f = b / n
        for k in (10, 50):
            k = min(k, n)
            print(f"* {name}, k {k}: V then E on rest {(V_SHARE*b + k*f)/MB:.0f} MB; R then rests of k "
                  f"{(L_SHARE*b + k*(1-L_SHARE)*f)/MB:.0f} MB; R then every rest {b/MB:.0f} MB; E {b/MB:.0f} MB")


if __name__ == "__main__":
    main()
