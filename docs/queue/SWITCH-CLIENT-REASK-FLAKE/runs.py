import random, subprocess, sys, time, re
S = sys.argv[1]
out = open(f"{S}/reask-runs.tsv", "w")
out.write("round\tload\tarm\tresult\tseconds\tfailed tests\n")
rng = random.Random(20261224)
def launch(arm):
    return arm, time.time(), subprocess.Popen([f"{S}/{arm}.bin"], cwd="/home/user/wt-pacs/lab", stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
def finish(r, load, arm, t0, p):
    o = p.communicate()[0]
    res = (re.findall(r"test result: .*?failed", o) or ["no result"])[-1]
    failed = " ".join(re.findall(r"^    (run::tests::\S+)", o, re.M))
    out.write(f"{r}\t{load}\t{arm}\t{res}\t{time.time()-t0:.1f}\t{failed}\n"); out.flush()
for r in range(1, 19):
    arms = ["before", "after"]; rng.shuffle(arms)
    for arm in arms:
        a, t0, p = launch(arm); finish(r, "alone", a, t0, p)
    ps = [launch(a) for a in arms]
    for a, t0, p in ps: finish(r, "paired", a, t0, p)
