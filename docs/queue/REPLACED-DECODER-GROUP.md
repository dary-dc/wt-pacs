state: started
started: 2026-12-22 18:26 UTC
heartbeat: 2026-12-22 19:00 UTC
by: mu4iq2SF
outputs: claude/replaced-decoder-group

## Resume

2026-12-22 19:00 UTC: 2026-12-22 19:00 UTC: 4babed31c pushed: rig pins, late-ack fix (isReference), docs. Dispatch rig looping 8 runs by hand to check the flake is gone (/tmp/claude-0/loop3.out). Next: mutants of the late-ack test, line doc client.md, draft PR into claude/release-v0, ledger done.
2026-12-22 18:53 UTC: 2026-12-22 18:53 UTC: fix 5cbf0af98 pushed. Local gate stops at prerequisites (no client/transport/wasm/pkg; wasm-pack not installed, not installed per procedure): ran node tests + dispatch rig by hand. Rig pins updated (dispatch-rig.ts: re-asks answered, frame 0 twice); one flaky zeros check under investigation; docs edited (adr-unit §3, design.md rule, hidden-page-decode, av1 README, payload-format, frame-groups, phone-rows). Next: settle the flake, commit rig+docs, line doc, PR.
2026-12-22 18:35 UTC: 2026-12-22 18:35 UTC: fix and tests pushed (5cbf0af98); downloader.test green; 7 mutants killed. Next: gate (browser) incl. contract rig dispatch-rig.ts:1158 pin, docs (hidden-page-decode.md §3, av1 README, client design), line doc, draft PR into claude/release-v0.
2026-12-22 18:30 UTC: 2026-12-22 18:30 UTC: branch claude/replaced-decoder-group at release-v0 524e57ed0. Plan: a decode failing mid-group replaces its decoder (replace), and again() re-asks the group's earlier frames from the keyframe, once a group; tests (i) crash after frame 0 acked, (ii) a mid-group failure, plus no-loop. Next: tests in downloader.test.mjs, then fix.
2026-12-22 18:26 UTC: claimed. Next: the brief.

## Result
