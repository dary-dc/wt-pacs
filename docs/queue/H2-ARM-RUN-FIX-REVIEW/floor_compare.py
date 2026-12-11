import json, re, sys
fr = open(sys.argv[1]).read().splitlines()
rows = sys.argv[2]
def norm(v):  # floor-recheck writes "better"/"worse"/"tie"/"not decided"; h2_read writes "W bbr better"
    return v.split()[-1] if v.split()[-1] in ("better", "worse") else v
bad = n = 0
cur = None
for line in fr:
    m = re.match(r"(read-[\w-]+\.json) run (\d) (\S+) (.+?): ([+-][\d.]+) \[([+-][\d.]+), ([+-][\d.]+)\].*S A/A m ([\d.]+) (.+?)\s*$", line)
    if m:
        f, run, seg, name, med, lo, hi, fl, v = m.groups()
        d = json.load(open(f"{rows}/{f}"))
        r = d["runs"][int(run) - 1]["segments"][seg]["readings"][name]
        ok = (norm(r["verdict"]) == v and abs(r["median"] - float(med)) < 6e-4 and abs(r["floor"] - float(fl)) < 6e-4
              and abs(r["lo"] - float(lo)) < 6e-4 and abs(r["hi"] - float(hi)) < 6e-4)
        n += 1; bad += not ok
        if not ok: print("DIFF", line, r)
        continue
    m = re.match(r"held over the runs \((read-[\w-]+\.json)\)", line)
    if m: cur = json.load(open(f"{rows}/{m.group(1)}")); continue
    m = re.match(r"\s+(\S+ .+?): h2_read .+? \| §8.1.1's floor (.+?)(\s+<- differs)?$", line)
    if m:
        k, v = m.group(1), m.group(2)
        got = norm(cur["held"][k]); n += 1
        if got != v: bad += 1; print("HELD DIFF", k, got, v)
print(n, "compared,", bad, "differ")
