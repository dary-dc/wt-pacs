state: done
started: 2026-12-25 05:34 UTC
heartbeat: 2026-12-25 07:29 UTC
by: 53B8mSnf
outputs: claude/ask-depth-below-four 1883b4de6, PR 874; claude/ask-depth-below-four-metrics da8d4410e

## Resume

2026-12-25 07:26 UTC: counted rows all in (rig 5905eb1c2 big, small DOWN next commit); verdict floor 2 by the rule; next: results on the evidence page, ADR/ARCHITECTURE line, WANTED-LIST correction, line doc, gate, draft PR
2026-12-25 07:18 UTC: 91 of 96 counted visits pushed (rig ddf086edb); code b88c9d6ea (floor 2 candidate, test, mutant done); next: summary, verdict on §The floor, small DOWN once, WANTED-LIST correction, line doc, gate, PR
2026-12-25 06:50 UTC: counted run in progress, rows pushed in part (rig claude/ask-depth-below-four-metrics, rows/ask-floor.jsonl); resume: FIRST=<next round> RUNS=<left>, same env
2026-12-25 06:22 UTC: counted run in progress, rows pushed in part (rig claude/ask-depth-below-four-metrics, rows/ask-floor.jsonl); resume: FIRST=<next round> RUNS=<left>, same env
2026-12-25 06:03 UTC: counted run in progress, rows pushed in part (rig claude/ask-depth-below-four-metrics, rows/ask-floor.jsonl); resume: FIRST=<next round> RUNS=<left>, same env
2026-12-25 05:56 UTC: counted run in progress, 16 of 96 visits pushed (rig claude/ask-depth-below-four-metrics, rows/ask-floor.jsonl); resume: FIRST=<next round> RUNS=<left> with the env of the run line below
2026-12-25 05:46 UTC: counted run in progress (rig b07970606, rows pushed in part to claude/ask-depth-below-four-metrics lab/want-message/rows/ask-floor.jsonl); if stalled: resume with FIRST=<next round> RUNS=<left>, same env as the line below
2026-12-25 05:39 UTC: pre-registered b2ea2007e on claude/ask-depth-below-four; counted run started (rig b07970606): cd /home/user/rig; BASE=$PWD DIR=/tmp/claude-0/wm ARMS=F4,F2,F1 CELLS=JUMP,RETURN,SCROLL,SCROLL-JUMP LINKS=r40,r150 RUNS=4 OUT=lab/want-message/rows/ask-floor.jsonl node lab/want-message/run.mjs; rows pushed to the rig branch as they land; resume with FIRST=<next round>
2026-12-25 05:36 UTC: rig claude/ask-depth-below-four-metrics b07970606 (askFloor lab key, arms F4,F2,F1); next: pre-register §The floor on claude/ask-depth-below-four's ask-depth-by-link.md, smoke one visit, then the counted run (BASE=/home/user/rig ARMS=F4,F2,F1 CELLS=JUMP,RETURN,SCROLL,SCROLL-JUMP LINKS=r40,r150 RUNS=4)
2026-12-25 05:34 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25: the floor is 2 by the pre-registered rule. `claude/ask-depth-below-four` 1883b4de6, draft PR 874 into `claude/ask-depth-by-link`; rig `claude/ask-depth-below-four-metrics` da8d4410e (lab key `askFloor`, rows `ask-floor.jsonl`, `ask-floor-small.jsonl`).
Change: `ASK_FLOOR = 2` in `askDepth()`, one constant, no flag; 4 until 4 gaps and a head are timed. Test `bigFramesTimedTakeTheFloor` (2 MB, 150 ms): the 4 restored fails it and the coarse-clock test; every downloader test passes.
Pre-registered at b2ea2007e before the first counted row. 96 visits, F4/F2/F1 interleaved, 4 rounds, r40 and r150, JUMP, RETURN, SCROLL, SCROLL-JUMP; none failed or VOID (measured).
F2 against F4: SCROLL-JUMP 0.624 (r40), 0.857 (r150; no visit overlap, margin to the 0.90 bar 0.04); x taken 1.093 against 1.170; r150 SCROLL sum 1.087 (every visit slower) with its slowest step 1 758 against 3 151 ms; r40 JUMP 0.414 (bimodal on every arm).
F1 ruled out: r40 SCROLL-JUMP x taken 1.266 against 1.170 on all 4 visits; r40 JUMP 1.113. 50 kB r150 DOWN once: depth 8 on F2, as before.
Refuted predictions are stated on the page: r40 JUMP did not tie, and r150 SCROLL-JUMP gained less than the derived 0.45–0.65.
WANTED-LIST-IN-PRODUCT's Result corrected in place (B1, m3), ledger cce1c408a.
Fixtures: 16×16 HTJ2K stand-ins at dbts_b1's 2.08–2.20 MB and 50 kB, links shaped by the relay at 20 Mbit/s with a 170-packet queue (it overruns on r150 for every arm), headless Chromium on a 4-core container. Times are between arms only, never a phone's.
No fix row: r150's scroll sum costs 8.7 %, inside the pre-registered 1.10 bound. That trade (the sum against a halved slowest step) is the review's to weigh. The r40 JUMP mechanism is not explained, and it does not move the choice.
Gate: scripts/gate.sh stops at prerequisites here because wasm-pack is missing (not installed). Its steps were run by hand and passed: docs/queue/ASK-DEPTH-BELOW-FOUR/gate.log. CI did not run.
For the owner: on large images the viewer now asks for 2 images at a time instead of 4, once it has timed the connection. A jump after scrolling then waits about 40 % less on a fast connection and 14 % less on a slow one, and the server sends fewer unneeded bytes. On the slow connection a full scroll takes about 9 % longer in total, but its worst pause is halved. Asking for 1 at a time was worse: it sent more unneeded bytes. Small images are unchanged.
