state: done
started: 2026-12-06 01:17 UTC
heartbeat: 2026-12-06 01:23 UTC
by: cKaQUfzJ
outputs: claude/modes-one 2777f28a0 (docs/design/modes.md, docs/lines/client.md), draft PR 497 into main; MODES-ONE-REVIEW appended
## Resume

Claimed. Next: inventory every mode and switch that chooses how frames are fetched (main, claude/release-2026-12-04,
claude/window-v1), the window's claim stated formally with sourced, labelled theory, then MODES-ONE-RUN's pre-registered protocol.

2026-12-06 01:19 UTC: read Amendments 9-23, docs/design/window.md (claude/window-v1), ask-model.md §12, WINDOW-V0-TIMED's summary (its F arm is
on demand, measured beside P and V), the relay's forms. A read-only inventory of every fetch mode in the release's code is running.
Branch claude/modes-one made from main ab2cc0fb0, nothing pushed on it yet. If resumed: redo the inventory (viewer.js, controller.js,
downloader.js, lab/viewer/levers.js), then write docs/design/modes.md.

2026-12-06 01:23 UTC: done. Nothing left to resume.

## Result

* `docs/design/modes.md` on `claude/modes-one` (`2777f28a0`, draft PR 497 into `main`): theory and a pre-registered protocol; nothing built.
* Claim: the fill is the scroll window with the memory window ≥ the series; on demand is the window at W = 1, T = 0 (theory).
* Read in code at `claude/release-2026-12-07`: the fill has no code of its own; `?fill=0` ~8 product lines (the downloader never
  branches on it) and many checks; `?window=v0` ~95 product lines, ~260 test lines; the exact series asks through `ask`, not `?fill=0`.
* Ultrasound: both clips fit the memory window (515 ≤ 1 024, 21 ≤ 1 155, derived): the default is the fill; only on demand differs.
* Theory: on demand loses read through, turn, burst and cine (×2-4 a step on a slow link, derived); wins bytes and a far jump (out of scope).
* Measured before (WINDOW-V0-TIMED, one host): on demand ×0.66-0.74 on a far jump into a held series; the cause named is the
  window's decoders not taking the reader's frame first, so §6.5 re-checks any on-demand win with that fixed (arm H).
* MODES-ONE-RUN: arms P, AA, F, V, H; cells read through, turn, burst, cine, exact press; CLEAN/LTE/LOSS; `dbts_b1` g1 and g8,
  `usb_cine_long`, `uscine_crc1`; 15 runs (9 on CLEAN); no far jump. Fixtures' limits: one DBT volume, no sound breast cine,
  no clip larger than memory, one cloud host with software decode.
* Owed: MODES-ONE-REVIEW (appended), then the run. Nothing removed: the owner decides on the run.

In plain words: the viewer has three ways to fetch slices, and this page argues they are one rule with two dials (how many
slices stay decoded around you, how far ahead it downloads). For ultrasound that is already so in the code. For DBT the only
real questions are whether the "on demand" switch still earns its place (in theory it is slower at every way of reading) and
whether downloading ahead should be on. The page writes the test and its pass mark before anyone runs it.
