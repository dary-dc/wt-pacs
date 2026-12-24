"""Before 49d5e43e4 and after 6eabff2de interleaved in a seeded order: the slow-link test alone with each socket's drops,
then the whole switch-client suite with the kernel's UDP RcvbufErrors delta and the failed tests, one row per run."""
import os, random, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from socks import once, rcvbuf, why_failed
ARMS = {"before 49d5e43e4": ("/tmp/wt-before/lab", "/tmp/tgt-lab-before"), "after 6eabff2de": ("/tmp/wt-after/lab", "/tmp/tgt-lab-tip")}
alone_rounds, suite_rounds, alone_out, suite_out = int(sys.argv[1]), int(sys.argv[2]), open(sys.argv[3], "a"), open(sys.argv[4], "a")
rng = random.Random(20261224)
print("round\tarm\tok\trcvbuf_errors\trelay_far_drops\tother_socket_drops\twhy", file=alone_out, flush=True)
for r in range(1, alone_rounds + 1):
    order = list(ARMS); rng.shuffle(order)
    for arm in order:
        ok, delta, by, why = once(*ARMS[arm])
        print(f"{r}\t{arm}\t{ok}\t{delta}\t{by.get('relay_far', 0)}\t{sum(v for k, v in by.items() if k != 'relay_far')}\t{why}", file=alone_out, flush=True)
print("round\tarm\tok\trcvbuf_errors\tseconds\tfailed\twhy", file=suite_out, flush=True)
for r in range(1, suite_rounds + 1):
    order = list(ARMS); rng.shuffle(order)
    for arm in order:
        lab, target = ARMS[arm]; before, t = rcvbuf(), time.time()
        p = subprocess.run(["cargo", "test", "-p", "switch-client", "--quiet"], cwd=lab, env={**os.environ, "CARGO_TARGET_DIR": target}, capture_output=True, text=True)
        failed = sorted(set(re.findall(r"^    (\S+)$", p.stdout, re.M)))
        print(f"{r}\t{arm}\t{p.returncode == 0}\t{rcvbuf() - before}\t{time.time() - t:.1f}\t{','.join(failed) or '-'}\t{why_failed(p.stdout)}", file=suite_out, flush=True)
