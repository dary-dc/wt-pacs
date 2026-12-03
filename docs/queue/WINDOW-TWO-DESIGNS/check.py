"""WINDOW-TWO-DESIGNS: the one number the two pages state differently, re-derived. python3 check.py"""
N, W, FRAME_MB, PACE = 50, 15, 0.464, 9.4  # dbts_b1 view (measured), window, DBT pace (READER)

for mbit in (20, 100, 300):
    rate = mbit / 8 / FRAME_MB              # frames a second at the nominal rate, from the first byte
    pass_s = (N - 1) / PACE
    opening = W / rate
    whole = N / rate
    print(f"{mbit} Mbit/s: {rate:.1f} frames/s; opening window held {opening:.2f} s; series held {whole:.2f} s")
    for t in (0.0, 2.0, opening, 4.0, 4.1, 9.0):
        kept = max(0.0, whole - (t + pass_s))           # the link never rests: arrivals k/rate from the open
        today = max(0.0, max(whole, max(t, opening) + (N - W) / rate) - (t + pass_s))  # idle once W is held, until the reader moves
        print(f"  reader starts {t:4.2f} s after the open: kept part waits {kept:.2f} s, today {today:.2f} s")
