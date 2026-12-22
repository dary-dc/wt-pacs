state: done
started: 2026-12-22 18:05 UTC
heartbeat: 2026-12-22 18:28 UTC
by: g48fBiQW
outputs: claude/window-held-cause, 31811238f, PR 655

## Resume

2026-12-22 18:26 UTC: Results pushed at a5b09458d (send-window-held.md §The cause · results, design.md T3). Next: gate (scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/WINDOW-HELD-CAUSE/gate.log), draft PR into claude/release-v0, line doc, ledger done.
2026-12-22 18:25 UTC: Rows done and pushed (cause-20M/100M-deep/5M-loss.jsonl, cause-summary.txt at b81cd4b3a). Next: Results section in send-window-held.md, design.md T3 line, line doc, PR into claude/release-v0.
2026-12-22 18:16 UTC: Rows running (bash scratchpad runall.sh: 20M exact, 100M-deep view, 5M-loss view, 3 rounds D/W, target/cause); each form's rows pushed as cause-<form>.jsonl when it ends. Then: python3 -I lab/transport-waste/cause_summary.py on them, Results section, line doc, PR.
2026-12-22 18:11 UTC: Cause section pre-registered at 89f3f8ca7 (claude/window-held-cause). Next: counted rows, 3 forms, target/cause build: TRACE=1 FRESH=1 FILL_ASKS=2 ROUNDS=3 ARMS=L-on,L-cwnd TRACED= LEVERS_BIN=target/cause/release/series-server RELAY=... OUT=lab/transport-waste/rows/cause-<form>.jsonl node lab/transport-waste/run.mjs
2026-12-22 18:07 UTC: Branch claude/window-held-cause pushed at ef631c40a (from claude/window-follows-cwnd). Next: build target/cause (lab-levers+telemetry), add per-frame trace to session.js/run.mjs, push the cause section of send-window-held.md, then run 3 forms x D/W x 3 rounds.
2026-12-22 18:05 UTC: claimed. Next: the brief.

## Result

Done. `claude/window-held-cause` 31811238f, draft PR 655 into `claude/release-v0`; `send-window-held.md` §The cause (pre-registered at 89f3f8ca7 before its first row) and its results; rows `lab/transport-waste/rows/cause-*.jsonl`, `cause-summary.txt`.
Measured, 3 rounds a cell, D/W interleaved, the lab build with telemetry; all three failures reproduced:
- 100M-deep view memory: option (1), no ceiling: W's cwnd peaked 12.1 MB in the visits that saved nothing (7.8 in the one that saved).
- 5M-loss view fill (+3 s): neither option. W put 1.78 MB more non-lost bytes on the wire, which is 3.2 s at the link's rate. These are frames the server writes twice: D wrote more of them (22 against 5–7) but sent fewer. The same count explains W's 2.6 s faster fill on 20M exact. That waste is already in SENT-BYTES-FIX's brief, so no new row.
- 20M exact far ask (2.88 against 1.68 s): (1) refuted by its pre-registered test (W's queue + admit within D's range; cwnd flat, so no re-set held it). Fill bytes share the link with the ask (1.5–3 MB more delivered during W's wait). Not attributed further.
Verdict: a bounded, finer-grained cwnd window is not worth a rerun until the frames written twice are gone. The memory stays at quinn's default; nothing in server/ changed.
Gate: `--quick` stops at prerequisites (no wasm-pack here, not installed). CI's gate does not run on PRs into claude/release-v0. Lab JS/Python pass node --check and the comment budget.
Limits: synthetic series, Python relay, 4-core container, segments ±0.1 s alignment; the stop-cancels-the-second-copy reading is theory. No owner decision is asked.
