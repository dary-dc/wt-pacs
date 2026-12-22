state: done
started: 2026-12-22 18:26 UTC
heartbeat: 2026-12-22 19:09 UTC
by: mu4iq2SF
outputs: claude/replaced-decoder-group 574f52385, PR 659 (draft into claude/release-v0)

## Resume

2026-12-22 19:00 UTC: 2026-12-22 19:00 UTC: 4babed31c pushed: rig pins, late-ack fix (isReference), docs. Dispatch rig looping 8 runs by hand to check the flake is gone (/tmp/claude-0/loop3.out). Next: mutants of the late-ack test, line doc client.md, draft PR into claude/release-v0, ledger done.
2026-12-22 18:53 UTC: 2026-12-22 18:53 UTC: fix 5cbf0af98 pushed. Local gate stops at prerequisites (no client/transport/wasm/pkg; wasm-pack not installed, not installed per procedure): ran node tests + dispatch rig by hand. Rig pins updated (dispatch-rig.ts: re-asks answered, frame 0 twice); one flaky zeros check under investigation; docs edited (adr-unit §3, design.md rule, hidden-page-decode, av1 README, payload-format, frame-groups, phone-rows). Next: settle the flake, commit rig+docs, line doc, PR.
2026-12-22 18:35 UTC: 2026-12-22 18:35 UTC: fix and tests pushed (5cbf0af98); downloader.test green; 7 mutants killed. Next: gate (browser) incl. contract rig dispatch-rig.ts:1158 pin, docs (hidden-page-decode.md §3, av1 README, client design), line doc, draft PR into claude/release-v0.
2026-12-22 18:30 UTC: 2026-12-22 18:30 UTC: branch claude/replaced-decoder-group at release-v0 524e57ed0. Plan: a decode failing mid-group replaces its decoder (replace), and again() re-asks the group's earlier frames from the keyframe, once a group; tests (i) crash after frame 0 acked, (ii) a mid-group failure, plus no-loop. Next: tests in downloader.test.mjs, then fix.
2026-12-22 18:26 UTC: claimed. Next: the brief.

## Result

Done. PR 659 (draft into `claude/release-v0`), `claude/replaced-decoder-group` at 574f52385 (fix 5cbf0af98, rig, late-ack fix and docs 4babed31c, line doc 574f52385).
What changed: `again()` gives the new decoder the group's earlier frames from the keyframe (copy, cache, else the wire). A decode failing mid-group, as a stall's flush leaves it, replaces its decoder through the same path, once a group (`regrouped`). A second failure fails by name, so nothing loops.
Found on the way, also fixed: a page's ack arriving after the decoder was lost forgot a frame its group still needed (`isReference`). The rig hit it in 2 of 8 runs. Since the fix, 7 of 7 clean runs (8 started; one was cut short by a stale server).
Tests: (i) `aGroupLostWithItsDecoderIsDecodedAgain`, (ii) `aGroupBrokenMidwayIsDecodedAgainOnce` with its no-loop half, `aLateAckKeepsTheGroupsReference`, and a test 3 sub-case. Each fails on 524e57ed0. 8 mutants, all killed.
Changed expectations, named in the PR for the owner: the dispatch rig's group pins (3..7 still fail, after one re-decode; frame 0 now twice), downloader tests 3 and K8 (fail → decoded again once), and the page receiving a group's earlier frames twice (the store keeps the first).
Fixtures: node stand-in decoders; the dispatch rig in headless Chromium with the G8 AV1 set, ts client only. Limits: the stall is stood in for by its effect, not run under `cpu_throttle.mjs`; nothing was run on a phone; a CPU that stalls on the same frame again still loses the group's rest (derived).
Not run: `scripts/gate.sh` stops at its prerequisites here (no `client/transport/wasm/pkg`, no wasm-pack, nothing installed), so the -wasm rigs and the openjph checks did not run. CI's gate does not run on this branch. The review's merged-tree gate is owed.
For the owner, in plain words: when a phone's decoder died or stalled partway through a group of AV1 frames, the rest of that group stayed blank for the whole visit. Now the viewer quietly decodes that group again from its first frame, once. If it fails a second time, the frames are marked failed as before. Your call: accept the rig's new expectation (the group retried once) in place of "fail the rest at once".
