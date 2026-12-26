import subprocess, sys
src = open(sys.argv[1]).read()
end = src.index("def near(")
M = [
 ("CAP = min(CREDIT_CONN, SEND_WINDOW)", "CAP = max(CREDIT_CONN, SEND_WINDOW)"),
 ("CREDIT_CONN = 15 * 1024 * 1024", "CREDIT_CONN = 16 * 1024 * 1024"),
 ("css = (1 + 1 / CSS_GROWTH_DIVISOR)", "css = (1 + 2 / CSS_GROWTH_DIVISOR)"),
 ("seen = bdp_bytes(mbps, rtt_ms) +", "seen = 2 * bdp_bytes(mbps, rtt_ms) +"),
 ("window = sum(lost[:n])", "window = sum(lost[:n - 1])"),
 ("for i in range(n, len(lost)):", "for i in range(n + 1, len(lost)):"),
 ("if window > n * BBR3_LOSS_THRESH", "if window > (n + 1) * BBR3_LOSS_THRESH"),
 ("top = min(full, CAP)", "top = full"),
 ("(rtt_ms if left > 0 else 0.0)", "rtt_ms"),
 ("while left > 0 and window < bdp", "while left > 0 and window <= bdp"),
 ('if name == "BBRv3" and p > BBR3_LOSS_THRESH', 'if name == "BBRv3" and p >= BBR3_LOSS_THRESH'),
 ("max(4.0, min(rtt_ms / 8, 16.0))", "max(2.0, min(rtt_ms / 8, 16.0))"),
 ("max(4.0, min(rtt_ms / 8, 16.0))", "max(4.0, min(rtt_ms / 8, 20.0))"),
 ("queue > buf_ms", "queue >= buf_ms"),
 ("2.5 / COPA_DELTA * per_pkt", "2.0 / COPA_DELTA * per_pkt"),
 ("((to_bytes - from_bytes) / MSS", "((to_bytes) / MSS"),
 ("return max(0.0, window - bdp_bytes(mbps, rtt_ms)) / (mbps * 1e6 / 8) * 1e3", "return max(0.0, window - bdp_bytes(mbps, rtt_ms)) / (mbps * 1.1e6 / 8) * 1e3"),
 ("return math.ceil(math.log(k) / math.log(1.25))", "return round(math.log(k) / math.log(1.25))"),
 ("rng = random.Random(seed)", "rng = random.Random(seed + 1)"),
 ("return max(0.0, low - bdp) / rate * 1e3, max(0.0, top - bdp)", "return max(0.0, low - bdp) / rate * 1e3, max(0.0, full - bdp)"),
 ("alpha = 3 * (1 - BETA_CUBIC) / (1 + BETA_CUBIC)", "alpha = 3 * (1 - BETA_CUBIC) / (1 + 2 * BETA_CUBIC)"),
 ("BETA_RENO, BETA_CUBIC, C_CUBIC = 0.5, 0.7, 0.4", "BETA_RENO, BETA_CUBIC, C_CUBIC = 0.5, 0.7, 0.5"),
]
for a, b in M:
    head = src[:end]
    if head.count(a) != 1: print("NOT FOUND", a); continue
    r = subprocess.run([sys.executable, "-I", "-c", head.replace(a, b) + src[end:].replace('if __name__ == "__main__":\n    main()', 'check()')], capture_output=True)
    print("killed  " if r.returncode else "SURVIVES", a, "->", b)
