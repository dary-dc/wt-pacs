"""Rounds of SUITES whole lab/switch-client test suites at once, one binary built with gap.py; one row a suite: whether
the slow-link test failed, its SGAP, SLOSS, SFAR, FARDROPS (those the binary prints) and RELAYGAP lines (gap.py), the host-wide UDP RcvbufErrors delta of the round.
usage: cause.py BIN OUT ROUNDS [SUITES, default 3]"""
import glob, re, shutil, subprocess, sys, time
BIN, OUT, ROUNDS = sys.argv[1], sys.argv[2], int(sys.argv[3])
N = int(sys.argv[4]) if len(sys.argv) > 4 else 3
T = "a_frame_slower_than_the_silence_is_no_change"
def drops():
    lines = [l.split() for l in open("/proc/net/snmp") if l.startswith("Udp:")]
    return int(lines[1][lines[0].index("RcvbufErrors")])
out = open(OUT, "a")
if out.tell() == 0:
    out.write("round\tsuite\tresult\tseconds\tudp_rcvbuf_drops\tslow_link_failed\tsgap\tsloss\tsfar\tfardrops_at_end\trelaygap\tmessage\n")
for r in range(1, ROUNDS + 1):
    d0, t0 = drops(), time.time()
    ps = [subprocess.Popen([BIN, "--nocapture"], cwd="/home/user/wt-pacs/lab", stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True) for _ in range(N)]
    for i, p in enumerate(ps, 1):
        o = p.communicate()[0]
        res = (re.findall(r"test result: .*?failed", o) or ["no result"])[-1]
        failed = re.search(rf"^    run::tests::{T}$", o, re.M) is not None
        sgap = " ".join(re.findall(r"^SGAP (.*)$", o, re.M)).replace(" ", ",").replace(",quiet", " quiet")
        sloss = " ".join(re.findall(r"^SLOSS (.*)$", o, re.M)).replace(" ", ",").replace(",sent", " sent")
        sfar = " ".join(re.findall(r"^SFAR (.*)$", o, re.M))
        fend = " ".join(re.findall(r"^FARDROPS (.*)$", o, re.M))
        rgap = " ".join(re.findall(r"^RELAYGAP (\d+) queue=(\d+)", o, re.M) and [f"{a}/{b}" for a, b in re.findall(r"^RELAYGAP (\d+) queue=(\d+)", o, re.M)])
        m = re.search(rf"{T}.*?panicked at (.*?)(?:\n  left|\nnote)", o, re.S)
        msg = m.group(1).replace("\n", " / ").replace("\t", " ")[:300] if (failed and m) else ""
        msg += " failed: " + " ".join(re.findall(r"^    (run::tests::\S+)", o, re.M))
        out.write(f"{r}\t{i}\t{res}\t{time.time()-t0:.1f}\t{drops()-d0}\t{int(failed)}\t{sgap}\t{sloss}\t{sfar}\t{fend}\t{rgap}\t{msg}\n"); out.flush()
    for d in glob.glob("/tmp/switch-client-*"): shutil.rmtree(d, ignore_errors=True)
