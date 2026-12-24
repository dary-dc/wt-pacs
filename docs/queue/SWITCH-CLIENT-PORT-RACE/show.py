"""The race shown: SUITES copies of lab/switch-client's test binary at once, ROUNDS rounds, built with show-ports.patch, which
prints each test server's probed port (PORT pid serve port) and its bind's error (BINDFAIL pid port error).
usage: show.py BIN OUT [ROUNDS, default 18 [SUITES, default 3]]. A port is shared when two processes of one round print it."""
import collections, glob, re, shutil, subprocess, sys
BIN, OUT = sys.argv[1:3]
ROUNDS = int(sys.argv[3]) if len(sys.argv) > 3 else 18
N = int(sys.argv[4]) if len(sys.argv) > 4 else 3
out = open(OUT, "a")
out.write("round\tpid\tresult\tservers\tbind_failed\tports_also_served_by_another_suite\tfailed tests\tmessages\n")
for r in range(1, ROUNDS + 1):
    ps = [subprocess.Popen([BIN, "--nocapture"], cwd="/home/user/wt-pacs/lab", stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for _ in range(N)]
    outs = [(p.pid, p.communicate()[0]) for p in ps]
    served = collections.defaultdict(set)
    for pid, o in outs:
        for port in re.findall(r"^PORT \d+ serve (\d+)", o, re.M):
            served[port].add(pid)
    for pid, o in outs:
        res = (re.findall(r"test result: .*?failed", o) or ["no result"])[-1]
        mine = re.findall(r"^PORT \d+ serve (\d+)", o, re.M)
        shared = " ".join(p for p in mine if len(served[p]) > 1)
        fails = " ".join(f"{p}:{e[:60]}" for p, e in re.findall(r"^BINDFAIL \d+ (\d+) (.*)$", o, re.M))
        failed = " ".join(re.findall(r"^    (run::tests::\S+)", o, re.M))
        msgs = " | ".join(m.strip() for m in re.findall(r"panicked at (.*?)(?:\n  left|\nnote)", o, re.S)).replace("\n", " / ").replace("\t", " ")
        out.write(f"{r}\t{pid}\t{res}\t{len(mine)}\t{fails}\t{shared}\t{failed}\t{msgs[:400]}\n"); out.flush()
    for d in glob.glob("/tmp/switch-client-*"): shutil.rmtree(d, ignore_errors=True)
