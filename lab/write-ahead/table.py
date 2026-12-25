"""The write-ahead page's table: docs/transport/evidence/write-ahead.md §4. Theory: every cell is arithmetic."""
import math

W = 10_000_000  # quinn's send window, bytes
LINKS = [  # name, Mbit/s, base RTT s, standing queue s under a saturating fill
    ("cellular p50", 100, 0.050, 0.75),
    ("cellular slow (p10 rate, p90 queue)", 18, 0.050, 1.80),
    ("cellular p50, queue held (bbr-bound)", 100, 0.050, 0.0),
    ("Wi-Fi p50", 200, 0.030, 0.22),
    ("far, one stream", 27, 0.150, 0.0),
    ("wired, near", 300, 0.010, 0.0),
    ("lab r150", 20, 0.150, 0.0),
    ("lab r40", 20, 0.040, 0.0),
]
FRAMES = [20_000, 250_000, 2_150_000]
F_AT_JUMP = 0.5  # share of the frame being sent still to send at the jump, its mean


def depth(rtt_e, tf):
    return min(16, max(4, math.ceil(0.95 * (1 + rtt_e / tf))))


def cells(rate, rtt, q, size):
    r = rate * 1e6 / 8
    tf, rtt_e, f = size / r, rtt + q, F_AT_JUMP
    d = depth(rtt_e, tf)
    a = max((f + d - 1) * tf, f * tf + rtt_e) + tf
    cwnd = r * rtt_e
    begun_next = min(1.0, cwnd / size)
    lst = rtt_e + f * tf + begun_next * tf + tf
    blocked = max(0.0, (d * size + size - W) / r)
    b = rtt_e + tf + blocked
    c = rtt_e + tf
    busy = lambda k: min(1.0, k * tf / (rtt_e + tf))
    return dict(D=d, Tf=tf, A=a, L=lst, b=b, c=c, idle_A4=1 - busy(4), idle_A=1 - busy(d),
                waste_A=(f + d - 1) * size, waste_L=(f + begun_next) * size, waste_c=0.0, waste_c_finished=(1 - f) * size)


def ms(s):
    return f"{s * 1000:,.0f}".replace(",", " ")


if __name__ == "__main__":
    print("| link | frame | Tf ms | D | A = (a) = (d) | L = (a) + list | (b) alone | (c) | idle, depth 4 / D | unwanted kB a jump: A, L, (c) |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for name, rate, rtt, q in LINKS:
        for size in FRAMES:
            x = cells(rate, rtt, q, size)
            print(f"| {name} | {size // 1000} kB | {ms(x['Tf'])} | {x['D']} | {ms(x['A'])} | {ms(x['L'])} | {ms(x['b'])} | {ms(x['c'])} "
                  f"| {x['idle_A4']:.2f} / {x['idle_A']:.2f} | {x['waste_A'] / 1e3:,.0f}, {x['waste_L'] / 1e3:,.0f}, 0 |")
