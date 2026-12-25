# WKWEBVIEW-PAINT-STEPS-FIX-2-REVIEW: findings (2026-12-25)

Blind (this session wrote none of WKWEBVIEW-PAINT-STEPS, its fixes or their reviews). Read: `claude/viewer-controls-early`
`e5fff3c49` (draft PR 862 into `claude/release-v0`), its four commits since `aedcfc11b`; `claude/app-features-by-route`
`11acd8cbc` and `c2ba6cba6` (FIX-2's two commits there; the branch's tip is `c2ba6cba6`).

## What was checked, and how

1. **B1 closed.** `client/viewer/viewer.js:211`: `showFrame(0)` became `showFrame(view.current)`, the only change to
   `viewer.js` since `aedcfc11b`. `View.show` (`client/view/view.js:129`) posts the slice to the view worker unconditionally,
   so the reader's slice is still asked and painted once the dial settles; `view.current` starts at 0 (`view.js:9`), so a
   page no one stepped shows slice 1 as before. Nothing else in the diff: `early-key-check.mjs`, one line of `docs/lines/client.md`.
2. **Both cases and both mutants rerun** (*measured*), interleaved in a seeded order (seed 122505: fix zero fix zero zero
   after after after fix), `early-key-check.mjs` from `e5fff3c49` each time, only `viewer.js` swapped:
   * fix: **3/3 pass** (default and on-demand: `2 / 8` while held, kept once the slider shows, slice 2 shown).
   * `showFrame(0)` mutant ([`mutants/zero.js`](mutants/zero.js)): **3/3 fail**, on-demand only, `"1 / 8"` once settled.
   * block-after mutant ([`mutants/after.js`](mutants/after.js)): built here from the fix's own `viewer.js`, the awaits'
     block moved back above the controls and `showFrame(view.current)` kept, so it isolates the move (FIX-2 used
     `claude/release-v0`'s file, which also has `showFrame(0)`): **3/3 fail**, both presets, the key ignored (`"1 / 8"`).
   Logs: [`runs/`](runs/). Fixtures: headless Chromium (SwiftShader) in this container, TS client, the 8-slice grey series
   the test packs, `series-server` stopped by `SIGSTOP` to hold the dial; behaviour only, no times.
3. **m1 closed.** Verdict 4's bullet and the owner's paragraph in `probe.md` now say "a change waiting for review (PR 862)"
   and "a fix now waiting for review", each corrected in place with the earlier wording named; no "now fixed" is left in
   `probe.md` or `features-by-route.md`. `docs/lines/app.md`: one line. Nothing else changed in those two commits.
4. **Simpler form.** One argument; nothing simpler gives the behaviour.
5. **Gate, on the scratch merge of PR 862 into `claude/release-v0` (`--no-ff`, no conflict).** Comment budget ok; every
   line doc within 12 288 bytes (`client.md` 12 283); `check_links.py` 3 unresolved, the same 3 as the base. The full
   `scripts/gate.sh` was not run (no WASM transport build in this container, as FIX-2 found). **CI did not run**: 0 check
   runs on `e5fff3c49`.

## Blocker

None.

## Minor (no row of its own)

* n1. `docs/client/design.md:61`'s rule says the early picture "steps at the first key"; it does not say the step is kept
  once the dial settles, which the test now checks. A clause there would make the rule what the test claims.

## Verdict

Ready to merge: `claude/viewer-controls-early`, `e5fff3c49` (PR 862, into `claude/release-v0`, once its gate runs green
where the WASM build exists). Ready to merge: `claude/app-features-by-route`, `c2ba6cba6` (its correction; the branch's
other rows have their own reviews).
