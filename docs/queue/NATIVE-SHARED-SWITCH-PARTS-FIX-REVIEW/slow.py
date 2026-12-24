"""The slow-link test alone, arms interleaved in a seeded order; the kernel's UDP RcvbufErrors delta per run."""
import random, subprocess, sys, os, time
ARMS = {"tip 14cbe3380": "tip", "change 1847dba7b": "base"}
def rcvbuf():
    lines = [l.split() for l in open("/proc/net/snmp") if l.startswith("Udp:")]
    return int(lines[1][lines[0].index("RcvbufErrors")])
rounds, out = int(sys.argv[1]), open(sys.argv[2], "a")
rng = random.Random(1224)
print("round\tarm\tok\trcvbuf_errors\tseconds", file=out, flush=True)
for r in range(1, rounds + 1):
    order = list(ARMS); rng.shuffle(order)
    for arm in order:
        w = ARMS[arm]; before = rcvbuf(); t = time.time()
        p = subprocess.run(["cargo", "test", "-p", "switch-client", "--quiet", "--", "--exact", "run::tests::a_frame_slower_than_the_silence_is_no_change"],
                           cwd=f"/tmp/wt-{w}/lab", env={**os.environ, "CARGO_TARGET_DIR": f"/tmp/tgt-lab-{w}"}, capture_output=True, text=True)
        print(f"{r}\t{arm}\t{p.returncode == 0}\t{rcvbuf() - before}\t{time.time() - t:.1f}", file=out, flush=True)
