"""The whole switch-client suite once; /proc/net/udp polled each millisecond: each socket's most drops, the top ones."""
import os, subprocess, sys, time
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from socks import table, rcvbuf
lab, target = sys.argv[1], sys.argv[2]
seen, before = {}, rcvbuf()
p = subprocess.Popen(["cargo", "test", "-p", "switch-client", "--quiet", "--", "--exact", sys.argv[3]], cwd=lab, env={**os.environ, "CARGO_TARGET_DIR": target}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
while p.poll() is None:
    for inode, (local, remote, drops) in table().items():
        seen[inode] = (local, remote, max(drops, seen.get(inode, (0, 0, 0))[2]))
    time.sleep(0.001)
top = sorted(seen.values(), key=lambda v: -v[2])
print(f"ok={p.returncode == 0} rcvbuf_errors={rcvbuf() - before} sockets={len(seen)} dropping={sum(1 for v in top if v[2])} sum={sum(v[2] for v in top)}")
for v in top[:8]:
    print(*v, sep="\t")
