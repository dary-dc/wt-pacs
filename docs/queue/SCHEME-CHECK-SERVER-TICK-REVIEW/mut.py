import sys, subprocess, os, shutil, json, statistics
src, ios, out = sys.argv[1], sys.argv[2], sys.argv[3]
def run(name, f):
    d = f"{out}/{name}"; os.makedirs(d, exist_ok=True)
    shutil.copy(f"{src}/path.jsonl", d)
    with open(f"{d}/ticks.log", "w") as o:
        for l in open(f"{src}/ticks.log"):
            u, L, k = l.split(); o.write(f"{u} {f(k, float(L)):.1f} {k}\n")
    r = subprocess.run(["python3", "tick_windows.py", d], cwd=ios, capture_output=True, text=True).stdout.splitlines()
    print(name, "|", r[-1])
run("asis", lambda k, L: L)
run("thread-on-time", lambda k, L: 0 if k == "thread" else L)
run("task-on-time", lambda k, L: 0 if k == "task" else L)
run("both-on-time", lambda k, L: 0)
