import subprocess, sys
src = open(sys.argv[1]).read()
body_end = src.index("def near(")
M = [
 ("COPA_DELTA = 0.5", "COPA_DELTA = 0.25"), ("BBR3_LOSS_THRESH = 0.02", "BBR3_LOSS_THRESH = 0.03"),
 ("BBR3_HEADROOM = 0.15", "BBR3_HEADROOM = 0.10"), ("SEND_WINDOW = 10_000_000", "SEND_WINDOW = 6_291_456"),
 ("10 * (rtt_ms + held)", "8 * (rtt_ms + held)"), ("(2 * bdp_bytes(mbps, rtt_ms) -", "(3 * bdp_bytes(mbps, rtt_ms) -"),
 ("* 8 * rtt_ms / 1e3", "* 6 * rtt_ms / 1e3"), ("return 1.25 / COPA_DELTA", "return 2.5 / COPA_DELTA"),
 ("return mbps * (1 - p)", "return mbps"), ("return mbps * 1e6 / 8 / MSS", "return mbps * 1e6 / MSS"),
 ("return mbps * 1e6 / 8 * rtt_ms / 1e3", "return mbps * 1e6 * rtt_ms / 1e3"), ("return window_pkts * MSS * 8 /", "return window_pkts * MSS /"),
 ("(1 + BETA_RENO) / (2 * (1 - BETA_RENO) * p)", "(1 + BETA_RENO) / (2 * p)"), ("concave >= friendly", "concave <= friendly"),
 ("low = top if CAP < full else beta * top", "low = beta * top"), ("window *= 2", "window *= 3"),
 ("return size / (mbps * 1e6 / 8) * 1e3 + rtt_ms", "return size / (mbps * 1e6 / 8) * 1e3"),
 ("math.ceil(math.log2(bdp_bytes", "math.floor(math.log2(bdp_bytes"), ("max(4.0, min(rtt_ms / 8, 16.0))", "max(4.0, min(rtt_ms / 4, 16.0))"),
 ("/ MSS / C_CUBIC) ** (1 / 3)", "/ MSS / C_CUBIC) ** (1 / 2)"), ("return cubic_grow_s(bdp_bytes(mbps, rtt_ms), bdp_bytes(mbps * k, rtt_ms))", "return cubic_grow_s(0, bdp_bytes(mbps * k, rtt_ms))"),
 ("* hystart_thresh_ms(rtt_ms) / 1e3", "* 0"), ("CSS_GROWTH_DIVISOR, CSS_ROUNDS = 4, 5", "CSS_GROWTH_DIVISOR, CSS_ROUNDS = 4, 4"),
 ("return seen * css, 2 * seen * css", "return seen * css, seen * css"), ("max(0.0, window - bdp_bytes", "(window - bdp_bytes"),
 ("if window > n * BBR3_LOSS_THRESH", "if window >= n * BBR3_LOSS_THRESH"), ("range(n * (rounds + 1))", "range(n * 2)"),
 ("window += lost[i] - lost[i - n]", "window += lost[i]"), ("if window > n * BBR3_LOSS_THRESH:\n            return True", "if window > n * BBR3_LOSS_THRESH:\n            return False"), ("math.log(1.25))\n\n\ndef inflight", "math.log(1.5))\n\n\ndef inflight"), ("math.log(1.25)) * 8", "math.log(1.5)) * 8"),
 ("per_pkt = MSS / (mbps * 1e6 / 8) * 1e3", "per_pkt = MSS / (mbps * 1e6) * 1e3"), ("held = min(queue, buf_ms)", "held = queue"),
]
bad = 0
for a, b in M:
    head = src[:body_end]
    if head.count(a) != 1:
        print("NOT FOUND", a); bad += 1; continue
    mut = head.replace(a, b) + src[body_end:]
    r = subprocess.run([sys.executable, "-I", "-c", mut + "\ncheck()"], capture_output=True)
    if r.returncode == 0:
        print("SURVIVES", a, "->", b); bad += 1
print("mutants", len(M), "surviving or missing", bad)
