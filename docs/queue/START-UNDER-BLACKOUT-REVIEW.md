state: done
started: 2026-12-22 23:02 UTC
heartbeat: 2026-12-22 23:21 UTC
by: Ebgo6QB7
outputs: docs/queue/START-UNDER-BLACKOUT-REVIEW/findings.md; reviewed claude/start-under-blackout b8436ca0f, PR #681; FIRST-DIAL-CLOSED-CLAUSE appended

## Plan

Decided: a blind review of PR #681 (`claude/start-under-blackout`, b8436ca0f) against its brief and plan; no merge (row: not merged).
1. Diff against its base `524e57ed0`: list every file; flag any change outside the start path (client `firstDial`, the rig, the page, ARCHITECTURE.md's rule).
2. Clause rerun: the downloader test `aFailedFirstDialIsTriedAsARedialIs` passes on the tip, fails with the fix reverted (the parent's `firstDial`), and fails on the one-try-too-many mutant and one more of my own.
3. Reproduction rerun: `dark-start` cell, release (524e57ed0) vs the fix, interleaved, a few rounds in this container; rows compared with the page's.
4. The page: protocol commit d37c621ef before the first counted row; counts recomputed from the raw rows; claims inside the fixtures.
5. Simpler form looked for. Ends "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-22 23:08 UTC: 23:16 mutants: parent, one-too-many, one-too-few caught; no-closed mutant (drop 'closed ||' in firstDial) survives 756/756: the close guard is untested (minor). Running: cargo build --release series-server, then PAST='release=524e57ed0' VARIANTS=release,built cells.sh dark-start 5.
2026-12-22 23:07 UTC: 23:10 clause rerun on b8436ca0f: dispatch ts 756/756; parent firstDial, one-too-many, one-too-few mutants each caught. Next: no-closed mutant, then dark-start reproduction (lab/session-survival/cells.sh dark-start, release vs fix), page recount.
2026-12-22 23:02 UTC: claimed. Next: the brief.

## Result

Done, blind, no blocker. ready to merge: claude/start-under-blackout, b8436ca0f (PR #681, draft into claude/release-v0, base 524e57ed0 still its tip). Not merged.
Clause rerun: dispatch rig over TS 756/756; the parent's firstDial, one dial too many and one too few each caught; downloader rig 52/52, node tests, type-check, comment budget green.
Reproduction rerun, dark-start 5 rounds interleaved: release (524e57ed0) failed to start 5 of 5 "Opening handshake failed."; the fix started 5 of 5, 2 dials, 80/80. Matches the page's 7/7. The page's counts recomputed from its rows: all as written; protocol d37c621ef precedes the first counted rows and is unchanged.
Fixtures: loopback, link_impair.py drop mode, headless Chromium, one 4-core container; behaviour and order only.
m1: the new `closed ||` guard survives its mutant (no clause sees it): FIRST-DIAL-CLOSED-CLAUSE and its review appended. m2: merging with #668 conflicts in cells.sh and the transport line doc (the second merge resolves). m3: the refusal cost is derived, labelled so.
Not run: the full gate (no wasm-pack here; CI gates only claude/release-* pushes): owed on the merge's tree. The line doc is the author's branch's, not pushed by this review.
Findings and rows: docs/queue/START-UNDER-BLACKOUT-REVIEW/.
For the owner: the fix does what it says. A viewer opened while the network is silent for a few seconds used to give up; with the fix it retried and loaded in every trial here, as the author found. One small safety check in the change (stop retrying once the viewer is closed) has no test yet; a row to add one is queued. Merging is yours.
