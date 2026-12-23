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
* **Correction and rerun, 2026-12-23 (a later session, pre-registered before the rerun's first counted visit).** The
  FIX tree above was not REL plus the fix: `lab/next-run/README.md` wrote `19cec357c`'s whole `client/transport/downloader.js`
  into it, `claude/release-v0`'s downloader with the fix, which differs from the trial's file by 184 insertions and 94
  deletions (the re-dial count, the stall clock, `regrouped`, the trial's lab keys). The rerun's FIX tree is `2f051f131` with
  `lab/one-bundle/log.patch` and the fix's own hunk (`git diff 19cec357c~1 19cec357c -- client/transport/downloader.js`, 7
  lines) and nothing else. Everything else as above: REL against FIX, LTE, cell X, 12 rounds, the same tests, margin and
  seed; a smoke round first, not counted. Rows in `lab/next-run/rows/count-1223-hunk.jsonl`.
* **Limits.** A cloud container of 4 cores (the servers and the page on 0-2, the relay on 3); its times are quoted only
  between these two arms. One series, one form, one cell; nothing on a phone or a real cellular link.

## Results (measured, 2026-12-23, this session)

*Corrected 2026-12-23:* these rows are the release's downloader with the fix against the trial's downloader, not the fix
alone (§Protocol, *Correction*); kept as measured, not the fix's effect. The fix alone: §Rerun.

Run as pre-registered (protocol at `faba648f8`), 12 rounds, 24 visits, none void or failed; a smoke round before it, not
counted, in [`smoke-1223.jsonl`](../../../lab/next-run/rows/smoke-1223.jsonl). Rows:
[`count-1223.jsonl`](../../../lab/next-run/rows/count-1223.jsonl); the summary's output:
[`count-1223-summary.txt`](../../../lab/next-run/rows/count-1223-summary.txt).

| | REL | FIX |
|---|---|---|
| visits writing a frame twice | **10 of 12**, frame 14 each time, 461 454 B | **0 of 12** |
| bytes on the link, sent for each byte needed (median) | 1.050× | **1.002×** |
| the view server's writes (median) | 17 frames, 7 839 478 B | 16 frames, 7 378 024 B |
| the refill end, from the press (median) | 175.5 ms | 17.5 ms |

The refill end, FIX − REL paired by round: **−152 ms [−178, −129]**, n 12, against the +40 ms margin. Both pre-registered
tests pass: the first outcome. Not pre-registered, so only noted: the exact frame's wait after the press, median 537 ms
against 587 ms; the first picture ties (1 338.5 ms against 1 335 ms).

**Against the theory.** Twice: 0, as predicted. The refill end gained about twice the 74 ms the re-sent frame's bytes
alone predict; not explained here (the second copy also reset nothing, `reset_stream_tx` 0 in every visit).

## Rerun: the fix alone (measured, 2026-12-23, a later session)

Run as pre-registered (§Protocol, *Correction and rerun*, at `5738c1182`, pushed 20:09 UTC; first counted visit 20:16:30Z),
12 rounds, 24 visits, none void or failed; a smoke round before it, not counted, in
[`smoke-1223-hunk.jsonl`](../../../lab/next-run/rows/smoke-1223-hunk.jsonl). Rows:
[`count-1223-hunk.jsonl`](../../../lab/next-run/rows/count-1223-hunk.jsonl); the summary's output:
[`count-1223-hunk-summary.txt`](../../../lab/next-run/rows/count-1223-hunk-summary.txt). Fixtures and limits as §Protocol;
another 4-core cloud container, so its times are not compared with the first rows'.

| | REL | FIX (the fix's hunk alone) |
|---|---|---|
| visits writing a frame twice | **10 of 12**, frame 14 (once with 12 too), 5 078 212 B in all | **0 of 12** |
| bytes on the link, sent for each byte needed (median) | 1.050× | **1.002×** |
| the view server's writes (median) | 17 frames, 7 839 478 B | 16 frames, 7 378 024 B |
| the refill end, from the press (median; negative is before it) | 8.5 ms | −143.5 ms |

The refill end, FIX − REL paired by round: **−143 ms [−220, −100]**, n 12, against the +40 ms margin (seed 1223; seed 7 gives
[−219.5, −100.5]). Both pre-registered tests pass: the first outcome. The two REL visits that wrote nothing twice end their
refill at −110 and −108 ms, within FIX's spread (−176 to −64): derived, most of the difference is the re-sent frame's.
`reset_stream_tx` 0 in every visit. The servers' CPU at most 0.1 s a visit. Not pre-registered, so only noted: the exact
frame's wait after the press, median 624 ms against 643 ms; the first picture 1 524 ms against 1 542 ms.

## Verdict and its scope

The next run can wait for its run's frames without slowing the fill: the fix alone, on the trial's downloader, ends the
fill sooner on this link (−143 ms [−220, −100]) and sends nothing twice (§Rerun; the first rows measured two downloaders,
§Results). In the release's own downloader the mechanism is shown by the unit tests, not by the rig. The client and server are the product's; the link is a stand-in (a relay with a fixed rate, delay and
random loss), which lacks a radio's varying rate and its handovers, so the −143 ms is not a reader's wait on LTE. Scope: one series (`dbts_b1-q8-g8`), the LTE stand-in form, cell X, loopback through the relay in a
4-core cloud container, headless Chromium; times only between the two arms. The servers' CPU was at most 0.06 s a visit,
far from saturating the three cores they share. Nothing measured on LOSS, CLEAN or DEEP18, where the trial saw the
re-send less often (LOSS X 8 of 45, CLEAN X 2 of 45), nor on a phone or a real cellular link.
