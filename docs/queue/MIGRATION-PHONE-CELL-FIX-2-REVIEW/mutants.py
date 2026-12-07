import subprocess, shutil, sys
D=sys.argv[2].rstrip('/')+'/'  # lab/session-survival of the tree under test
src=open(sys.argv[1]).read()
M=[
# FIX-REVIEW's classes, on this code
("change span start <= -> <", "start - CLOCK_SLACK_MS <= t < end", "start - CLOCK_SLACK_MS < t < end"),
("change span end < -> <=", "<= t < end - CLOCK_SLACK_MS})", "<= t <= end - CLOCK_SLACK_MS})"),
("change span end unshifted", "t < end - CLOCK_SLACK_MS})", "t < end})"),
("redial start <= -> <", "sum(start <= t < end", "sum(start < t < end"),
("redial end < -> <=", "sum(start <= t < end for", "sum(start <= t <= end for"),
("redial whole round", "sum(start <= t < end for t in", "sum(True for t in"),
("wait start unslacked", "if start - IN_FLIGHT_MS <= f", "if start <= f"),
("wait end unslacked", "< end - IN_FLIGHT_MS]", "< end]"),
("remote != -> ==", 'a["remote"] != b["remote"]', 'a["remote"] == b["remote"]'),
("max -> min", "round(max(waits))", "round(min(waits))"),
("precedence moved over died", '"died" if redials else "moved" if moved else "kept"', '"moved" if moved else "died" if redials else "kept"'),
("before-wait at last switch", 'f["askedAt"] < at[0] - IN_FLIGHT_MS]', 'f["askedAt"] < at[-1] - IN_FLIGHT_MS]'),
("change time from earlier row", '(b["unix_ms"], s) for s', '(a["unix_ms"], s) for s'),
("last span ends at its start+inf->at[-1]+12000", 'ends = at[1:] + [float("inf")]', 'ends = at[1:] + [at[-1] + 1]'),
("median -> mean", "statistics.median(before)", "statistics.mean(before)"),
# n2-n4 survivors of the earlier review
("n2 redial before first counted at it", "sum(start <= t < end for t in", "sum((start <= t or i == 0) and t < end for t in"),
("n4 sort removed", 'for p in sorted(path_rows, key=lambda p: p["unix_ms"]):', 'for p in path_rows:'),
("n3 changes as set of addresses", 'for a, b in zip(r, r[1:]) if a["remote"] != b["remote"]]', 'for a, b in zip(r, r[1:]) if a["remote"] != b["remote"] and b["remote"] not in {x["remote"] for x in r[:r.index(b)]}]'),
# this fix's own
("slack sign flipped", "start - CLOCK_SLACK_MS <= t < end - CLOCK_SLACK_MS", "start + CLOCK_SLACK_MS <= t < end + CLOCK_SLACK_MS"),
("slack 0", "CLOCK_SLACK_MS = 2000", "CLOCK_SLACK_MS = 0"),
("slack 1000", "CLOCK_SLACK_MS = 2000", "CLOCK_SLACK_MS = 1000"),
("slack 3000", "CLOCK_SLACK_MS = 2000", "CLOCK_SLACK_MS = 3000"),
("unclaimed empty", "unclaimed = sorted([t, sid] for t, sid in changes if t < at[0] - CLOCK_SLACK_MS)", "unclaimed = []"),
("unclaimed all", "for t, sid in changes if t < at[0] - CLOCK_SLACK_MS)", "for t, sid in changes)"),
("unclaimed unslacked", "if t < at[0] - CLOCK_SLACK_MS)", "if t < at[0])"),
("unclaimed <=", "if t < at[0] - CLOCK_SLACK_MS)", "if t <= at[0] - CLOCK_SLACK_MS)"),
("unclaimed sid,t", "sorted([t, sid] for", "sorted([sid, t] for"),
("redials take slack too", "sum(start <= t < end for t in", "sum(start - CLOCK_SLACK_MS <= t < end - CLOCK_SLACK_MS for t in"),
("session join first row's own", 'if row["began"] <= first[p["session_id"]] <= row["ended"]', 'if row["began"] <= p["unix_ms"] <= row["ended"]'),
]
kill=surv=0
for name,a,b in M:
    if src.count(a)!=1: print('BADPAT',name, src.count(a)); continue
    open(D+'handover.py','w').write(src.replace(a,b))
    r=subprocess.run([sys.executable,'-B','-m','unittest','handover_test'],cwd=D,capture_output=True,text=True)
    k=r.returncode!=0
    kill+=k; surv+=not k
    print('KILLED ' if k else 'SURVIVED', name)
open(D+'handover.py','w').write(src)
print(kill,'killed',surv,'survived')
