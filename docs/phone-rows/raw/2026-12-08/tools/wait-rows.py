"""Waits for a page's rows and is never silent: prints each row's kind as it lands; exits 0 on a summary with every round,
2 on a summary short of rounds, 1 on an error row, 3 when no first row within FIRST s, 4 when no new row within STALL s.
   [SINCE=epoch] wait-rows.py DIR RUN ROUNDS [FIRST=60] [STALL=180]   rows collected before SINCE (default: now) are not this run's"""
import glob, json, sys, time
d, run, rounds = sys.argv[1], sys.argv[2], int(sys.argv[3])
first, stall = (float(x) for x in (sys.argv[4:6] + ["60", "180"][len(sys.argv[4:6]):]))
import os
seen, t0, last = 0, float(os.environ.get("SINCE", time.time())), time.time()
def now(): return time.strftime("%H:%M:%S", time.gmtime())
while True:
    rows = [json.loads(l) for f in sorted(glob.glob(f"{d}/rows-*.jsonl")) for l in open(f) if l.strip()]
    rows = [r for r in rows if r.get("run") == run and r.get("collected", 0) >= t0 - 1]
    for r in rows[seen:]:
        e = r.get("error"); print(now(), r.get("kind"), r.get("round", ""), str(e)[:200] if e else "", flush=True)
    if len(rows) > seen: last = time.time()
    seen = len(rows); kinds = [r.get("kind") for r in rows]
    if "error" in kinds: print(now(), "STOP: an error row"); sys.exit(1)
    if "summary" in kinds:
        n = kinds.count("round"); print(now(), f"rounds {n} of {rounds}", flush=True); sys.exit(0 if n == rounds else 2)
    if not seen and time.time() - t0 > first: print(now(), f"STOP: no row {first:.0f} s after the start"); sys.exit(3)
    if seen and time.time() - last > stall: print(now(), f"STOP: no new row for {stall:.0f} s"); sys.exit(4)
    time.sleep(5)
