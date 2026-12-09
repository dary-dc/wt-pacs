state: done
started: 2026-12-09 14:24 UTC
heartbeat: 2026-12-09 14:52 UTC
by: 9uFvqKe2
outputs: findings in this file; B1 fixed on claude/api-v0-candidates at 3cd50677e (on d0b95fcbf; docs only, draft PR 513 carries it); raw probe docs/queue/API-V0-CANDIDATES-REVIEW/first-want.mjs, first-want.txt; API-V0-CANDIDATES-FIX-REVIEW appended to docs/queue-client-2026-12-09.md; nothing merged
## Resume
2026-12-09 14:24 UTC: claimed (docs/queue-client-2026-12-09.md, first due row by the procedure: queue-2026-11-30.md, -12-05.md and -12-09.md have none due; API-V0-CANDIDATES done by xpjv1P7C, not this session).
2026-12-09 14:52 UTC: done. Every **read** claim of §4 E-H checked at 5ae01d87e (what the page pins) and again at the release's tip d5ec80742 (D1 and four more merged since); F's drift run, not only read; one blocker (H1's names), fixed by this review as its brief allows; a fix review appended. Next: API-V0-CANDIDATES-FIX-REVIEW (a session other than xpjv1P7C and 9uFvqKe2), then API-V0-GATHER.

## Result

**One blocker, B1, fixed here (3cd50677e); no other blocker.** `claude/api-v0-candidates` at `d0b95fcbf` read against the code at
`5ae01d87e` and at the tip `d5ec80742`; docs only, nothing built in the product.

* **B1 (H's recommendation names two taken words; fixed).** H exists to give one concept one name (`CLAUDE.md` §Names), and it
  recommended H1, `head` and `rest`, on the claim "the want's head is what `serveWant` already calls the first frames it serves".
  Read: `rest` is the glossary's level series' rest (`docs/glossary.md` 76: "entry F + *i* its rest"), which `downloader.js`
  itself parks and joins (76, 280-286 at `5ae01d87e`); `head` already names a prefix's bytes in `joined` (287) and, in `serveWant`,
  the single first frame on the wire (`const [head] = wire`, 446), not the want's first `askDepth` frames. H1 would give each word a
  second meaning. Fix: H1's line says so, the recommendation is **H2** (`first`/`after`; neither a glossary term nor a downloader
  name, read), the old text quoted in a dated correction line; `docs/lines/client.md` likewise. `scripts/check_links.py` 0 unresolved.
* **E (read, holds at both revisions).** `View.dial` 64-74, `connectExact` 83-90, the view worker's `connectExact` 100-102,
  `startAndDial` posting `start` then `dial` (`consumer.js` 65; 57 at the tip), the page calling `connectExact` only after
  `view.connect` and the pair settle (`viewer.js` 249-270): all as written. m1: the copy is five lines alike, not six: `dial` also
  catches `unstarted` at once (69), which `connectExact` leaves to `#join` (94); needed in `dial` because a dialling link's promise
  waits unwatched until the view exists, so E1's one maker keeps that line. E2's cost is stated honestly (the exact dial posted one
  hop earlier, timed before adoption).
* **F (run, holds).** `first-want.txt`: the page's first want against the controller's own on a 6-frame stand-in series, five shapes:
  equal for the plain fill, `?fill=0` and a group of 3; different under `?window=v0` (the page sends none, on purpose) and under the
  level delivery (page `0..5`, controller `0..11`, the wholes `n + i`), at both revisions. The page's "two of the four shapes" holds.
  F2 ruled out for the overlap, F1 moves no await (`wantFrom` and `memoryWindow` are synchronous): honest.
* **G (read, holds).** `view.js` 121, `controller.js` 238 and 240, the page reading `view.current` at once (318, keys 343-345),
  `clock.js` 28 counting without end, and a step from the last slice to the first read as a step back (`sign` of `0 - (n-1)`).
* **H (read).** Lines 69, 413, 421, 610, 917, `consumer.js` 175 and glossary 29 as cited. m2: the table misses a fifth "fill": the
  consumer's *fill frame*, a delivered frame no waiter asked for, handed on "at background priority" (`consumer.js` 3, 39, 136, 142;
  still at the tip), so "the priority names do not leave the downloader" is true of the values but the word does. m3: the `"ask"`
  value is read in two more places the table does not cite (`downloader.js` 300 and 521 at the tip), part of H2's cost.
* **Merges clean** into the tip (`git merge-tree`); the page's line numbers are pinned to `5ae01d87e`, as it says.

Minors m1-m3 are left for the gather or the author; none changes a recommendation.

**For the owner, in plain words.** The four notes on the API page describe the code correctly: I checked each against the code as
it was read and as it is now in the release, and for the first-want drift I ran the page's rule beside the view's own rule rather
than trusting the reading; they disagree exactly where the page says, the level delivery and the keep-ahead window. One
recommendation was wrong: to stop "fill" meaning several things, it proposed calling the downloader's two decode priorities "head"
and "rest", but "rest" already means the second half of a level-series frame and "head" already names two other things in the same
file, so the rename would have created the same problem it set out to fix. I changed the recommendation to "first" and "after",
which are free, and said so on the page. Nothing in the product changed.
