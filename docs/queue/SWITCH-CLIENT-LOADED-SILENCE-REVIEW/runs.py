"""Interleaved before/after rounds of lab/switch-client's test binary; each run's UDP RcvbufErrors delta (host-wide).
usage: runs.py BIN_DIR MODE OUT  (MODE: cpu = the native silence test alone, 10 rounds, beside 4 busy loops;
suite = 18 rounds of the whole suite alone then before and after at once;
twins = 12 rounds of two suites of one arm at once, the arms in a seeded order;
gaps = twins, 18 rounds, built with gap.py: the native silence test's longest wait between media rows after
the second handshake, in us). Seed 20261225. The tests leave their series in /tmp/switch-client-*: removed each round."""
import glob, random, re, shutil, subprocess, sys, time
B, MODE, OUT = sys.argv[1:4]
TEST = "run::tests::a_native_silence_dials_once_with_the_old_dropped"
def drops():
    lines = [l.split() for l in open("/proc/net/snmp") if l.startswith("Udp:")]
    return int(lines[1][lines[0].index("RcvbufErrors")])
def launch(arm, args):
    return arm, time.time(), subprocess.Popen([f"{B}/{arm}.bin", *args], cwd="/home/user/wt-pacs/lab",
                                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
out = open(OUT, "a")
FIRST = int(sys.argv[4]) if len(sys.argv) > 4 else 1
if FIRST == 1: out.write("round\tload\tarm\tresult\tseconds\tudp_rcvbuf_drops\tlongest_gap_us\tfailed tests\tmessages\n")
def finish(r, load, arm, t0, p, d0):
    o = p.communicate()[0]
    res = (re.findall(r"test result: .*?failed", o) or ["no result"])[-1]
    failed = " ".join(re.findall(r"^    (run::tests::\S+)", o, re.M))
    msgs = " | ".join(m.strip() for m in re.findall(r"panicked at (.*?)(?:\n  left|\nnote)", o, re.S)).replace("\n", " / ").replace("\t", " ")
    gap = " ".join(re.findall(r"^GAP (\d+)", o, re.M))
    out.write(f"{r}\t{load}\t{arm}\t{res}\t{time.time()-t0:.1f}\t{drops()-d0}\t{gap}\t{failed}\t{msgs}\n"); out.flush()
def clean():
    for d in glob.glob("/tmp/switch-client-*"): shutil.rmtree(d, ignore_errors=True)
rng = random.Random(20261225)
if MODE == "cpu":
    busy = [subprocess.Popen(["sh", "-c", "while :; do :; done"]) for _ in range(4)]
    for r in range(1, 11):
        arms = ["before", "after"]; rng.shuffle(arms)
        for arm in arms:
            d0 = drops(); a, t0, p = launch(arm, [TEST, "--exact"]); finish(r, "cpu", a, t0, p, d0)
    for b in busy: b.kill()
elif MODE in ("twins", "gaps"):
    for r in range(1, 13 if MODE == "twins" else 19):
        arms = ["before", "after"]; rng.shuffle(arms)
        if r < FIRST: continue
        for arm in arms:
            d0 = drops(); ps = [launch(arm, [] if MODE == "twins" else ["--nocapture"]) for _ in range(2)]
            for a, t0, p in ps: finish(r, MODE, a, t0, p, d0)
            clean()
else:
    for r in range(1, 19):
        arms = ["before", "after"]; rng.shuffle(arms)
        for arm in arms:
            d0 = drops(); a, t0, p = launch(arm, []); finish(r, "alone", a, t0, p, d0)
        d0 = drops(); ps = [launch(a, []) for a in arms]
        for a, t0, p in ps: finish(r, "paired", a, t0, p, d0)
