# FIRST-VISIT-PORT-HINT-REVIEW: findings (2026-12-23)

Reviewed: `claude/first-visit-port-hint` at `21c5b8f20` (draft PR 733 into `claude/first-visit-h3-viewer`, a fast-forward of
its `d0f8aa8bb`), against the brief (`docs/queue-measure-2026-12-22.md` §FIRST-VISIT-PORT-HINT) and §Reviews for a measurement.
Blind: this session wrote none of the work. Nothing re-run on the TUN plane (no counted or uncounted visit; the rig needs the
nginx rootfs and a server build this review did not need to answer its questions); every number recomputed from the rows.

## Checks

1. **Page before the first counted visit: holds.** The protocol (`first-visit-round-trips.md` §The port's lookup) and the rig
   were pushed together at `46da47888`, 09:40:13 UTC (GitHub's activity for the branch); the results at `21c5b8f20`,
   09:51:58. `git diff 46da47888 21c5b8f20` adds below the protocol and changes none of it, nor `run.mjs`. The rows carry no
   wall-clock time, so the order rests on the push time and the run's length (63 visits in under 12 minutes), not on the rows (m4).
2. **The rows are what the page says: holds.** 63 rows, 21 per arm, 7 rounds × 40/80/160 ms, no VOID, `dialed` and `session`
   in every one; the six orders of three arms each three times and the first once more (`lab/order.mjs`), predecessors 9/6/6;
   `h2` in every visit; the err tally: overflow in 0/21 visits at 40 ms, 20/21 at 80, 21/21 at 160 (41), `unread 0 0` in 63.
3. **Numbers recomputed (script of this review, slope of per-delay medians as `run.mjs`'s `fit`): every one holds.** Slopes
   (page, config, dialed, dial, shake, session, frame, fill) equal the page's table to 0.01; every paired median and win count
   in the pairs table equal; `looked`: `_4433._https.static.test` type 65 in 7/7 `today` visits at the dial (597, 1 103,
   2 054 ms), 7/7 `hint` visits 29/37/34 ms after `page` (the page says 36 at 80 ms: a rounding of the same median, no
   effect), before `config` in 21/21, never in `wt-443`.
4. **Only the dial varies: holds.** `reader-hint` serves `index.html` with one line after `<title>` (the rig refuses a page
   without the title), through a second nginx config identical but for the rewrite target; `reader-wt-443` binds the
   server on 443 and the config points the viewer at `static.test:443` (`pointAt`); nginx has no UDP listener in any arm.
   `page` and `config` tie within 0.02 round trips. No arm below its best: `today` is the shipped page; `wt-443` asks no name
   past the page's (its HTTPS record is the page's own, asked at navigation).
5. **The claim stays inside the fixtures: holds for the decision.** The verdict's scope names the plane, the stand-in
   resolver, the synthetic series and one container; the dial and session claims are won 7/7 at every delay, including
   40 ms where no visit dropped. The pre-registered first row applies (−0.98 ≤ −0.75, +0.03 within ±0.25, 7/7 ≥ 6/7).
6. Comment budget ok on the tip; `run.mjs` parses; line docs: `transport.md` exactly 12 288 bytes (at the limit, not over);
   `release.md` 12 676 bytes is over on the base `d0f8aa8bb` already, untouched here. No CI check runs on `21c5b8f20`
   (gate.yml does not fire on this branch name), as the row's result says.

## Findings

No blocker.

* **m1 (frame 0's size depends on the fit).** "Frame 0 comes about 1.4 to 1.6 round trips sooner" and, for the owner,
  "about one and a half": by the slope of per-delay medians (the house fit). A least-squares fit over all 21 visits per arm
  gives −1.14 (`hint`) and −1.23 (`wt-443`) against `today` (17.59 / 16.45 / 16.36). The pre-registered prediction 5 is
  refuted either way; the size should read "about 1.1 to 1.6 by fit" or name the fit, as the 160 ms cell's medians sit
  under the queue's drops. Not part of the decision.
* **m2 (browser build not named in the new section).** The Results' fixtures say "headless Chromium"; the page's earlier
  sections name "Chromium 1243 (Playwright's)". This container's Playwright build is 1243, Chromium 159.0.8154.112, which
  is presumably the one run; the section should say so.
* **m3 (line-doc trim changes another entry's meaning).** To fit 12 288 bytes, `docs/lines/transport.md` turns T10's
  "Next: a decision page, not written." into "Next: a decision page." — the trim drops that the page does not exist yet.
* **m4 (order not provable from the rows).** As check 1: rows carry no wall-clock stamp. No action for this row; a run that
  writes its start time into the rows file would make the check mechanical.

Per §Rules of this file, these are doc-wording minors: no fix row; one row gathers them at the end.

## Verdict

Ready to merge: `claude/first-visit-port-hint`, `21c5b8f20` (PR 733), not merged by this row. FIRST-VISIT-PORT-HINT-BUILD
may start from this result.
