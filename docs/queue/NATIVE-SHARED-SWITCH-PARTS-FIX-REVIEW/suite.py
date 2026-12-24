"""lab switch-client suite, arms interleaved in a seeded order per round; one row per run with the kernel's UDP RcvbufErrors delta."""
import random, subprocess, sys, os
ARMS = {"tip 14cbe3380": "tip", "change 1847dba7b": "base", "before 2f8e2b6ad": "b0"}
def rcvbuf():
    lines = [l.split() for l in open("/proc/net/snmp") if l.startswith("Udp:")]
    return int(lines[1][lines[0].index("RcvbufErrors")])
rounds, out = int(sys.argv[1]), open(sys.argv[2], "a")
rng = random.Random(20261224)
print("round\tarm\tresult\trcvbuf_errors\tfailed tests", file=out, flush=True)
for r in range(1, rounds + 1):
    order = list(ARMS); rng.shuffle(order)
    for arm in order:
        w = ARMS[arm]; before = rcvbuf()
        p = subprocess.run(["cargo", "test", "-p", "switch-client", "--quiet"], cwd=f"/tmp/wt-{w}/lab",
                           env={**os.environ, "CARGO_TARGET_DIR": f"/tmp/tgt-lab-{w}"}, capture_output=True, text=True)
        o = p.stdout + p.stderr
        res = next((l.split(";")[0] + ";" + l.split(";")[1] for l in o.splitlines() if l.startswith("test result")), "no result")
        failed = sorted({l.split()[0] for l in o.splitlines() if l.endswith("--- FAILED")})
        print(f"{r}\t{arm}\t{res}\t{rcvbuf() - before}\t{' '.join(failed)}", file=out, flush=True)
