"""Review rerun: before 49d5e43e4 (relay mutated back) and after f35462251 interleaved, seed 20261225; the slow-link
test alone with connected/unconnected socket drops, then the whole suite with the kernel's Udp RcvbufErrors delta."""
import random, re, subprocess, sys
ARMS = {"before 49d5e43e4": "/tmp/tgt-b/debug/deps/switch_client-b5696b79a9b5727a",
        "after f35462251": "/tmp/tgt-a/debug/deps/switch_client-e19dd3d0a646dfd4"}
def rcvbuf():
    l = [x.split() for x in open('/proc/net/snmp') if x.startswith('Udp:')]
    return int(l[1][l[0].index('RcvbufErrors')])
na, ns = int(sys.argv[1]), int(sys.argv[2])
rng = random.Random(20261225)
with open('alone.tsv', 'a') as f:
    print("round\tarm\tok\tconnected_socket_drops\tunconnected_socket_drops", file=f, flush=True)
    for r in range(1, na + 1):
        o = list(ARMS); rng.shuffle(o)
        for a in o:
            ok, c, u = subprocess.run(["python3", "-I", "alone.py", ARMS[a]], capture_output=True, text=True).stdout.split()
            print(f"{r}\t{a}\t{ok}\t{c}\t{u}", file=f, flush=True)
with open('suite.tsv', 'a') as f:
    print("round\tarm\tok\trcvbuf_errors\tfailed", file=f, flush=True)
    for r in range(1, ns + 1):
        o = list(ARMS); rng.shuffle(o)
        for a in o:
            b = rcvbuf()
            p = subprocess.run([ARMS[a]], capture_output=True, text=True)
            failed = sorted(set(re.findall(r"^    (\S+)$", p.stdout, re.M)))
            print(f"{r}\t{a}\t{p.returncode == 0}\t{rcvbuf() - b}\t{','.join(failed) or '-'}", file=f, flush=True)
