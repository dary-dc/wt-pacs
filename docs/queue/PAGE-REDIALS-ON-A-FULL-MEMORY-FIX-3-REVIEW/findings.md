# PAGE-REDIALS-ON-A-FULL-MEMORY-FIX-3-REVIEW: findings

Reviewed 2026-12-28 by a session that wrote none of the work: PR 1082 (draft, into `claude/route-a-app-shared-memory`),
`claude/page-redials-on-a-full-memory` at `3e748c924` (code `9f2693905`, docs `3e748c924`), against its brief, its plan,
`PAGE-REDIALS-ON-A-FULL-MEMORY-FIX-2-REVIEW/findings.md` B1 and the queue file's §Reviews.

## What was checked and held

* **Scope.** 4 files from `f8992b741`: `app-session.ts` (the per-gift `holds`), `fake-app.ts` (three clauses, the
  `redialHeld` path, the earlier re-dial clause giving back through the new session), the evidence page, the line doc.
  Nothing outside the brief. The bundle `dist/session.js` rebuilt here is byte-identical to `manifest.sha256`
  (`0037ba6f…`). The branch merges into its base's tip with no conflict (the base has not moved).
* **Contract** (Node 22, the WASM prerequisite skipped in a scratch copy of `run.mjs`, as the row did): `transport-app-port`
  75/75, `transport-app-shared` 84/84, `transport-app-journal` 88/88. `client/transport/ts` tests all pass. Type-check
  (product and contract) and comment budget ok.
* **B1 closed: the two clauses fail on `f8992b741`'s page** (`app-session.ts` taken back, both links): "after a re-dial, a
  full while the page holds the ended session's place sets the hold" (quiet 19.9 s) and "that place given back through
  the new session, a full while it holds its own sets the hold" (quiet 170 ms); everything else passes.
* **Mutants redone**, each on both links: the count per dial again (a fresh `hold` per `portLink`) → the same two fail
  (19.9 s, 170 ms); the hold ended only for the session the place went back through → the third clause fails (quiet 0 ms).
  As the row says.
* **No count below zero** (*derived*, read): `release` is the only path to `giveBackHeld`; the downloader releases only
  frames it holds (`d.held`), which `placed` counted; a frame no one wanted, one told after its session ended, and an
  ended session's journal records are given back by `giveBack` directly, uncounted. The downloader keeps one gift (`app`)
  for every dial, so the WeakMap's key is stable.
* **Page and line doc.** The bullet corrected in place, dated, the earlier sentence kept; `docs/lines/app.md` says draft
  (m1 of the last review closed), 12 285 bytes.
* **Simpler form looked for.** Option (2) of the brief (give back through the delivering session) needs the downloader to
  keep a session per frame; the per-gift count is smaller. Ending the hold for every open session of the gift, not only
  "the current" one as the brief worded it, is a superset that the third clause pins; with one open session it is the same.
* Not run: the gate as a whole (it stops at the WASM prerequisite: no `wasm-pack` here, nothing installed; log beside
  this file), the browser steps, the emulator, the carrier's tests (unchanged since `dfb9f72c3`). No CI runs on this PR
  (its base is not `claude/release-v0`).

## m1 (minor, no fix row): one line untested

Removing `hold.open.delete(sink)` from `end` passes every clause. It is needed (without it each re-dial leaves its
ended session's sink in the gift's set for the gift's life, and the hold's end is told to closed sessions, harmless but
a leak); no clause sees it. A test would need to read the set's size; not worth a row.

## Verdict

No blocker. Fixtures: the contract's fake app over a 256-byte shared memory, Node 22; no device, no times quoted as a
reader's.

ready to merge: claude/page-redials-on-a-full-memory, 3e748c924
