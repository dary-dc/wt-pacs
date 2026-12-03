"""The derived numbers of design.md: python3 derive.py"""
from math import ceil

MIB = 2**20
SERIES = {"dbts_b1 view": (0.464e6, 50, 0.135 / 3), "dbts_c1 view": (0.090e6, 69, None)}
EXACT_FRAME = 2.148e6
LINKS = (20, 100, 300)
PACES = {"6": 6, "9.4": 9.4, "drill": 8 / (8 / 25 + 0.405), "25": 25}
DECODE_ONE = 0.135
WINDOW = 15

for name, (frame, n, decode) in SERIES.items():
    print(name, f"{frame * n / 1e6:.1f} MB")
    for link in LINKS:
        arrive = link * 1e6 / 8 / frame
        whole = n / arrive
        supply = min(arrive, 1 / decode) if decode else arrive
        waits = {p: max(0.0, whole - n / v) if arrive < v else max(0.0, n / supply - n / v) for p, v in PACES.items()}
        print(f"  {link:>3} Mbit/s: {arrive:5.1f} frames/s, whole in {whole:5.2f} s, shown at most {supply:5.1f}/s; "
              + "first-pass wait begun at the open: " + ", ".join(f"{p} {w:.1f} s" for p, w in waits.items()))

print("still time that removes the wait, dbts_b1 at 20 Mbit/s:",
      {p: round(max(0.0, 50 / (20e6 / 8 / 0.464e6) - 50 / v), 1) for p, v in PACES.items()})
for link in LINKS:
    rate = link * 1e6 / 8
    print(f"{link:>3} Mbit/s: exact frame {EXACT_FRAME / rate:.2f} s on the wire; a jump behind 6 MiB {6 * MIB / rate:.2f} s, "
          f"behind one frame {0.464e6 / rate:.2f} s; reach in 30 s {rate * 30 / 1e6:.0f} MB")
for v in (6, 9.4, 25):
    behind = min(ceil(2 * DECODE_ONE * v) + 1, WINDOW // 2)
    print(f"{v} slices/s: {behind} decoded behind, {WINDOW - 1 - behind} ahead")
print(f"a group of 8 decoded from its keyframe: {8 * DECODE_ONE:.2f} s; backward in groups at most {8 / (8 * DECODE_ONE):.1f} slices/s a decoder")
print(f"cine from the device at 25 on dbts_b1: {1 / (0.135 / 3):.1f} frames/s decoded; 10 ahead last {10 / (25 - 1 / (0.135 / 3)):.1f} s")
