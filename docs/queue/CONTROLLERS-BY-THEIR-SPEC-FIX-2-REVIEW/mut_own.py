import subprocess, sys
src = open(sys.argv[1]).read()
end = src.index("def near(")
M = [
 ("if window > n * BBR3_LOSS_THRESH", "if window >= n * BBR3_LOSS_THRESH"),
 ("window += lost[i] - lost[i - n]", "window += lost[i] - lost[i - n + 1]"),
 ("window += lost[i] - lost[i - n]", "window += lost[i]"),
 ("window = sum(lost[:n])", "window = sum(lost[1:n])"),
 ("for _ in range(n * (rounds + 1))", "for _ in range(n * rounds)"),
 ("rng.random() < p", "rng.random() <= p"),
 ("BBR3_LOSS_THRESH = 0.02", "BBR3_LOSS_THRESH = 0.021"),
]
for a, b in M:
    head = src[:end]
    if head.count(a) != 1: print("NOT FOUND", a); continue
    r = subprocess.run([sys.executable, "-I", "-c", head.replace(a, b) + src[end:].replace('if __name__ == "__main__":\n    main()', 'check()')], capture_output=True)
    print("killed  " if r.returncode else "SURVIVES", a, "->", b)
