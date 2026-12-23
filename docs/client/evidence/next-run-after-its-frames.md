# Can the next run wait for its run's frames without slowing the fill?

Pre-registered 2026-12-23 by the session that wrote the fix, before the first counted visit. The fix is
`client/transport/downloader.js` `fillHandlers` at `19cec357c` on `claude/opening-run-sent-twice`.

## The decision

The downloader issues a fill's next run when a frame of the run lands. Until `19cec357c` it was the run's frame `to`;
now it is the run's last frame still owed. A run's frames land in any order, a uni stream each, so `to` can land first;
the next run then starts at the smallest frame still wanted, which is still in flight, and the server ends the first
`stream_frames` and writes that frame again.

| Outcome | Leads to |
|---|---|
| The fix writes no frame twice and its refill end is not later than the release's by more than the margin | the fix is proposed into `claude/release-v0` as it stands |
| It writes no frame twice but its refill end is later by more than the margin | the fix is reworked as (b): `nextRun` leaves out the running run's frames, so the next run need not wait |
| It still writes a frame twice | the cause is not the trigger; the fix is withdrawn and the cause read again from the server's log |

## Source of the defect (measured, not by this session)

`claude/one-downloader-trial:lab/one-bundle/rows/count-1223.jsonl` (at `2f051f131`), the release's arm REL: on LTE, cell X,
**28 of 36** kept visits wrote a view frame twice (frame 14, 461 454 B, in most; 12-14 now and then); on LOSS X 8 of 45,
CLEAN X 2 of 45, DEEP18 none. The trial's page: `docs/client/evidence/exact-frames-as-further-indexes.md` on that branch.

## Theory (not measured)

* Frames written twice: 0 under the fix, on every form. The opening run's frames each land once; a run is issued only when
  none of its frames is still owed.
* The refill end: within about one round trip of the release, and more likely earlier. The release re-sends frame 14,
  461 454 B, about 74 ms at LTE's 50 Mbit/s (derived), and resets its first copy; the fix waits for 14's last byte before
  asking the next run, an idle link for at most the request's one-way trip (19 ms) plus the server's first write.

## Protocol

* **Fixtures.** `lab/exact-pauses/run.mjs` from `claude/one-downloader-trial` at `2f051f131`, run as the trial ran it, with one
  arm added: **FIX**, the page served from a second tree whose only difference from REL's is `19cec357c`'s
  `client/transport/downloader.js` (a static host of its own on port 8767, the pattern of the trial's C arm). Both arms
  use one server build (`--features lab-levers`, `lab/one-bundle/log.patch`), the series `dbts_b1-q8-g8` and its exact
  series from `scripts/demo-series.sh`, headless Chromium, the link `lab/scripts/link_impair.py` form **LTE** (19 ms each
  way, 50 Mbit/s, 3300 packets of queue, 0.1 % loss), cell **X** (preset `nearby`, the press 1 s after frame 0 shown).
* **Order.** REL and FIX interleaved in `lab/order.mjs`'s Williams order, round by round; **12 rounds**; no visit dropped
  but a void (the run's own `void`), each reported.
* **Measures**, each per visit: frames written twice and their bytes (the view server's log, `server.twice`,
  `server.twiceBytes`); bytes on the link as sent for each byte needed (`linkBytes` over 9 669 305 B, REL's median on
  CLEAN in the trial, as the trial took it); the refill end (`refillMs`, the press to the view port's last data packet).
* **Verdict.** Twice: the fix passes if no FIX visit writes a frame twice. Refill end: the median of the paired difference
  FIX − REL by round with a 95 % bootstrap interval (10 000 resamples, seed 1223); the fix passes if the interval's upper end
  is at most **+40 ms** (about one round trip on this link). Both pass: the first outcome.
* **Limits.** A cloud container of 4 cores (the servers and the page on 0-2, the relay on 3); its times are quoted only
  between these two arms. One series, one form, one cell; nothing on a phone or a real cellular link.

## Results

Not yet run.
