state: done
started: 2026-12-22 22:04 UTC
heartbeat: 2026-12-23 01:21 UTC
by: BiA9UnZo
outputs: claude/exact-pauses-fill c79063c68, PR 694

## Resume

2026-12-23 01:18 UTC: 01:18: results and line doc pushed (c79063c68); gate running (check_links red on release-v0 too, skipped in a scratch copy and named); next: draft PR into claude/release-v0, done
2026-12-23 00:59 UTC: 00:58: run done (1120 visits, 0 miss), results at 2fe17ca5b; next: gate, draft PR into claude/release-v0, done
2026-12-23 00:53 UTC: 00:53 UTC: 1078 counted visits pushed of 1120; run continues; next: results once it ends
2026-12-23 00:24 UTC: 00:24 UTC: 857 counted visits pushed of 1120; run continues; next: results once it ends
2026-12-22 23:54 UTC: 23:54 UTC: 632 counted visits pushed of 1120; run continues; next: results once it ends
2026-12-22 23:25 UTC: 23:25 UTC: 408 counted visits pushed of 1120; run continues; next: results once it ends
2026-12-22 22:57 UTC: 22:56 UTC: 189 counted visits pushed (round 1 of 10, ~15 min a round, end ~01:15); run continues in background; next: commit rows each wait, then summary.py, REF=P, results
2026-12-22 22:31 UTC: counted run restarted 22:30 UTC (the first start hit a pilot still holding the ports; no counted row lost); tree /tmp/claude-0/ep-tree = 684b8fc87 + log.patch, lab-levers build; rows lab/exact-pauses/rows-1222.jsonl; next: commit rows every 30 min, then summary.py and REF=P, results in the page. Stalled: the committed rows count; resume FIRST=<next round> in a tree built as lab/exact-pauses/README.md says
2026-12-22 22:28 UTC: page pushed at 4217b6dac before the run; counted run started 22:28 from tree /tmp/claude-0/ep-tree (684b8fc87 + log.patch, lab-levers build), rows to lab/exact-pauses/rows-1222.jsonl, log run-1222.log; ~4 h; next: commit rows every ~30 min, then summary.py, REF=P, results into the page. If stalled: the rows on the branch are counted, resume with FIRST=<next round> in a fresh tree built the same way
2026-12-22 22:23 UTC: 23:05 rig at 684b8fc87 (lab/exact-pauses/run.mjs; lab tree /tmp/claude-0/ep-tree with log.patch, lab-levers build); smoke round on DEEP18 running; next: the page (docs/client/evidence/exact-frame-behind-the-fill.md) pushed, then the counted run RUNS=10 all forms
2026-12-22 22:11 UTC: 22:50 client arms built at 0d8a2bac0 (lab key pause: fill=P, keep=P', stop=P+R; tests mutated); demo-series dbts_b1 coded; next: lab/exact-pauses rig (B = lossy server on 4435 with --send-window-follows-cwnd, lab-levers build + log.patch in a worktree), page pushed before the run
2026-12-22 22:04 UTC: taken 22:05; claude/exact-pauses-fill from release-v0 524e57ed0; next: tools check, build P/P'/B/R, the page
2026-12-22 22:04 UTC: claimed. Next: the brief.

## Result

Ran exact-behind-fill §5 as written: page `docs/client/evidence/exact-frame-behind-the-fill.md` pushed at `4217b6dac` before the run; predictions `ecc286040`.
Built (lab key `pause`: fill = P, keep = P′, stop = P with R; B is the view server's `--send-window-follows-cwnd`), tests mutated; `claude/exact-pauses-fill` `c79063c68`, draft PR 694 into `claude/release-v0`.
Measured: 1 120 visits, 10 rounds, Williams order, 0 miss, 0 void; `dbts_b1-q8-g8`, one 4-vCPU container, headless Chromium, software decode, the relay (LOSS, DEEP18, LTE, CLEAN); no phone, no host cell.
P not adopted: press tie on LOSS, DEEP18, LTE (nearby). B and R not adopted by the rule (additions to an adopted P only).
P with R: press −1 321 ms [−1 442, −1 241] LOSS, −827 [−1 364, −474] DEEP18, LTE tie; J1 faster; first picture flagged +8 and +19 ms in two cells it cannot touch (6 of 92 flags, ~4.6 by chance); refill +0.65-0.72 s; 4.2-4.6 MB sent twice.
P with B gains −1.13 s LOSS, −0.56 s DEEP18 but slows J1 (+0.41 s DEEP18); B alone slows jumps +0.21 to +0.64 s. P′ ties P.
Predictions refuted: J1 tie, first picture tie, P's bytes twice 0 (1.6-2.3 MB on DEEP18, from the resume as built), P tie under wider once the keep part runs.
Gate --quick green with check_links skipped (3 links, red on claude/release-v0 too).
No fix row: §5's rule leaves P with R to the owner, and B is a lab flag that stays out.
Owner: adopt P with R (the lossless picture 0.8-1.3 s sooner on lossy and deep-buffered links, jumps faster, +0.7 s refill, ~4.5 MB twice a press), or keep the release.
