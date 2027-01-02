"""Run a command; print wall time, the largest single process's max RSS, and the peak summed RSS of its process tree and the peak of the host's used memory above its start (sampled 0.5 s)."""
import resource, subprocess, sys, time, os
def tree_rss(pid):
    out = subprocess.run(["ps", "-e", "-o", "pid=,ppid=,rss="], capture_output=True, text=True).stdout.split()
    rows = [tuple(map(int, out[i:i+3])) for i in range(0, len(out), 3)]
    kids, rss = {}, {}
    for p, pp, r in rows: kids.setdefault(pp, []).append(p); rss[p] = r
    tot, st = 0, [pid]
    while st:
        p = st.pop(); tot += rss.get(p, 0); st += kids.get(p, [])
    return tot
def used():
    m = dict(l.split(":") for l in open("/proc/meminfo"))
    return int(m["MemTotal"].split()[0]) - int(m["MemAvailable"].split()[0])
base = used(); top = 0
t = time.monotonic(); p = subprocess.Popen(sys.argv[1:]); peak = 0
while p.poll() is None:
    peak = max(peak, tree_rss(p.pid)); top = max(top, used() - base); time.sleep(0.5)
w = time.monotonic() - t
print(f"exit {p.returncode}, wall {w:.1f} s, max RSS one process {resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss/1024:.0f} MB, peak tree RSS {peak/1024:.0f} MB (shared pages counted per process), peak host memory used above the start {top/1024:.0f} MB", file=sys.stderr)
