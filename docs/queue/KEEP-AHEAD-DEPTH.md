state: started
started: 2026-12-22 16:37 UTC
heartbeat: 2026-12-22 18:26 UTC
by: VUuvbdkU
outputs: claude/keep-ahead-depth 7c30a56df

## Plan

*Decided by the brief:* the rule (a new default removes a wait of 100 ms or more in a case a reader meets, costs no jump more
than 50 ms, its extra MB shown beside it); no product change; the product's viewer, not a stand-in.
1. Theory table first (T, from the fixtures' sizes and the code's K unit, `keepMs` × the measured goodput): per series kind
   and pace, the silence D hides, D's fill time at 5, 20, 100 Mbit/s, what each K adds in s and MB. Page pushed.
2. Candidates (K = 0; s of link; frames/MB; the rest under a size; K only while moving one way) cut to at most three
   survivors by the table, each a lab lever on the arm's tree only (a URL key for `keepMs`, not a preset), the JUMP-WAIT
   stop (`claude/jump-wait`'s client change) taken into the K > 0 arms as the brief asks.
3. The page's decision, outcomes and predictions pushed before any counted visit; then `lab/window-v0/jump.mjs` extended
   (silence through the relay's `blackout`, jump while keeping, return, scroll past the window), arms interleaved in
   Williams order, `dbts_b1-q8-g8` on this 4-vCPU container, LTE-like link at 20 Mbit/s; the A/A arm for noise.
4. Verdict by the rule, proposal for the owner, fix rows for any defect found (this file's rule).
*Checked by:* the page's commit before the first counted row; the summary recomputed from the rows by a second script.

## Resume

2026-12-22 18:26 UTC: §6 pushed (no K passes; the stop slows the jump on the viewer). Re-check at 55 of 96 (rows/recheck.jsonl). Next: §7 results, design.md Open line, line doc, fix rows for the stop, PR
2026-12-22 18:15 UTC: Counted rounds 1-8 done and pushed (rows/rows.jsonl, 240 visits). §7 re-check running: CAP=/tmp/kad/cap ARMS=N,N2,NS,K2S,K2C,WC CELLS=JUMP,SCROLL RUNS=8 FIRST=11 OUT=rows/recheck.jsonl. Next: §6 results, verdict, fix rows
2026-12-22 17:54 UTC: rows.jsonl at 168 of 240, pushed; run continues. Resume as before
2026-12-22 17:34 UTC: rows.jsonl at 103 of 240, pushed; run continues. Resume as before: rerun the missing rounds with FIRST, then the §7 re-check
2026-12-22 17:14 UTC: rows.jsonl at 38 of 240 visits, pushed; run continues (pid of node lab/keep-ahead-depth/run.mjs). If stalled: count rounds done, rerun with FIRST=<next round> RUNS=<left> appending; then §7 re-check per its protocol
2026-12-22 17:04 UTC: 7c30a56df: §7 re-check pre-registered (cap-arm.patch). Counted run rounds 1-8 in progress (rows/rows.jsonl, pushed as it lands). Next: when it ends, re-check: CAP=/tmp/kad/cap ARMS=N,N2,NS,K2S,K2C,WC CELLS=JUMP,SCROLL RUNS=8 FIRST=11 OUT=rows/recheck.jsonl; then summary.py, §6 results, verdict
2026-12-22 17:02 UTC: 7da6f9951: protocol amended and pushed before counting. Counted run started: RUNS=8 FIRST=1 OUT=lab/keep-ahead-depth/rows/rows.jsonl (README command); on resume, FIRST=<next round> appends
2026-12-22 16:53 UTC: Fixtures built (demo-series/dbts_b1-q8-g8 23.2 MB, not committed); smoke round 0 running (rows/smoke.jsonl). Next: check the smoke, amend page §4 if the rig changes, push, then counted RUNS=8 FIRST=1 to rows/rows.jsonl
2026-12-22 16:45 UTC: c767208e5: theory and protocol page, rig lab/keep-ahead-depth/run.mjs, stop-arm.patch pushed. Next: fixtures (lab/av1/fetch_data.sh dbts_b1; ingest/tools.sh; scripts/demo-series.sh demo-series dbts_b1), a smoke round, then the counted run per lab/keep-ahead-depth/README.md
2026-12-22 16:37 UTC: claimed. Next: the brief.

## Result
