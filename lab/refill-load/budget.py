"""The refill page's theory table: docs/transport/evidence/refill-when-busy.md §2. Every cell is arithmetic."""

WINDOW = 10_000_000  # quinn's send window, bytes: today's bound
CWND_GAIN = 2.0  # quinn's BBR in ProbeBW: cwnd = 2 x bandwidth x min RTT
FRAME = 2_150_000  # bytes, the largest fixture frame (dbts_b1)
LINKS = [  # name, Mbit/s, min RTT ms
    ("LAN, nearby server", 1000, 1),
    ("home Wi-Fi, measured once", 600, 2),
    ("wired, near", 300, 10),
    ("Wi-Fi p50", 200, 30),
    ("cellular p50", 100, 50),
    ("cellular slow", 18, 50),
    ("far, one stream", 27, 150),
]
# Each delay between the bound opening and the frame in quinn, ms. The device's is a 2.15 MB frame at its rate.
POLL = 1.0
HIT = 0.061
DEVICE_MISS = FRAME / 840e6 * 1e3


def budgets(rate_mbit, rtt_ms):
    """(the small bound's, today's) time in ms the link runs on what is already written."""
    bps = rate_mbit * 1e6 / 8
    cwnd = CWND_GAIN * bps * rtt_ms / 1e3
    bound = cwnd / bps * 1e3
    today = (WINDOW - cwnd) / bps * 1e3
    return bound, today, cwnd


def row(name, rate, rtt):
    bound, today, cwnd = budgets(rate, rtt)
    hit, miss = POLL + HIT, POLL + DEVICE_MISS
    return (f"| {name} | {rate} | {rtt} | {cwnd / 1e3:,.0f} | {bound:.0f} | {today:,.0f} | "
            f"{hit / bound:.2f} | {miss / bound:.2f} |")


if __name__ == "__main__":
    print("| link | Mbit/s | min RTT ms | cwnd kB | small bound: ms | today: ms | poll + hit / budget | poll + device miss / budget |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for link in LINKS:
        print(row(*link))
