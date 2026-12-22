state: done
started: 2026-12-22 17:45 UTC
heartbeat: 2026-12-22 17:48 UTC
by: ZkHVsvPN
outputs: docs/queue/PAINT-REUSE-FIX-REVIEW/review.md on claude/work-ledger; verdict ready to merge claude/paint-reuse a32dd6c38 (PR 645)

## Plan

Decided: whether `claude/paint-reuse` (PR 645, a32dd6c38) is ready to merge into `claude/release-v0`. Checked by, each
by this session, which wrote none of it: (1) the diff read against the PAINT-REUSE-FIX brief: nothing outside the paint
module, its checks, its evidence and its line doc; (2) check.mjs, voi.test.mjs, settle-check.mjs rerun; (3) the three
mutants redone (key without bits, key without sign, kept texture not bound) and each watched to fail, plus one of my own
(size change not re-allocating); (4) the counts recomputed from rows-count.jsonl and the timing medians from
rows-quiet.jsonl; (5) the simpler form looked for; (6) the branch merged with today's release-v0 tip and the checks rerun.
Ends "ready to merge: branch, commit" or fix rows appended to the queue file.

## Resume

2026-12-22 17:47 UTC: checks rerun green at a32dd6c38 (voi 15/15, settle, check --zoom1); 3 mutants caught; own mutant 'size by width only' NOT caught; timing medians and counts recomputed, equal; next: merge onto release-v0 tip, rerun, result
2026-12-22 17:45 UTC: claimed. Next: the brief.

## Result

Ready to merge: claude/paint-reuse, a32dd6c38 (PR 645, into claude/release-v0; merges cleanly at 524e57ed0). Blind review, no fix rows. Page: docs/queue/PAINT-REUSE-FIX-REVIEW/review.md.
Diff: product code changed only in client/paint; the table's key holds everything windowTable and tableShape read (checked against voi.js).
Rerun (SwiftShader, one cloud container): voi.test 15/15, settle-check and check.mjs --zoom1 green, at a32dd6c38 and on its merge with release-v0.
Mutants redone: the key without bits, without sign, the kept texture not bound: each caught. My own: the texture kept whenever any frame came before was caught (48 cells). The size test by width only was NOT caught: no probe paints two frames of one width and different heights. The code is right as read; this is a test gap only.
Recomputed from the rows, equal to the page: 1 table, 3 createTexture, 42 uploads a session (3 sessions; count.mjs not rerun). Switch time 1.30 → 0.89 ms and 24.26 → 7.47 ms, medians over 15 rounds; after is faster in every round. The protocol commit precedes the rows.
Not run: the full gate. It stops at its prerequisite here because wasm-pack is absent, and CI's gate does not trigger on claude/paint-reuse.
Nits: cached.table is checked in two places. The evidence page cites a ledger row page by its row name, which CLAUDE.md §Names keeps out of docs/.
In plain words: the change does what it says. The painter keeps its GPU textures and brightness table between slices, the tests catch the bugs it guards against, and the numbers recompute. One gap is left: a slice with the same width and a different height is not tested. It can merge.
