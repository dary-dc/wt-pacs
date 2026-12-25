# FINGER-SCROLL-CELL-REVIEW: findings (2026-12-25, blind)

Reviewed: `docs/client/evidence/finger-scroll.md` §6 and `docs/lines/client.md` on `claude/finger-scroll-cell` `0831b5ab8`
(draft PR 916 into `claude/release-v0`), against the brief and its Result. This session wrote none of it.

## Checked and holding

* The brief's list is all there: the decision (`SLICE_PX`, 4 / 8 / 16), outcomes K F C S N and what each leads to, the three
  measures (slices a stroke, overshoot on a stop, the frames the window must hold), the two series, the seeded order, the
  owner's hand alone, about 30 min. Nothing is run, so nothing can precede the page.
* The seed's script, copied out of §6.4 and run (`python3 -I`, 3.13.18), prints §6.4's 12 lines exactly.
* Code claims read at `0831b5ab8`: `export const SLICE_PX = 8;` (`client/viewer/touch.js:4`, the `sed` pattern matches);
  steps `[atMs, frame, waitMs]`, `stepsLeftOut`, `MOST_BYTES = 16 * 1024`, `MOST_STEPS = 2048` (`client/viewer/telemetry.js`);
  the status line's `fill … ms` / `filling` (`client/viewer/viewer.js:472`); `memoryWindow` = 256 MiB over a decoded frame
  (`client/view/controller.js:81`): `usb_cine` 1 024, `dbts_a1` 65 (4 076 940 B a frame, `docs/FIXTURES.md`), recomputed;
  `--reports` on the series server (`server/src/transport/server.rs`).
* §4 item 2's correction in place matches `touch.test.mjs` ("lifted, it shows the rest the hand covered and stops", the
  settle reaching 110 from 100 after three refreshes) and keeps the old words quoted.
* P3's thresholds recomputed: 60 slices/s at 60 Hz is 240 / 480 / 960 px/s at 4 / 8 / 16.
* Merged onto `claude/release-v0` in a scratch tree: no conflict (the branch already contains its tip); `docs/lines/client.md`
  12 287 bytes, every line doc within 12 288. CI on PR 916's head `0831b5ab8`: gate (product), gate-passed, parts, deploy
  green (read by `gh api`). The gate was not run here: a docs-only change, CI's run is the check.

## B1 (blocker): the series' ends hide overshoot, unequally across arms

The *precise* bar reads each stop's overshoot past its target and whether it ends on it. The slider clamps at the first and
last slice (§4 item 3), so a target at or next to the end in the direction of travel cannot be overshot: it ends on its
slice whatever the hand does. Recomputed from §6.4's table (room = slices past the target before the end, in the travel
direction from the stop before):

| series, arm | far stops' room | stops with room ≤ 1 |
| --- | --- | --- |
| `dbts_a1` A | 13, 3, 2, 1 | 2 |
| `dbts_a1` B | 15, 9, 1, 0 | 2 |
| `dbts_a1` C | 2, 1, 18, 0 | 3 |
| `usb_cine` A | 29, 10, 14, 6 | 0 |
| `usb_cine` B | 5, 1, 10, 2 | 2 |
| `usb_cine` C | 2, 8, 21, 1 | 1 |

On `dbts_a1` arm C, three of four far stops can overshoot by at most 2, 1 and 0, so its far median is at most 1.5 whatever
the hand, and three of its 12 stops end on target by the clamp. Arm A on `usb_cine` has no such stop. Which px gets the
lenient draw is `arms.json`'s chance, so the bar that decides K against F can pass an arm by its targets, not its step.
*Derived* from the table, nothing run. Simplest fix: draw every target at least M slices from either end (M above P2's
widest predicted overshoot, e.g. 8: `dbts_a1` then spans 9..48, 39 slices), and give the three arms of
one series in one round the same targets, in a seeded order of their own if learning is a concern; regenerate the table
from the same seed's new script; nothing else in §6 changes. The script must then make a far stop possible: from
slices 19–38 of 9..48 none is 30 away (the draw as written has the same hole from slices 27–30 of `dbts_a1`,
and missed it by its seed), so a far is drawn only where one exists, the bands' counts kept.

## Minors (none blocks)

* **m1.** §6.2's window paragraph names `dbts_b1`'s 26 MiB frames with W = 9; `dbts_b1` is 50 × 2560×3328, 16.25 MiB a
  frame, W = 15 (`ask-model.md` §15). 26 MiB, W = 9 and the 80–100 ms decode are `dbts_b_max`'s
  (`memory-window-by-device.md`, Fixture and P5). The 12 slices stand for `dbts_b_max`; for `dbts_b1` (A ≈ 10 or 11) the
  same formula gives about 17–19. It decides nothing here.
* **m2.** The outcomes are not exhaustive: 8 fails *precise* on a series, 16 fails a bar somewhere, 4 meets both on both,
  falls in none of K F C S N. An ordered rule (the first that applies, else N) or "the arm that meets both on both" closes it.
* **m3.** §6.3 says `arms.json` maps the letters "to px and ports"; its command writes px only, and the three dev-server
  lines (ports, `--bind`) are not given (the sitting's viewer driver has them, `lab/phone/run_test.mjs` at `a684cfa5a`).
  The blinding holds only if whoever starts the three servers is not the rater, or the ports are drawn into `arms.json`.
* **m4.** Trials are split at gaps of 1.5 s; a hesitation of 1.5–3 s inside one stop splits it and shifts every later
  stop's target in that block. Map trials to the sheet's lines by the rest (3 s) or flag a block whose trial count is not 8.
* **m5.** `docs/lines/client.md`'s "on a GPU and a phone" became "on a GPU, a phone": a wording trim to fit 12 288 bytes,
  outside the brief, harmless.

## Verdict

Not ready to merge: B1. Fix row FINGER-SCROLL-CELL-FIX and its review appended to `docs/queue-measure-2026-12-22.md`;
the sitting's line now waits on the fix's review.
