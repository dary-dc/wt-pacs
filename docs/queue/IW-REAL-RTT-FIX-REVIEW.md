state: started
started: 2026-12-06 14:14 UTC
heartbeat: 2026-12-06 14:15 UTC
by: myvvnpXr
outputs: (pending) findings here; raw checks in docs/queue/IW-REAL-RTT-FIX-REVIEW/
## Resume
Claimed 2026-12-06 14:14 UTC. Reviewing claude/cell-profiles f47b55ef7..758b1873b blind (this session wrote none of IW-REAL-RTT, its review or its fix):
the correction against IW-REAL-RTT-REVIEW B1 and M1, the rerun's protocol (ce18bf850) before its rows (ebae210f6), the summary
recomputed from the jsonl, and whether the lab changes (trace offset, session_ms, phase cell) leave the other cells' rows as before.

Done so far: the correction and the rerun's diff read; the summary recomputed from the jsonl (own numpy bootstrap): every median,
win count and loss mean matches, intervals within bootstrap noise; offsets, seeds and AB/BA order match the protocol. Found: the
page's "a congestion event in every session" at 250 kB does not hold in the rows (13/23). Next: build at 758b1873b (cargo, in the
cp worktree), fetch Verizon-LTE-short into lab/.traces, run `FORMS=lte-trace IW_SIZES=50 OUT=... lab/scripts/first_ask_cells.sh
forms 2` at f47b55ef7 and 758b1873b interleaved, and `phase 2` timed (does 96 runs fit 13:44-13:53?).
