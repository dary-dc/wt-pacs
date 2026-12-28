# IPHONE-STOPS-SHORT-POINTER-REVIEW: findings (2026-12-28, blind)

Read: PR 1080 (`claude/iphone-named-buffer-link`) at `ccc26304b6`, the row's three commits (a239a2ed96, a315be5b11,
ccc26304b6) against their parent `3081a97d01`; `docs/app/evidence/scheme-check-stops-short.md` at `0ff7ceecea`
(`claude/iphone-scheme-check-stall`'s tip) and at `21389c6573` (PR 1085's head, `claude/relay-bytes-as-they-land`, open).
Nothing run but the line-doc size step; the gate was not run (text only, nothing merged) and CI was not read.

## What holds

* Only the two named lines of `docs/app/evidence/iphone-named-buffer-link.md` and the date line of `docs/lines/app.md` changed; no new section.
* Every figure in the clauses is in the stall page: "3 s" and "a frame slower than 3 s look dead" (§Results' verdict at
  `0ff7ceecea`: "a frame slower than 3 s looks like a dead session to the page"); "one visit in 12 … in each arm" and
  "under about 64 KiB per 3 s" (§The relay's rule, its verdict at `21389c6573`: "one short visit in each arm"; "the
  server's own bytes fall under about 64 KiB per 3 s"); "provisional" (§Slow sessions … results' verdict at `0ff7ceecea`).
  "Behaviour, no iPhone's time" matches each verdict's scope.
* The sections named exist: §Results and §Slow sessions by the server's write times at `0ff7ceecea`; §The relay's rule
  at `21389c6573`. They are named by path and commit, not linked, since the page is not on PR 1080's branch until
  PR 1084 (stall branch into it) merges: no dead link is written.
* Merged in a scratch tree onto `claude/app-docs-gather` (PR 1080's base): no conflict; `docs/lines/app.md` 12 272
  bytes, within 12 288; the comment budget passes.

## Blockers

None.

## Minors (wording and pointers; for the gathering row, no fix row)

* **m1.** The rerun line's "(why they slow: its §Slow sessions by the server's write times, provisional)" follows a
  pointer to `21389c6573`, where that section does not exist: it is on the stall branch at `0ff7ceecea`, which is not
  an ancestor of `21389c6573`. Both sections are on one tree only once PR 1085 merges into the stall branch. Name the
  commit (`0ff7ceecea`) beside it, or point at the stall branch once 1085 is in.
* **m2.** "with the relay passing bytes as they land, one visit in 12 still stopped short in each arm" puts the fix on
  both arms; one arm was the whole-envelope build. The page: one short visit in each arm, the two "one episode", so
  the fix does not end them. Closer: "with bytes as they land as without, one visit in 12 stopped short (one
  saturation episode)". And "since the server's own bytes fell under about 64 KiB per 3 s" is the page's for visit
  19 (with); in visit 20 (without) 3 of 8 closes followed 0.9 to 2.8 MB held by the relay.
* **m3.** The Q1 clause's "on a saturated runner the server's bytes slowed" is stronger than the verdict it names,
  which says why the bytes slow "is not settled by this run (the control ran at the same load … at full speed)"; the
  runner's stalls are §Slow sessions' finding, provisional. And the row's Result says the figures are "in the stall
  page as merged with PR 1085": PR 1085 is open, not merged.

ready to merge: claude/iphone-named-buffer-link, ccc26304b6
