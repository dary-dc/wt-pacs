state: done
started: 2026-12-03 15:11 UTC
heartbeat: 2026-12-03 15:39 UTC
by: kNmYuXGp
outputs: claude/scroll-feel 3701b18df (from claude/eval-release c5b811b9b; never to merge, no PR); docs/scroll-feel/README.md (the owner's page), lab/scroll-feel/check.mjs, docs/scroll-feel/mutants.md, docs/scroll-feel/rows/
## Resume
Done. Nothing owed: the brief asks for no review and no timing.
## Result
1. `?scroll=newest|every|close|nearest` (and `?lag=`, 150 ms) in `client/view/controller.js` (`#target`, `#path`, `#stepped`), for
   the wheel, the keys and the slider; `newest` is the release's behaviour. The label names the slice painted, `hand at N` beside it.
2. `close`: every slice while the slices left take no longer than the lag at the measured pace of paints; past that, a stride
   that keeps within it; the hand still for 100 ms, the slice under it at once. `every` and `close` ask the path to the hand first.
3. The phone's pace on a laptop: `?opts={"decodeAtLeastMs":135}`, VIEW-FEEL's decode floor (its patch, applied here).
4. Checked in headless Chromium from the page's own log of hand moves and paints (`lab/scroll-feel/check.mjs`), each mode by
   keys, wheel and slider, `--fill 0` and `1`: green; six mutants each fail it by name (`docs/scroll-feel/mutants.md`).
5. Seen in the check (crafted series, floor 135 ms, `--fill 0`, keys at 35 slices/s, 30 slices): `newest` painted 1 slice,
   the last 283 ms after the hand stopped; `every` 30 of 30, the last 614 ms after; `close` 4, 292 ms; `nearest` 22 distinct,
   292 ms. A slider jump of 30 under `every`: 1.4 s to reach the hand. Check numbers, not a measurement of feel.
6. `scripts/gate.sh --quick --no-browser`: GATE OK in 428 s on 3701b18df (browser steps, nginx and ingest skips as listed there).
   Fixtures: one 160 x 160 16-bit grey frame x 60, software WebGL in a cloud container; no phone; `dbts_b1` only in the
   owner's page; no ultrasound clip. Wrap-around walks the series under `every` and `close` (a known oddity).

For the owner: when you scroll faster than slices can be decoded, the release paints only the slice under your hand once
it is ready and skips the rest. This build lets you feel three other answers side by side: show every slice in turn (the
picture trails your hand), show every slice only while it stays within 150 ms of your hand and skip evenly past that, or
always show the ready slice nearest your hand. The label now says which slice you are looking at and where your hand
is, so a trailing picture is never mistaken for the one asked. `docs/scroll-feel/README.md` on `claude/scroll-feel` has the
commands for the laptop and the phone, what to do with your hand, and a table to fill in. On the check's dummy series at
the phone's decode pace, `every` reached your hand last (0.6 s after a fast key scroll, 1.4 s after a slider jump) and
`newest` and `close` first (about 0.3 s): that is the trade the trial is about. No decision is asked; your notes decide O1.
