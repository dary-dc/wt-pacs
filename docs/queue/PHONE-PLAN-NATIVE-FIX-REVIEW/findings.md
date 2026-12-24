# PHONE-PLAN-NATIVE-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `docs/queue/PHONE-PLAN-NATIVE/page.md` as corrected at ledger
`2341b189f`, against `docs/queue/PHONE-PLAN-NATIVE-REVIEW/findings.md`, 2026-12-24. Attacked first, as the brief asks:
whether B1's corrected cell can still count a round with every wanted frame on the phone at the loss. Read at the page's
pins: `claude/release-v0` `c5089e005` (`client/viewer/telemetry.js` `reportOf`, `client/view/controller.js` `telemetry()`
and `#have`, `client/viewer/viewer.js` the report button, `lab/phone/viewer_cells.py` `SEEN`, `FILL_VIEW_JS`,
`lab/devices/phone_net.py`); cell S's rows (`docs/phone-rows/raw/2026-12-22/phone-sitting-1/viewer-switch-0318beb2d.jsonl`,
one S23, home Wi-Fi, 10 pairs); `docs/queue/PHONE-SITTING-1-READ/read.md` l. 18–21; and the cell's pre-registration
already pushed by PHONE-SWITCH-FRAMES-OWED, `docs/client/evidence/frames-owed-at-a-network-loss.md` at `4a952a94b`
(20:56 UTC, before the fix's 21:05) on `claude/phone-switch-frames-owed`. Labels: *stated*, *measured* (a row), *derived*,
*theory*. Nothing was run.

## Blocker

**B1. Yes: the corrected cell can still count such a round. Its void rule reads `held`, which counts frames decoded, not
frames arrived; and its timing figure is the decode's, not the link's.**
* *What `held` is* (*stated*, the code): the report's `view.held` is `t.have` (`telemetry.js`: `held: t.have`), and
  `#have()` is "the fill's frames here", those of the fill `this.store.has(...)`, the store of decoded frames
  (`controller.js`; the strip's legend: "3 decoded and held, 2 kept coded on the device"). A frame whose bytes are on the
  phone and waiting for its decoder is not `held`. So a round whose whole window has **arrived** before the loss, with one
  frame or more still decoding, has `held < window` at every poll and is **counted valid**: the case the row repairs.
* *How likely* (*measured*, cell S's *nearby* pairs 1–9): mean decode 112–125 ms a frame (`view.decodeMs.view`), mean
  wire time 77–119 ms a frame (`downloadMs`); the window `held` 0.73–0.94 s after the first picture, about 80–100 ms a
  frame for the nine after it, the decode's pace, not the link's (*derived*). At 11.05 MB/s the 7.4 MB window needs 0.67 s
  from its first byte, which comes before the first picture (*derived*, the findings' own figures): the bytes are in some
  time before 0.67 s after the first picture, **by an amount these rows cannot give** (no arrival time, *the read* §2 a).
* *The figure the timing rests on.* "The loss then falls about 0.37–0.41 s after it, inside the 0.73 s of the fastest
  window" sets the loss against `fillView.at`, which is the fill report's `view.at` (`FILL_VIEW_JS`), taken when the status
  line shows `fill N ms` (`SEEN`): the window **decoded**, not arrived. So "inside the window" is not shown for arrival;
  with the first picture seen by a DOM observer and the disable then issued over adb from the host, it may well not hold
  (*theory*).
* *The gap.* "The last poll before the loss" is up to about 100 ms before it; a window that completes in that gap is
  counted valid. And the polls are on the page's clock while the loss is on the phone's wall clock (`phone_net.py`:
  `logcat -v epoch`, `ip -timestamp`; its clock rows "good to half the spread"), a join the page does not name (*the read*
  joined the two only through one measured lag).
* *And it is not the pre-registered design.* The page says B1's design is "to be pre-registered by PHONE-SWITCH-FRAMES-OWED
  before any counted run"; that page was pushed at `4a952a94b` before the fix and reads arrival, not decode ("its `held`
  counts frames decoded into the store", *stated* there): void when `window ≤ linkFrames` or when the owed bytes
  (`view.linkOwed`, a field it adds) could have come before Wi-Fi went. It keeps the `2 × r × t` argument the page calls
  removed, issues *nearby*'s command as the walk starts, and takes the loss as the command's return + 0.31 s, not the
  phone's own events. Two designs for one cell, and the file's rule runs the pushed one as written.

*Simplest fix:* the page's B1 stops restating a design: it points at the pre-registration (`4a952a94b` §2–3) as the cell,
keeps its *Decides*, outcomes and M1's recovery and margin as what the cell must report, and lists, for
PHONE-SWITCH-FRAMES-OWED-REVIEW, each point where the review's B1 form differs (the loss read in the phone's events,
polls through the loss, the command at the first picture). Its "inside the 0.73 s" is restated as the decode's time, and
its void rule, if one stays, reads arrival (`linkFrames` or `linkOwed`), at the last read before the loss **and** the first
after it, with the clock join and its error named. What it removes: the page's own void rule and timing, a second copy of
a pushed protocol.

## Major

**M1. The margin at the loss counts decoded frames.** "(the window's first frame not held − the cursor) × 0.937 s": a
frame on the phone but not yet decoded still paints with no network, so the margin is understated by every arrived,
undecoded frame. Read the first frame not **arrived** (`linkFrames`, or the window less `linkOwed`), or say the margin is
decoded frames only.

## Minor

* **m1.** Each poll of "the report's `view`" is a click of the report button: a fresh `view.telemetry()` through the view's
  worker, a report built and serialised to a blob (`viewer.js`, `viewer_cells.py` `report()`). Ten a second during the very
  fill measured is load the page does not weigh (*theory*); the pre-registration reads once, on a DevTools connection of
  its own.
* **m2.** B's 245–275 min: its parts give 245 (B1 55 + B3 190; B2 none); the upper 30 min is not derived, as in the first
  version's 150–180.
* **m3.** For PHONE-SWITCH-FRAMES-OWED-REVIEW, not this page: the pre-registration still says "about two groups of 8, about
  7.4 MB" (the findings' m1), and its rule 5's 44.2 Mbit/s ("the fastest rate this phone has shown") and 0.31 s (one switch,
  battery saver on, *the read* l. 18–21) are the two numbers that, if the phone runs faster or loses Wi-Fi later, still let
  a round count with the window in.

## Closed and holding

B2 (A3's table: a kill counted as refuting, 2.5 × refutes with its reason, the second series named with its limit), M2
(A4's WebView `crossOriginIsolated` a result), M3 (`F` beside `D1`, the rules run as written), M4 (the five items placed or
dropped), M5 (V dropped with its reason), m1–m4 of the first review: each read against its finding and holds. Totals
recomputed and hold: A 30 + 35 + 90 + 60–100 + 15 = 230–270 min; A, B, C 565–635 min (9.4–10.6 h), with R 10.1–11.3 h;
GB 0.05 + 5.45 + 3.5 = 9.0, + 5.5 reruns = 14.5, + R 0.5 = 15.0, 9.5 under 24.5; B with 0-RTT 6.65; four N arms at 1.2 GB
(the 12-23 sheet §N: two arms, 2.4 GB). Nothing outside the page changed in `2341b189f`.

## Verdict

One blocker (B1), M1, m1–m3. Not ready to hand to the owner as the phone's order. Fix row PHONE-PLAN-NATIVE-FIX-2 and its
review appended. The build is not held up: PHONE-SWITCH-FRAMES-OWED's own rule reads arrival; m3 is passed to its review.

## For the owner, in plain words

The corrected plan still had a hole in its main network test. It decided whether a round counts by looking at how many
pictures the phone had *finished decoding*, not how many had *arrived*. On your phone decoding is the slow part: all the
data can be on the phone while a picture or two is still being decoded, and the plan would have counted that round as
"pictures still on the way" when nothing was. The timing it used to argue the cut lands early enough was also the decode's
time, not the network's. The row actually building this test had already written a better rule that counts arrived
data, so the fix is small: the plan should point at that rule instead of keeping its own different copy. Everything
else the first review asked for was fixed and the totals add up.
