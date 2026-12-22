# STALL-PAGE-HANG-FIX-REVIEW: findings

Blind review, 2026-12-22, of `claude/stall-from-oldest-ask` `cbf18c58d..a34f6de0f` (PR 668, draft, into
`claude/release-v0`). The page is `docs/transport/evidence/stall-at-a-reading-pace.md`.

## Checked and right

* **Counts, recomputed from the rows (*measured*).** `lab/session-survival/rows/stall-pace-2026-12-22/dark-rows.jsonl`:
  `release` `done: false` in rounds 1, 3 and 4 (3 of 7), each `tookMs` about 600 050, `errors: []`, every field empty;
  `built` `done: true` 7 of 7. `dark-first.txt` (6 rounds, no rows file): `release` rounds 2 and 4 print "0/80
  delivered ... 600065/600069 ms" with no error; `built` round 2 prints "Opening handshake failed." at 600064 ms.
  Together: `release` unfinished 5 of 13, `built` finished 12 of 13, its 13th the failed start. Every count the
  change writes matches. The unchanged `dark-first` figures (65.5–71.3 s, 10–11; 143.6–215.0 s, 8–13; 4 pairs) match too.
* **The "0/80" is the rig's.** `lab/session-survival/run.mjs:84` reads `globalThis.__wtpacsResult ?? { frames: [] ... }`,
  and `fetch.js:99-103` sets the result only when the fill ends, so a page the timeout ends prints as empty.
* **The citation.** `docs/transport/evidence/start-under-a-blackout.md` at `b8436ca0f` (on `claude/start-under-blackout`),
  lines 68 and 81: two unfinished `release` pages at 300 s with 56 and 72 of 80 frames. Quoted rightly.
* **Nothing else changed:** two files, the page and `docs/lines/transport.md` (procedure step 7). Corrections are in place,
  the history kept ("Corrected 2026-12-22, in place, twice"). The dropped clause on the hand-made `release` arm still
  stands in the page's method (line 37).
* `scripts/check_links.py`: 3 unresolved at `a34f6de0f` and at `cbf18c58d`, the same 3, none on this page.
  The branch merges into `claude/release-v0` (`524e57ed0` at fetch time) without conflict.

## Blocker

**B1. The merged tree fails the gate's line-doc step.** `scripts/gate.sh:88-89` fails when a `docs/lines/*.md` is over
12 288 bytes. `docs/lines/transport.md` is 12 279 bytes on `claude/release-v0` and at the merge base `524e57ed0`,
13 070 at `cbf18c58d`, 13 011 at `a34f6de0f`, and 13 011 in `git merge-tree --write-tree origin/claude/release-v0
a34f6de0f` (*measured*, `wc -c`). PR 668 as a whole grew it past the limit; this fix shrank it by 59 bytes and left it
over. Merging it would make the release branch's CI gate red. Fix: bring the file to at most 12 288 bytes on the
branch, measured on the merged tree, without dropping an open PR or an owed run.

## Minor

**m1. "Not hung" is inferred, written as measured.** The Verdict line (page line 127, "It did not hang") and the plain-words
paragraph (line 148, "Neither is right. In 5 of 13 tries the old version was still loading") state for these 5 pages what
their rows did not record, as the page's own Misses paragraph says ("how many frames they had is not recorded").
Measured: unfinished at 600 s, no error. That they were still loading is inferred from #681's other run, where 2 of 2
unfinished pages had frames. Say so: "not shown to have hung ... (inferred from #681's run ...)".

**m2. The cause is theory, unlabelled.** "The release's slow fill under repeated blackouts is the wait that (b) resets"
(line 128) and "the old version's wait after each blackout kept doubling" (line 150): #681's page labels this *theory*
(from `downloader.js` at `524e57ed0`); label it here too.

## Notes

* n1. The fix's status file says `built` "0 of 13 unfinished"; the page says, rightly, none "but the one ... that failed
  to start" (that page also ran to 600 s). No change.
* Not run: the whole gate (this row checks documents only; the two doc steps above were run by hand). No CI run on
  `a34f6de0f`: CI's gate runs only on `claude/release-*`.
