state: started
started: 2026-12-02 20:55 UTC
heartbeat: 2026-12-02 22:13 UTC
by: TjpmNzZk
outputs: claude/release-asks-first (PR 473)
## Resume
Done (claude/release-asks-first): 20010a21a merged claude/eval-release d5def12b7 in; aa3c2d68a B2's five passages;
6fb83e837 DEEP103/DEEP18 and an A6 arm in lab/asks-first/run.mjs, pre-registered in the stream-shape ADR §Asks first
(20:57 UTC, before any row). Deep rows (21:03-21:17, 162 visits, 136 kept): lab/asks-first/rows-1202-deep.jsonl,
summary-1202-deep.txt. **A worse**: fill after a jump DEEP103 J1 x1.062, DEEP18 J1 x1.071, DEEP18 J3 x1.057 (tol 5 %);
jumps tie or better (DEEP18 J1 x0.645); F ties. So by the rule A6 (A + --send-window-bytes 6291456) against P.
Setup on this host: servers at target/release (A) and /home/user/parent/target/release (P, d5def12b7); fixtures in
demo-series/ (demo-series.sh's steps for dbts_b1 and dbts_b1-q8-g8); TS client built; gen_dev_cert.sh.
Running since 21:18 UTC, about 80 min: ARMS=P,AA,A6 FORMS=CLEAN,LTE,LOSS,DEEP103,DEEP18 CELLS=J1,J3,F,X RUNS=9
OUT=lab/asks-first/rows-1202-a6.jsonl (taskset -c 0-2 node lab/asks-first/run.mjs, env as the first run).
Next: summary.mjs on it; A6 nothing worse on any cell -> A6 is the change (link default 6 MiB send window, timed);
else asks first stays out of this release, PR 473 says so. ADR results either way; lines/release; gate on the merge.
## Result
