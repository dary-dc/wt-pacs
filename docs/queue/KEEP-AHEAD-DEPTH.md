state: done
started: 2026-12-22 16:37 UTC
heartbeat: 2026-12-22 18:38 UTC
by: VUuvbdkU
outputs: claude/keep-ahead-depth 155ce6e33, PR 656 (draft, into claude/release-v0); fix rows c54e27d6a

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

Outcome Z, provisional: K = 0 (nearby) stays the default; draft PR 656 into claude/release-v0 (claude/keep-ahead-depth 155ce6e33), no product change.
Page docs/client/evidence/keep-ahead-depth.md: theory table (§2), protocol pushed before counting (7da6f9951; re-check §7 at 7c30a56df), rows lab/keep-ahead-depth/rows/ (240 + 96 visits, 3 void).
Measured: every K (wider 10 s, with and without the JUMP-WAIT stop; 2 s with it; 2 s with a capped stop) removes 0.35-1.3 s on a scroll past the memory window, a 1.7/3 s silence and a return; no extra byte where the reader sees the whole series, 1-4.5 MB where not.
Each costs a far jump while keeping ~80 ms in the jump's fast mode (W 674 vs N 590 ms), past the 50 ms rule; K2C passes by the re-check's median only through fewer slow-mode visits.
Refuted: D hides a silence (at G 8, W 15 only 6 frames are held ahead); the return ties (K arms 0.33 s sooner, not diagnosed).
Found: the jump is bimodal in every arm (0.6 vs 1.1-1.9 s); the PR 632 stop raises the slow-mode share on the viewer (29/48 vs 15/40, p 0.03) and spares the whole keep order under K > 0.
Actions: JUMP-SLOW-MODE and STOP-KEEP-REACH with their reviews appended (c54e27d6a).
Fixtures and limits: dbts_b1-q8-g8 only (50 fr, W 15, 23.2 MB); relay 20 Mbit/s, 40 ms, no loss; 4-vCPU container, browsers on 3 cores, software decode (SCROLL partly decode-bound), headless Chromium, TS client; no phone.
Gate: --quick stops at the WASM client prerequisite; comment budget and links by hand ok (3 unresolved on the base).
Owner, in plain words: downloading a little ahead makes scrolling and short drops about a second smoother, at about a tenth of a second on a far jump made while it downloads; the pre-set rule says no, so nearby stays. If you prefer that trade, choose wider (up to 4.5 MB more on a volume like this).
