state: blocked
started: 2026-12-31 18:58 UTC
heartbeat: 2026-12-31 19:03 UTC
by: J3DCxo4G
outputs: claude/work-ledger docs/queue/LIST-LIMIT-AND-CONTROLLER-FIX-REVIEW/findings.md (7149ad9a24), coordination 9c11864db1; no PR

## Plan

Blind (§Reviews): this session wrote neither LIST-LIMIT-AND-CONTROLLER nor its fix.
(1) Diff page.md from the reviewed revision (d3e525f598) to the fix's tip: every change traced to B1 or m1–m5, nothing else moved.
(2) B1 and m1–m5 each read closed against the page, the sources (quinn-proto 0.11.19) and the trace.
(3) The trace rows recomputed: run.sh with WSIM_MODES=1 from the committed files on a fresh crate; modes.tsv and modes.txt compared byte for byte; the 416 rows unchanged.
(4) The held-Startup run (slow-deep-two 2 MiB s1) and the R/k derivation checked against modes.tsv; the queue file's edits (BBR-HELD-STARTUP-FIX premise, BBR-BANDWIDTH-SAMPLE-FIX) read for consistency with the page.
Ends "holds" or blocked for the owner; findings to docs/queue/LIST-LIMIT-AND-CONTROLLER-FIX-REVIEW/findings.md on the ledger. Not merged.

## Resume

2026-12-31 19:03 UTC: findings pushed (F1 blocks holds). Next: ledger.py done --state blocked
2026-12-31 19:00 UTC: trace rerun: modes.tsv, modes.txt and all 406 committed rows reproduce byte for byte (scratch). Next: claims on page vs modes.txt/tsvs, findings.md
2026-12-31 18:59 UTC: plan pushed. Next: diff page.md d3e525f598..tip, then run.sh WSIM_MODES=1 rerun
2026-12-31 18:58 UTC: claimed. Next: the brief.

## Result

Blocked for the owner: one finding (F1) keeps this from "holds"; wording only, the proposal (W fixed at 4 MiB) unmoved. Findings: `docs/queue/LIST-LIMIT-AND-CONTROLLER-FIX-REVIEW/findings.md`.
Holds (model, recomputed): `run.sh` with `WSIM_MODES=1` on a fresh quinn-proto 0.11.19 reproduces `modes.tsv` (208 rows) and `modes.txt` byte for byte; the 416 rows are the same with the trace and without; all 406 committed rows are among them.
Holds (model, read): held Startup is shown on 1 of 80 BBR session-runs (slow-deep-two, 2 MiB, s1); W first holds every other run in ProbeBw or Drain. quinn's per-packet ack-rate sample is read as the page quotes it; R ÷ 2 on all eight links; ack height 62.7 MB at c725 against 64 MB derived. m1–m5 closed; nothing else moved.
F1 (model): the fix says W is the only working limit on quinn's BBR "on all eight links". Its own rows show W never binding on slow-shallow and mid-short at every W, or on slow-deep at 4 MiB and 10 MB, or on mid-deep at 10 MB (app_limited 0.00, the same rows without W). There losses of 11 to 50 % bind, and the window is 0.19 to 3.9 MB, below W. The reviewed page had that qualification and the fix dropped it. Replacement lines are in the findings.
Minors: two off-by-two line cites (`connection/mod.rs:1527`, `:1618`); "R/10 thinned" in the fix's Result holds only at c725.
Fixtures: the page's §0 model (a pretend link and receiver, MTU 1 200, the crate as published, no Chromium timing, no phone); no time here is a reader's.
For the owner: the correction is right about the main fault, and it reproduces. One sentence goes too far. On links with a small network queue, BBR overflows that queue by itself and W never comes into play. Deciding: accept the proposed wording for the page.
