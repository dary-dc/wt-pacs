# TRUNCATED-FRAME-OWED-FIX-REVIEW (2026-12-24)

Blind (this session wrote neither the work, s3ZiR2hP, its review, WpXAVErv, nor the fix, rGYGhhEP). PR 810,
`claude/truncated-frame-owed` `39ca1743a`, on `claude/release-v0`'s tip (the branch contains it: the merged tree is the branch).

## B1: closed

* Diff `915c790df..39ca1743a`: two files, two lines added, one changed. `docs/CLIENTS.md:359` gains ` at \`88b308072\``
  after `§The port`; `docs/lines/native.md` gains one line. Nothing else changed.
* `88b308072` is a commit on `origin/claude/app-change-frame-owed` and the last there to touch
  `docs/app/evidence/change-with-frame-on-wire.md`; at it the page has `## The port, counted run (measured 2026-12-24)`.
* `python3 scripts/check_links.py` (measured, this container, a shallow clone): no `docs/CLIENTS.md` line; 3 unresolved,
  `docs/av1/queue.md:180` and `docs/cloud-queue.md:9,230`, the shallow clone's (the brief names them).
  Mutated: the fix's words removed, the checker reports `PATH docs/CLIENTS.md:359` again; restored.

## Still passing (measured, this container)

* `node client/transport/downloader.test.mjs`: passes. Mutant (line 546's `!lost(...)` dropped, every cut a failure):
  fails `a cut at the session's end: asked 1:0, delivered 0, failed 1`; restored.
* The contract (`client/transport/ts/build.sh`, then `client/contract/run.mjs` with the WASM-built check bypassed in a
  scratch copy, not committed): transport-ts 87 ran, 0 failed; transport-ws 72 ran, 0 failed. Mutant (`ws-session.ts`'s
  `markClosed` removed): `FAIL: transport-ws: the session reads closed when the cut frame is named (live)`; restored.
  Not run: transport-wasm (no wasm-pack), the browser rigs.
* Comment budget ok; line docs within 12 288 bytes (largest `docs/lines/transport.md`, 12 288).
* `scripts/gate.sh --brief --quick --no-browser` stops at its prerequisites (no WASM build): `gate.log` here. No CI run
  exists on `39ca1743a` (0 check runs): the gate does not run on PRs into `claude/release-v0`.

## The simpler form

One line, as the brief chose; no checker change, no `PATHS_AS_WRITTEN` entry. Nothing simpler.

No blocker; the review's m1 (the run branch's wording) stands for the row that gathers minors.

ready to merge: claude/truncated-frame-owed, 39ca1743a
