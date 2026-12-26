# RELEASE-GATHER-13-FIX-REVIEW: findings (2026-12-26, blind)

Reviewed: `claude/release-gather-13` `af62f4ee5..f85ee6319` (PR 999, draft into `claude/release-v0`), against the brief and the fix's plan.
Fixtures: one 4-core cloud container, Node 22.24; the downloader's suite run with `node downloader.test.mjs` (no browser, no WASM). Times
here are this container's only and are quoted between interleaved arms.

## Scope (read)

`git diff --stat af62f4ee5 f85ee6319`: three files, 4 lines in, 3 out. `downloader.test.mjs`: the refused world gets
`survival: { stallMs: 60_000, redialMs: 100 }` (the world's default is `redialMs: 1`, the same `stallMs`) and one comment line;
`downloader.js`: resume's doc comment gains "(nothing that arrived is asked twice)" (m1), no code; `docs/lines/release.md`: one clause.
Nothing else of PR 999 changed. The check's text and its condition (1 read; dials `x, x, fresh`) are unchanged.

## The load rerun (measured; rows `load16.tsv`, `load32.tsv`)

The fix's `RELEASE-GATHER-13-FIX/load.sh` as written: 16 whole suites at once, 3 rounds, seed 13, trees interleaved.

| load | tree | runs | B1's check failed | any other check failed |
| --- | --- | --- | --- | --- |
| 16 at once (as written) | old `af62f4ee5` | 48 | 1 | 0 |
| 16 at once (as written) | new `f85ee6319` | 48 | 0 | 0 |
| 32 at once (`load32.sh`, the same with 32) | old | 96 | 21 | 2 (wire time) |
| 32 at once | new | 96 | 0 | 5 (wire time 4; "back on WebTransport" with "a probe that reaches" once) |

At the written load this container failed the old tree far less than the fix's (1/48 against 38/48), so the written load alone does
not tell the trees apart here; at 32 at once it does: 21/96 against 0/96. Verdict, scoped to this container and these loads: B1 closed.
The other failures appear only at 32 at once (8 suites per core) and in both trees; none at the written load, so the fix's single
sightings ("a probe that reaches" and two others) had no second sighting at the load it named. Each is a wall-clock check, and no line
it tests changed here. Theory: at 8 suites per core a check of a 40 ms wire time has no budget left; the container is saturated past it
and nothing is claimed there. No fix row: the rule's action is this line (seen only past saturation, both trees, CI runs one suite).

## Mutants (redone on `f85ee6319`)

* The read before each re-dial kept (`openSession`'s `!cfg.transportFileOnFailure` removed): 3 checks fail, B1's among them (3 reads).
* The read after a failed dial removed: B1's check fails (0 reads, `x, x, x`) and "the next re-dial went ahead of the hung read".
* Option 2 (the `if (wait > 0)` guard taken off): 0 failures in 3 runs alone; not needed, as the fix says.

## Simpler form

The change is one config field and one comment line in the test, no product line; the plan's option (1). A fully ordered world (the
refusal resolved after the read) would remove the 100 ms margin but costs more test code (theory); the margin held 0/96 at 8 per core.

## Gate

`scripts/gate.sh --brief` stops at its prerequisite (no WASM build in this container; nothing installed): `gate.log`. By hand on the tip:
comment budget ok, settings ok, line docs within 12 288 bytes (also on the tree merged onto `claude/release-v0` `2c2fc1849`), the suite
0 failures; `check_links.py` 3 unresolved, the same 3 on `af62f4ee5`, outside this change. CI on `f85ee6319`: run 51978981599 `gate`
success; gate (product, native, lab), parts, deploy, gate-passed success. PR 999 mergeable, clean.

## Minors

* m1: the written load no longer discriminates on every container (1/48 on the old tree here); a rerun of this flake class should
  give its load as suites per core and check the old tree fails before counting the new.

No blocker. Ready to merge: `claude/release-gather-13`, `f85ee6319`.
