"""Interleaved before/after rounds of lab/switch-client's test binary, gaps mode of
SWITCH-CLIENT-LOADED-SILENCE-REVIEW's runs.py: two suites of one arm at once, the arms in a seeded order, 18 rounds.
Both binaries built with that row's gap.py (GAP: the native silence test's longest wait between media rows after the
second handshake) and this row's gap.py (RGAP: the native reconnect test's after conn=1's handshake), in us.
usage: runs.py BIN_DIR OUT [FIRST_ROUND [SUITES_AT_ONCE, default 2]]. RQUIET: gap.py's, a column of its own. Seed 20261226. Each run's UDP RcvbufErrors delta is host-wide."""
import glob, random, re, shutil, subprocess, sys, time
B, OUT = sys.argv[1:3]
FIRST = int(sys.argv[3]) if len(sys.argv) > 3 else 1
N = int(sys.argv[4]) if len(sys.argv) > 4 else 2
def drops():
    lines = [l.split() for l in open("/proc/net/snmp") if l.startswith("Udp:")]
    return int(lines[1][lines[0].index("RcvbufErrors")])
def launch(arm):
    return arm, time.time(), subprocess.Popen([f"{B}/{arm}.bin", "--nocapture"], cwd="/home/user/wt-pacs/lab",
                                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
out = open(OUT, "a")
if FIRST == 1:
    out.write("round\tarm\tresult\tseconds\tudp_rcvbuf_drops\tsilence_gap_us\treconnect_gap_us\treconnect_quiet_us\tfailed tests\tmessages\n")
def finish(r, arm, t0, p, d0):
    o = p.communicate()[0]
    res = (re.findall(r"test result: .*?failed", o) or ["no result"])[-1]
    failed = " ".join(re.findall(r"^    (run::tests::\S+)", o, re.M))
    msgs = " | ".join(m.strip() for m in re.findall(r"panicked at (.*?)(?:\n  left|\nnote)", o, re.S))
    msgs = msgs.replace("\n", " / ").replace("\t", " ")
    gap = " ".join(re.findall(r"^GAP (\d+)", o, re.M))
    rgap = " ".join(re.findall(r"^RGAP (\d+)", o, re.M))
    quiet = " ".join(re.findall(r"^RQUIET (\d+)", o, re.M))
    out.write(f"{r}\t{arm}\t{res}\t{time.time()-t0:.1f}\t{drops()-d0}\t{gap}\t{rgap}\t{quiet}\t{failed}\t{msgs}\n"); out.flush()
rng = random.Random(20261226)
for r in range(1, 19):
    arms = ["before", "after"]; rng.shuffle(arms)
    if r < FIRST: continue
    for arm in arms:
        d0 = drops(); ps = [launch(arm) for _ in range(N)]
        for a, t0, p in ps: finish(r, a, t0, p, d0)
        for d in glob.glob("/tmp/switch-client-*"): shutil.rmtree(d, ignore_errors=True)
