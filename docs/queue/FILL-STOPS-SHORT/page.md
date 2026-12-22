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

**Before this push (said, not hidden):** four uncounted dry runs of the fixed harness, two of them with the
downloader's and the store's state logged (a local patch, not committed), were run to check the harness works; three of
the four stopped short at 10 or 11 of 15. The prediction above is the brief's, kept as written; only the counted rows
below decide, and the dry runs enter no table.

**If it stops short: the fix's run.** Two arms, today's code (`claude/fill-stops-short` before the fix) and the fix,
6 rounds each, interleaved in the order `run.sh` draws with seed 20261225 (each round runs both arms, their order drawn);
the same session and reads. Predicted: the fix completes the window in 6 of 6 rounds at 5 s; the parent stops short in
at least one. Refuted by: a fix round short at 30 s.

## Results

(Below, after the run.)
