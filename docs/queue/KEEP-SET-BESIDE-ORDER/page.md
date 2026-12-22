# The reopen's kept pass bounded: protocol (pushed before the first counted run)

Row KEEP-SET-BESIDE-ORDER, `docs/queue-measure-2026-12-22.md`. Written 2026-12-22 20:35 UTC by the row's session.
Change: `claude/keep-set-beside-order` at `7bee3ca59` (parent `claude/kept-pass-on-need` `170fe89bb`, reviewed ready).
Harness: `lab/waste-client/` of `claude/waste-client` at `8a5abc31b`, copied unchanged into both arms' work trees;
`run.sh`, `time.mjs` and `read.py` beside this page are KEPT-PASS-ON-NEED's, copied unchanged (its seeds included).

## The decision

Adopt option (a) as built (the pass walks `order`, kept in the want's order, and stops once it holds as many frames as
the decoders take; frames in hand are merged in by their place), or go on to option (b) (the want's kept, unread frames
kept as a set beside the order).

* Reopen `serveKept` below 5 % of the downloader's busy samples and no slowdown: adopt (a); the PR goes to its review.
* Reopen `serveKept` at 5 % or more: (a) is not enough; (b) is built in this row or appended as a fix row.
* A slowdown (below): not adopted; the row ends with the cause.

## Predictions (theory, from the code)

* Reopen `owed` callbacks: at most 5 % of the parent's (808 216 at KEPT-PASS-ON-NEED): about 1 800 passes, each looking
  at most at the decoders' take (3 × 2 = 6 in the default preset on 4 cores) plus the frames in hand, about 20 a pass.
  The test S15 counts 1 795 against 120 200 on a 200-frame reopen with one decoder. Refuted if above 5 %.
* Reopen `serveKept` inclusive share: below 5 % of the downloader's busy samples (parent ≈ 22 %).
* Cold `owed`: at most twice the parent's 600 (the one pass a want now also looks at the frames in hand, those on the
  wire included); cold share stays below 1 %.
* Frames on the wire, decodes, reads, `serveKept` calls: equal to the parent's within the rounds' spread.
* First picture and fill (`time.mjs`, no probe): a tie. **A slowdown blocks**: the change's median first picture or fill,
  cold or reopen, above the parent's by more than 10 % with the change slower in at least 5 of 7 pairs.

## Method

`run.sh` as written: 5 rounds of `count.mjs --rounds 1` per arm (a fresh profile each, cold then reopen), then 7 rounds
of `time.mjs` per arm, each round's arm order from `random.Random(seed)`. `read.py` reads the rows. Misses are reported.

Fixture and limits: as WASTE-CLIENT's page (600 frames 512 × 512 12-bit lossless HTJ2K CT-like, `make_series.sh`, the
default preset, the loopback, a 4-core cloud container, headless Chromium); counts and shares between arms on one
machine, never a phone's time.
