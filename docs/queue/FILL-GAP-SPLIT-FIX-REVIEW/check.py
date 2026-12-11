#!/usr/bin/env python3
"""Recompute FILL-GAP-SPLIT-FIX's new numbers from the medians, round trips and parts the page cites; imports nothing of the page's."""
B, CAP = 34_277_351, 53e6
W = [("H3-HOST-RUN 1", 6757, 128, 658), ("H3-HOST-RUN 2", 6668, 117, 584),
     ("TCP-WAYS-RUN 1", 6979, 188, 1078), ("TCP-WAYS-RUN 2", 6717, 146, 784)]  # (run, median ms, rtt ms, part 2 ms)
P1 = (133, 202)  # part 1 at 30-45 B a 1 200 B datagram (the review's band)
BBR_START = (125, 150)
res, bbr = [], []
for run, med, rtt, p2 in W:
    floor = rtt + B * 8 / CAP * 1000
    gap = med - floor
    r = (gap - P1[1] - p2, gap - P1[0] - p2)
    res += r
    b = (gap - p2 + BBR_START[0], gap - p2 + BBR_START[1])  # part 1 cancels: p1 + (gap - p1 - p2) + start
    bbr.append((run, b, (1 + b[0] / floor, 1 + b[1] / floor)))
    print(f"{run}: floor {floor:.0f} gap {gap:.0f} x{med/floor:.3f} residual {r[0]:.0f}-{r[1]:.0f} "
          f"= {r[0]/med:.1%}-{r[1]/med:.1%} of the fill; under bbr gap {b[0]:.0f}-{b[1]:.0f} x{bbr[-1][2][0]:.3f}-{bbr[-1][2][1]:.3f}")
print(f"residual over four W runs: {min(res):.0f}-{max(res):.0f} ms")
lo = min(b[1][0] for b in bbr); hi = max(b[1][1] for b in bbr)
print(f"gap under bbr, per run: {lo:.0f}-{hi:.0f} ms, x{min(b[2][0] for b in bbr):.3f}-{max(b[2][1] for b in bbr):.3f}")
print(f"the fix's sum of independent bands (93-183 + 338-665 + 125-150): {93+338+125}-{183+665+150} ms")
