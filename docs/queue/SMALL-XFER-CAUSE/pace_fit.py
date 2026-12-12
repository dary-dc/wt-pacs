# Derived, not measured: C1x's extra time for W if quinn's pacer sends one 77 593 B frame at 1.25 x cwnd/srtt, cwnd assumed
# bbr's 240 000 B start, srtt the run's TCP connect; against the 50 Mbit/s link that S, unpaced, is held to.
FRAME, CWND, LINK = 77_593, 240_000, 50e6 / 8
for run, srtt, w, s in (("run 1", 0.1135, 146, 117), ("run 2", 0.1798, 225, 183)):
    paced, line = FRAME / (1.25 * CWND / srtt), FRAME / LINK
    print(f"{run}: paced {1e3 * paced:.0f} ms, at the link {1e3 * line:.0f} ms, extra {1e3 * (paced - line):.0f} ms derived; "
          f"C1x W - S measured {w - s} ms (medians {w}, {s})")
