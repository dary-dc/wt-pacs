state: done
started: 2026-12-27 20:27 UTC
heartbeat: 2026-12-27 20:33 UTC
by: wMD1sXAB
outputs: findings docs/queue/SAFARI-PAINT-THREE-WAYS-REVIEW/findings.md at f515339423; reviewed claude/safari-paint-three-ways 5d29092fb, PR 1071; fix rows SAFARI-PAINT-THREE-WAYS-FIX(-REVIEW)

## Plan

Decided: whether SAFARI-PAINT-THREE-WAYS at 5d29092fb (PR 1071, `claude/safari-paint-three-ways`) is ready to merge or needs fix rows.
Review fixed at 5d29092fb; later commits on the branch (SAFARI-PAGE-BITMAP-NULL's) are not this review's.
1. The arms are what they are named: read the diff (paint-worker.js WAYS, view.js, ?paint= lever) against the brief's three ways.
2. The source lines opened: check the WebKit lines §2 cites at d953bbedb (one sink, commitToPlaceholderCanvas, FlushContextSync).
3. Each mutant voids its arm: redo the paint check's mutants per way, here (SwiftShader), and see each fail.
4. Measurement: protocol pushed (78a4a7971) before the counted run 52155497485; rows match the page; numbers recomputed from the rows; claims inside the fixtures.
5. Nothing outside the brief changed; simpler form looked for; gate/CI state read.
Ends "ready to merge: branch, commit" or fix rows appended (fix + its review) to the queue file.

## Resume

2026-12-27 20:32 UTC: 2026-12-27 20:32 UTC: mutants as written match the parent's (same uncaught set, pre-existing); protocol 78a4a7971 before counted run 52155497485; both summaries recomputed equal; finding: Safari macos-15's 7th step waits ~4.05 s on both bitmap ways, 12 of 12 rounds in two runs, not reported; personal paths, comment budget, links (3 pre-existing) ok at 5d29092fb. Next: scope check of the diff, findings, fix rows
2026-12-27 20:29 UTC: 2026-12-27 20:29 UTC: paint check at 5d29092fb passes (3 ways x DPR 1,2, SwiftShader); per-arm mutants (scratch, not pushed): each voids its own arm only, 3 of 3. Next: check.mjs mutants as written, then viewer check --paint, then the measurement (protocol before run, rows recomputed)
2026-12-27 20:28 UTC: 2026-12-27 20:28 UTC: plan pushed; §1 arms read against the diff (e208489b60) and §2's WebKit lines reopened at d953bbedb, as quoted; noted: two WebKit lines that yield a null bitmap (OffscreenCanvas.cpp:286-287 empty size; SerializedScriptValue.cpp:3482-3487 failed detach -> jsNull). Next: paint check + mutants per way at 5d29092fb in a scratch worktree
2026-12-27 20:27 UTC: claimed. Next: the brief.

## Result

Done, one blocker: fix rows appended, not ready to merge. Reviewed `claude/safari-paint-three-ways` at `5d29092fb` (PR 1071), blind; findings in `docs/queue/SAFARI-PAINT-THREE-WAYS-REVIEW/findings.md`.
Arms checked against the code: each one is the way it is named. The WebKit lines §2 cites at `d953bbedb` were reopened and read as quoted (about 15 of its 30 files). Paint check exact on all three ways. One mutant per arm voids its own arm and no other, 3 of 3 (SwiftShader). The as-written mutants are the parent's uncaught set (that predates this work).
Measurement: the protocol `78a4a7971` was pushed before counted run 52155497485. Both summaries were recomputed from the rows and came out equal. §5's table matches them except m1.
B1: in Safari on `macos-15`, step 7 of every round waits 4.03–4.08 s on both bitmap ways (12 of 12 rounds, two runs). The result says only "longest 4.06 s", and §8 tells the owner 796's way "never froze". Appended: SAFARI-PAINT-THREE-WAYS-FIX (correct §5/§7/§8, find the cause) and its review, after SAFARI-PAGE-BITMAP-NULL.
m2 for SAFARI-PAGE-BITMAP-NULL (theory): WebKit returns a null bitmap with no error when the bitmap's detach fails (`SerializedScriptValue.cpp:3482-3487`), or when the worker's canvas has an empty size.
Gate: CI never finished a gate on this commit. Rerun here, all pass: personal paths, comment budget, line-doc sizes, unset settings. Links: 3 unresolved, the same as release-v0. Nothing else was run (no wasm-pack). The line doc on the reviewed branch is unchanged: a push there would replace SAFARI-PAGE-BITMAP-NULL's workflow run.
For the owner: the three ways are built as named, and the reading and the numbers hold up. But PR 796's way is not freeze-free in Safari on one of the two Macs: the last step waits about 4 seconds every time. Decide on 796 after the fix row says why.
