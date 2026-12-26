"""Per arm of a thresholds cell: datagrams sent for each one a clean Cubic fill needs, the end smoothed RTT,
and that RTT against the same controller's `stock` arm on the same link and round.

Usage: python3 end_rtt.py rows.tsv
"""
import statistics
import sys

# rows.tsv columns: round, arm, fill ms, datagrams sent, lost, congestion events, end smoothed RTT ms, arm before.
sent, rtt = {}, {}
for line in open(sys.argv[1]):
    f = line.rstrip("\n").split("\t")
    sent[(f[0], f[1])] = int(f[3])
    rtt[(f[0], f[1])] = int(f[6])
rounds = sorted({r for r, _ in sent})
needed = statistics.median(sent[(r, "cubic stock j0")] for r in rounds)

print(f"{'arm':<20} {'sent/needed':>11} {'min-max':>11} {'end rtt ms':>10} {'min-max':>9}"
      f" {'- stock ms':>10} {'min-max':>9} {'higher':>6}")
for controller in ("cubic", "bbr"):
    for threshold in ("stock", "p12", "p12t5/4"):
        for link in ("j0", "r2", "r10", "loss1"):
            arm, base = f"{controller} {threshold} {link}", f"{controller} stock {link}"
            s = [sent[(r, arm)] / needed for r in rounds]
            t = [rtt[(r, arm)] for r in rounds]
            line = (f"{arm:<20} {statistics.median(s):>11.2f} {min(s):>5.2f}-{max(s):<5.2f}"
                    f" {statistics.median(t):>10.0f} {min(t):>4}-{max(t):<4}")
            if threshold != "stock":
                d = [rtt[(r, arm)] - rtt[(r, base)] for r in rounds]
                line += (f" {statistics.median(d):>+10.0f} {min(d):>+4}/{max(d):<+4}"
                         f" {sum(x > 0 for x in d):>4}/{len(d)}")
            print(line)
