# Does the view's fill stop short of its window after the reader scrolls back?

Row FILL-STOPS-SHORT of `docs/queue-measure-2026-12-22.md`, from `docs/queue/WASTE-DECODE-REVIEW/findings.md` F1 and M1.
Written 2026-12-22 by the session that runs it; this page, the decision, outcomes and prediction, is pushed before the
first counted run.

## The decision

Whether, on a series larger than the memory window, the view's fill reaches its whole window (`have` = `total`, the
controller's own count asked at the time) after the reader jumps to the end and scrolls back, and stays there with no
frame owed.

| outcome | leads to |
| --- | --- |
| the fill completes in every round, 5 s or 30 s after the scroll back | F1 was the stale figure of the old harness: `docs/queue/WASTE-DECODE/page.md` corrected in place; nothing built |
| it completes only by 30 s in some round | the fill is slow, not stopped: named with its rounds; no fix row from this page (behaviour, not time) |
| it stops short in any round at 30 s (`have` < `total`, no frame of the window decoding) | the function named from the code and the view's and downloader's states; the smallest fix behind a test that fails without it, mutated; re-run on the fix interleaved with its parent, 6 rounds each |

**Prediction (theory, from reading `client/view/store.js` and `client/transport/downloader.js` at `claude/release-v0`
`524e57ed0`): the fill completes in every round.** The store's `want` sends every miss of the window again whenever the
misses differ from what it last sent, and a frame let go over the budget is a miss again; the downloader reads a
cached frame back for a want. Refuted by: any round whose window at 30 s has `have` < `total`.

## Method

The harness of WASTE-DECODE (`lab/waste-decode/count.mjs`), its waits fixed at `claude/fill-stops-short` `757054b7c`: each
wait asks the view worker (`telemetry`'s `have` and `total`, `strip`'s states, the same calls `?strip=1` makes), not the
last progress event. One session: open; wait for the first picture; 20 × `ArrowDown` at 40 ms; `End`; wait (60 s each)
for slice N − 1 to be shown, then for `have` ≥ `total`; 20 × `ArrowUp` at 40 ms; the window (`have`, `total`, the
current slice, every frame's state: 3 held, 2 kept coded, 1 asked, 0 not asked) read 5 s and 30 s after the last key;
counters read; stop.

Six rounds of `dbts_b1` (seed 20261224), one arm (today's code): there is nothing to interleave until a fix exists.

**Fixtures and limits**: `dbts_b1` (50 × 2560 × 3328, 10-bit; S = 17.04 MB, window 15), exact HTJ2K by
`from_dicom.py --codec htj2k`. Headless Chromium (Playwright's 1243 build), SwiftShader, software decode, one 4-core
cloud container, loopback, 1024 × 768 at DPR 1. Behaviour, not time: no time from this container is quoted as a
reader's wait. Not run: a phone, a GPU, Firefox, WebKit, a real link, another fixture.

**Before this push (said, not hidden):** six uncounted dry runs of the fixed harness, five of them with the
downloader's and the store's state logged (a local patch, not committed), were run to check the harness works; five of
the six stopped short at 10 or 11 of 15. The prediction above is the brief's, kept as written; only the counted rows
below decide, and the dry runs enter no table.

**If it stops short: the fix's run.** Two arms, today's code (`claude/fill-stops-short` before the fix) and the fix,
6 rounds each, interleaved in the order `run.sh` draws with seed 20261225 (each round runs both arms, their order drawn);
the same session and reads. Predicted: the fix completes the window in 6 of 6 rounds at 5 s; the parent stops short in
at least one. Refuted by: a fix round short at 30 s.

## Results (measured, 2026-12-22)

**Today's code, 6 rounds** (seed 20261224, `claude/fill-stops-short:lab/waste-decode/rows-fill.jsonl`, `3c77dbb6b`): every
round showed slice 49 after `End` and reached `have` = `total` before the scroll back. After it, the window at 5 s and at
30 s was **9, 10, 11, 9, 11, 9 of 15** (equal at both reads in every round). **The prediction is refuted: the fill stops
short in 6 of 6.**

**Why, from the code and the downloader's state** (read in the dry runs with a local log, not committed): at the reader's
last step the want was `29, 28, 30, 27, 26, 25, 31, 24, …, 19`; its first six were decoded and waiting for the page's
ack. `downloader.js` `serveKept` bounds the cache's reads at `decoders × perDecoder` = 6 and counted those six as owed
(`order.has(i) && cache.has(i)`), so its `next` was the six already decoded; `fromCache` reads none of them (each has a
record), and `serveWant` then dropped them from the order as held. Left: `order` = {23, …, 19}, every one cached, no
record, the three decoders idle. Nothing calls `serveKept` again: no decode ends, and an `ack` only deletes its record.
The window stays short until the reader moves. Not the store's `same` short-cut nor its eviction: the store's `owed` and
the downloader's `order` named the same frames.

**The fix** (`50eb37444`): a frame awaiting its ack is not owed (`&& !held(i)`). Test S1b (`downloader.test.mjs`: a want led
by a decoded, unacknowledged frame still decodes its kept rest) fails on the parent (nothing decoded) and passes on the
fix; a second mutant of the clause (`!records.has(i + 1)`) fails another test of the file. Every `client/transport` and `client/view` suite passes;
`scripts/perf_counts.mjs` 9 counts as in the baseline (unchanged).

**Interleaved, 6 rounds each** (seed 20261225, `rows-fill-fix.jsonl`, `d5e87304b`; the driver run was a copy of
`lab/waste-decode/arms.sh` in the scratch directory, same seed and draw):

| arm | window at 5 s (of 15), rounds 0–5 | at 30 s | decodes a session |
| --- | --- | --- | --- |
| parent | 11, 11, 11, 11, 11, 15 | the same | 58 (5 rounds), 62 |
| fix | 15, 15, 15, 15, 15, 15 | the same | 62, 62, 61, 62, 62, 62 |

Predictions: fix 6 of 6 complete at 5 s, **hit**; parent short in at least one, **hit** (5 of 6). The fix's extra decodes
(58 → 61–62) are the window's missing four, the cost of the fill it should have done.

**Misses.** A first interleaved attempt was voided: its driver copied a misnamed file, so its six "fix" sessions ran the
parent's code (5 short, 1 full, as the parent); stopped after 6 sessions, rows not kept as results, rerun as above.

**Verdict, inside its scope**: on `dbts_b1` with this session, the fill stopped short after a scroll back in 11 of 12
sessions of today's code, and the fix completes it in 6 of 6. Fixtures and limits as §Method: one fixture, one session
shape, headless Chromium with SwiftShader and software decode, loopback, one 4-core container; behaviour, not time.
A phone's decode is slower, which changes how often decodes are in flight at the last step; whether the race is more or
less frequent there is not measured.

**In plain words.** When the reader jumped to the end of a large study and then scrolled back, the viewer often stopped
loading four or five slices short of what it should hold around the reader, and stayed that way until the reader moved
again. The downloader thought it still owed slices that were already decoded and on their way to the page, so it gave
their turns away and then had nothing that woke it up. A one-line change makes it skip those, and in every run since,
the viewer fills completely within five seconds.
