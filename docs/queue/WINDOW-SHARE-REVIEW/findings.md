# WINDOW-SHARE-REVIEW: findings on PR 573 (`claude/window-share` at `1f31db5b9`)

Read 2026-12-18 18:00-18:05 UTC by a session that wrote none of it, against the brief in
`docs/queue-release-fixes-2026-12-18.md` §WINDOW-SHARE and `docs/queue/WINDOW-SHARE.md` (its Timing rule and the Decision).
Not merged: one blocker.

## B1 (blocker): any step against the direction is taken as a one-step turn

`client/view/controller.js` `show()` sets `#turned = sign !== #lastStep` whatever the step's size, and `#parts()` then
passes the last want's decoded groups as `held`, which `wantOrder` puts first, before anything near the reader. The
code's comment, `asking-policy.md`, `design.md` and the glossary all say *a turn of one step*. A jump against the
direction (the slider dragged back, `Home`, or the cine loop's wrap from frame n-1 to 0, which `show` reads as a step
of -(n-1)) is not one step, and keeps the old place's window for two wants: the jump's and the next step's, which
turns again.

*Derived* (`sim.mjs` here replays `show()` and `want()` over the branch's own `wantOrder` and `decodedCount`;
`jump.txt`): g 1, window 15, n 60, forward 20..26 then a jump to 5. This branch's want at 5 decodes frame 5 and the old
22..35; at 6, 5, 6 and the old 22..34; only at 7 does it move (13 frames new). The release at 5 decodes 0..14 at once.
At g 8, window 32, forward 40..43 then a jump to 3: this branch keeps groups 4..6 for two wants, and the release asks
groups 0..3 at the jump. So the first two steps after a backward jump wait on the network where the release had them
asked already, and the far old window stays decoded. Not in the timed cells (none jumps), so not measured.
*Fix, simplest first:* a turn is a step of one frame (modulo n) against the last; a longer step clears it as the same
direction does. A unit test: a forward run, a jump back of more than one frame, the next want's window around the new
frame, at g 1 and g 8, mutated.

## The timed rows, re-read

`legs.py` here, written apart from `summary.mjs`, from `lab/window-share/rows/share.jsonl` (300 visits, none void;
`legs.txt`): every median matches `summary.txt` within 1 ms. The one leg past the rule is the same, g 8 STOP's forward
leg, P 1812, A/A 1894, B 1998 ms, x1.103 against 1.100. My reading agrees with the Decision: a tie, no blocker by itself;
the next nearest is g 8 L12's last leg at x1.098, and at g 8 B and A/A both sit above P on five of L20's six legs, so the
G 8 spread is the arms' noise, not the share. Fixtures as the row's: one DBT volume, the LTE relay, W 15, software
decode, ten visits an arm, headless Chromium.

## Checked, no finding

* The share: `owedBehind(w) = floor((w + 1) / 4)` gives one behind from a window of three groups and three ahead
  for each one behind past it; a side that ends gives its share (the loop takes the other side when one is empty).
* The tests: `controller.test.mjs` and `presets.test.mjs` pass. My own mutants, each caught: the share at 2 (2 fail),
  the direction set on every step (2 fail), the held groups never passed (3 fail).
* The docs say one-step turn throughout; they are right once B1 is fixed.

## Minor

* m1: the brief asks the Decision into `ask-model.md` §15 in the merge; it is not there yet (the fix or its review adds it).
