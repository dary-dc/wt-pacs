state: done
started: 2026-12-26 01:28 UTC
heartbeat: 2026-12-26 01:33 UTC
by: tm5J35vF
outputs: findings docs/queue/ORDER-CLAIMS-CHECK-REVIEW/findings.md at 7d0ad3317; fix rows appended; no merge

## Plan

Decided: whether ORDER-CLAIMS-CHECK's four answers hold against the code at `claude/release-v0` and do not sell short the owner's design as stated (newest ask first, drop unwritten, lower written). Blind: this session wrote none of it.
1. Read the page, `docs/transport/evidence/ask-order.md`, `lab/ask-order/`, `client/transport/ask-order.test.mjs` (PR 936) and PR 937's diff.
2. Rerun the tests and the trace; redo the four mutants; add one of my own on the server-rule model.
3. Check each claim against the code read myself (controller.js, downloader.js serveWant, planner.rs, pipeline.rs, link.rs, frame_store.rs).
4. Advocate: is the owner's rule modelled at its best (does "starve" and "never asked again" follow from the rule, or from the model's choices: one ask on the wire, D_min 4, a tick with no round trip)? Is the smallest repair the smallest?
5. Nothing outside the brief changed; simpler form looked for; gate (or say why not).
6. Findings and verdict at `docs/queue/ORDER-CLAIMS-CHECK-REVIEW/findings.md`; fix rows if blockers; "ready to merge: branch, commit".

## Resume

2026-12-26 01:31 UTC: 01:55 reran tests (pass), trace rows identical, 4 mutants + 2 mine killed; found B1 (jump from rest: newest 24 ticks vs 1). Next: gate --quick on PR 936 merged onto release-v0, findings.md, fix rows, done.
2026-12-26 01:29 UTC: 01:35 claimed, plan pushed. Next: read PR 936/937, rerun tests and trace, mutants, claims against code.
2026-12-26 01:28 UTC: claimed. Next: the brief.

## Result

Blind review of ORDER-CLAIMS-CHECK (page 201570440; PR 936 `claude/order-claims-check` 18e141cd9; PR 937 `claude/order-claims-write-ahead` f7602318a), as an advocate for the owner's rule. Findings: `docs/queue/ORDER-CLAIMS-CHECK-REVIEW/findings.md`.
Fixtures as the check's: one 120-frame series, window 24, D_min 4, a tick one frame, no round trip; behaviour and order only, nothing timed.
Rerun: the test passes, the twelve trace rows are identical, the check's 3 mutants and 2 of mine are killed. Claims (1), (3), (4) hold against the code; PR 937 is right.
B1 (blocker): the only jump tried had four asks still owed. From rest the page sends four asks at once and newest-first serves them backwards; each landing's new ask overtakes the head again: frame 90 waits 24 ticks against 1 (ships, named, list), measured on the same trace with 40 still ticks. "Jump 2 against 5" and "the same gains" hold only with asks owed. The verdict stands and is stronger: the want's number (or the list) is needed for the jump too.
m1: named/list wait up to 7 ticks at passed fast-scroll stops (newest 1). m2: drawn examples do not match the trace. m3: the existing `frame_error` refusal withholds the frame for the session; treating "superseded" as lost is a repair to weigh (theory).
Advocate's note: sending each batch farthest first (one line) fixes the jump from rest under newest-first but not the starving; the named repair stays the smallest.
Fix rows appended: ORDER-CLAIMS-CHECK-FIX, ORDER-CLAIMS-CHECK-FIX-REVIEW. Not ready to merge. Gate: --quick stops at prerequisites (no wasm-pack); the comment budget, node tests and line-doc size pass on the merged tree; CI did not run. Line doc is the fix row's (the branch is not this session's).
Owner: LIST-PROPOSAL should cite the fix's table, not the check's §2 jump column.
