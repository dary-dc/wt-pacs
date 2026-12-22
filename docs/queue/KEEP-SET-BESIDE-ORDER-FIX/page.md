# The kept pass's merge bounded to the frames queued or reading: protocol (pushed before the first counted run)

Row KEEP-SET-BESIDE-ORDER-FIX, `docs/queue-measure-2026-12-22.md`. Written 2026-12-22 by the row's session, after its first finding
(`finding.md`, the reopen's `serveKept` split: its own scans 54 %, the reads it starts 46 %).
Change: `claude/keep-set-beside-order-fix` at `c2b5899b1` (the merge of the frames in hand and `keptForWant` walk the queues and the
reads in flight, not every record). Parent: `claude/keep-set-beside-order` `d7fcae08b` (reviewed ready).
Harness: `lab/waste-client/` of `8a5abc31b` copied unchanged into both arms' work trees, plus `locate.mjs` (`count.mjs` with one
line that writes the downloader's raw profile); `run.sh` and `time.mjs` are KEEP-SET-BESIDE-ORDER's, `run.sh` calling `locate.mjs`
in place of `count.mjs` (its seeds unchanged); `read.py` as there; `split.py` new, beside this page.

## The decision

Adopt the bound, or say it buys nothing and end with the pass as the parent left it. The judged quantity is the pass's own part,
`serveKept`'s inclusive samples less those under the `fromCache` calls it makes, as a share of the downloader's busy samples on the
reopen: the reads' part is the read's cost (the finding) and no change to the pass removes it.

* Own part on the reopen at most half the parent's, and no slowdown: adopt; the PR goes to its review.
* Own part above half the parent's: the bound is not worth its lines; the row ends with the cause and the parent's pass kept.
* A slowdown (below): not adopted; the row ends with the cause.

## Predictions (theory, from the code and the finding)

* Reopen `owed` calls: at most 20 000 (parent ≈ 115 000): about 1 800 passes, each looking at the take (6) in `order` plus the
  frames queued (at most a few) and the reads in flight (at most the take). Refuted if above 20 000.
* Reopen own part: parent ≈ 7.8 %; change at most 3.9 %. Refuted if above.
* Reopen reads' part: equal between arms within the rounds' spread (the same reads start). So the whole `serveKept` share stays
  above 5 % in both arms (parent ≈ 14.5 %, change ≈ 9 %): the brief's "below 5 %" is expected **not** met, and why is the finding.
* Cold: `owed` and shares at the parent's (600; below 1 %).
* Frames on the wire, decodes, cache reads, `serveKept` calls: equal to the parent's within the rounds' spread.
* First picture and fill (`time.mjs`, no probe): a tie. **A slowdown blocks**: the change's median first picture or fill, cold or
  reopen, above the parent's by more than 10 % with the change slower in at least 5 of 7 pairs.

## Method

`run.sh` as written beside this page: 5 rounds of `locate.mjs --rounds 1` per arm (a fresh profile each, cold then reopen), then 7
rounds of `time.mjs` per arm, each round's arm order from `random.Random(seed)`. `read.py` reads counts and times; `split.py` the
profiles. Misses are reported.

Fixture and limits: as WASTE-CLIENT's page (600 frames 512 × 512 12-bit lossless HTJ2K CT-like, `make_series.sh`, the default
preset, the loopback, a 4-core cloud container, headless Chromium); counts and shares between arms on one machine, never a phone's
time.
