"""Run one switch-client test binary filtered to the slow-link test; poll /proc/net/udp every ms; per socket inode keep
its last drops count; split connected (remote port != 0) from unconnected. Prints: ok connected_drops unconnected_drops."""
import subprocess, sys, time
def snap(seen):
    for line in open('/proc/net/udp').read().splitlines()[1:]:
        f = line.split()
        conn = f[2].split(':')[1] != '0000'
        seen[f[9]] = (conn, int(f[-1]))
binary = sys.argv[1]
seen = {}
snap(seen); base = dict(seen)
p = subprocess.Popen([binary, 'a_frame_slower_than_the_silence_is_no_change', '--test-threads', '1'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
while p.poll() is None:
    snap(seen); time.sleep(0.001)
out = p.stdout.read()
c = sum(d for i, (k, d) in seen.items() if k and i not in base)
u = sum(d for i, (k, d) in seen.items() if not k and i not in base)
ok = 'test result: ok. 1 passed' in out
print(ok, c, u, flush=True)
