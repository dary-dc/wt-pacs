# usage: interleave.py <rows.tsv> <runs per arm> <page+strip,...> <seed> <dir>: <dir> holds page-<arm>.js, strip-<arm>.js and series/grey.sbnd (repeat.sh packs it); docs/reviews/strip-check-flake.md
import random, shutil, subprocess, sys, datetime
S, R = sys.argv[5], subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
arms=sys.argv[3].split(","); reps=int(sys.argv[2]); out=open(sys.argv[1],"a")
order=[a for a in arms for _ in range(reps)]; random.Random(int(sys.argv[4])).shuffle(order)
for k,a in enumerate(order):
    page,strip=a.split("+")
    shutil.copy(f"{S}/page-{page}.js",f"{R}/lab/viewer/check-page.js"); shutil.copy(f"{S}/strip-{strip}.js",f"{R}/client/viewer/strip.js")
    p=subprocess.run(["node","client/viewer/check.mjs","--series",f"{S}/series/grey.sbnd","--decoder","htj2k","--strip","--preset","on-demand"],cwd=R,capture_output=True,text=True)
    f=next((l for l in (p.stdout+p.stderr).splitlines() if "FAIL" in l),"")
    out.write(f"{a}\t{k}\t{datetime.datetime.now(datetime.UTC):%H:%M:%S}\t{p.returncode}\t{f}\n"); out.flush()
shutil.copy(f"{S}/page-after.js",f"{R}/lab/viewer/check-page.js"); shutil.copy(f"{S}/strip-real.js",f"{R}/client/viewer/strip.js")
