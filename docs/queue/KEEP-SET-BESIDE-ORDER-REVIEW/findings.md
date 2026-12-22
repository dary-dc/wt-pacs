# KEEP-SET-BESIDE-ORDER-REVIEW: findings

Blind review, 2026-12-22 20:53–21:07 UTC, session 786Aun1T (the row was written by Nwp6szpN). PR 666, `claude/keep-set-beside-order`
at `d7fcae08b` (parent `claude/kept-pass-on-need` `170fe89bb`, PR 642, itself not yet in `claude/release-v0`; the branch merges into
`claude/release-v0` `524e57ed0` without conflict, `git merge-tree`). Read against the brief's option (a), the row's protocol and §Reviews.

## Measurement (*measured*, recomputed from the raw rows)

* The protocol `2fbf32930` was committed 20:23:46 UTC, the counted rows in `3642ee3a3` at 20:43:35; its one later edit, `e32e396a9`,
  only puts its written time back to 20:23. The measured change, `7bee3ca59`, differs from the PR's tip only in `docs/`.
* `run.sh`, `time.mjs` and `read.py` are KEPT-PASS-ON-NEED's byte for byte. `rows/run.log`'s arm order is the one `random.Random(seed)`
  gives for all 24 runs (5 count, 7 time rounds an arm); every run shown and filled; no miss.
* Recomputed per row with my own reader, not `read.py`: reopen `owed` parent 808 216 in all 5, change 103 853 / 112 595 / 115 495 /
  123 955 / 135 816 (median 115 495); reopen `serveKept` share parent 22.3 / 21.1 / 22.9 / 22.4 / 22.6 %, change 15.5 / 14.2 / 14.7 /
  15.4 / 16.0 % (medians 22.4 → 15.4). Cold 600 → 600, share 0 → 0.1 %. The diagnostic's 2 rows: 10 442 and 10 447 looks, 13.4 and
  15.3 % (median 14.4). All as `read.txt` and cache-plan.md §11.18 print them.
* The slowdown rule (median above 10 % **and** slower in ≥ 5 of 7) is met by no cell (reopen first picture 1.066 in 4 of 7; cold first
  picture 1.024 in 5 of 7). The verdict, (a) short of 5 % by the protocol's own rule, is the one its decision gives.
* Claims stay inside the fixture (one 600-frame 512² 12-bit lossless HTJ2K CT-like series, loopback, 4-core container, headless
  Chromium, default preset); the diagnostic is labelled not pre-registered and not interleaved. Neither arm is below its best: the same
  harness, the parent reviewed ready.

## Code (*measured* where a test ran, *theory* otherwise)

* Equivalence, read (*theory*): `order` is rebuilt only in `setWant` (from the list `decodeAt` is built from) and in the new line from
  `decodeAt`'s keys, and otherwise only loses frames, so it stays in `decodeAt`'s order; the first `take` owed of `order` plus every
  owed frame in hand, sorted by place and cut to `take`, are the first `take` of the parent's `[...decodeAt.keys()].filter(owed)`.
  The one behaviour change is the one the brief asks: a frame leaving the queue returns at its place, not at the end.
  The `keptForWant` rewrite is the parent's expression, short-circuited.
* Tests rerun: downloader (S1–S15), consumer, cache pass on the branch. The branch's test file against the parent's `downloader.js`:
  S15 alone fails (120 200 looks).
* Mutants redone against the branch's test file: no stop at the take, S15 fails (61 097 looks); no sort of `found` and no merge of the
  frames in hand each fail test 1 (the kept head dispatched before queued fill frames 11, 12), then the file hangs (a later test waits;
  counted killed, as CI's timeout would); a left frame not put back, and put back at the end, each fail S8 (10-19 then 0-9 still
  wanted). Two of mine: the walk stopping one frame early fails eight checks; the `order` term of `keptForWant` removed **survives** (m2).
* Nothing outside the brief in code. Gate: `--quick` stops at its prerequisite (the WASM client not built here); comment budget,
  personal paths and the three client test files run by hand, green; links show the parent's same 3 unresolved (`gate.log`).

## Blockers

None.

## Minor (for KEEP-SET-BESIDE-ORDER-FIX, which starts from this branch with "its review's fixes in")

* **m1.** The protocol predicted reopen `owed` at most 5 % of the parent's ("about 20 a pass … Refuted if above 5 %"); it measured
  14.3 % (115 495, about 64 a pass). §11.18 and the Result give the numbers but never say this prediction was refuted, nor why: the
  diagnostic's diff shows it, the merge's `records.keys()` loop calls `owed` on every record the want names, decoded ones included
  (115 495 → 10 444 once records are picked by state). Say so in §11.18 in one sentence.
* **m2.** Removing `for (const i of order) if ((keptForWant ||= cache.has(i))) break;` fails no test. The term is the parent's
  (`[...order].some(cache.has)`), untested there too, and matters only when a pass reads nothing while a kept frame of the want
  waits in `order`; a test, or the term's removal with a reason, is owed where the fix touches `serveKept`.
* **m3** (simpler form). `left` is built by a `filter` whose predicate calls `unqueue`, which deletes a record, and the rebuild then
  asks `left.includes(i)` for every frame of the want: a plain loop collecting into a `Set` reads as what it does, and is linear.
* **m4** (nit). `docs/lines/client.md` rewords PR #369's row ("a separate proposal" → "a proposal"), outside the brief, for the line
  doc's size.

ready to merge: claude/keep-set-beside-order, d7fcae08b (not merged here; the row says not merged).
