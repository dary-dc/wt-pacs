# WKWEBVIEW-PAINT-STEPS-FIX-REVIEW: findings (2026-12-25)

Blind (this session wrote none of WKWEBVIEW-PAINT-STEPS, its review or its fix). Read: `claude/viewer-controls-early`
`aedcfc11b` (draft PR 862 into `claude/release-v0`, base `2b7610d05`) and `claude/app-features-by-route` `f28624dd2`
(the correction, against its parent), with the raw rows of run 51711966549 (`probe/51711966549/held.jsonl.gz`).

## What was checked, and how

1. **The correction in place.** Results 4's order 6 line, Verdict 4's *Found* bullet, Results 5's `cleared.log` sentence
   and the owner's paragraph: each old claim kept and marked *corrected in place 2026-12-25*, in the model's form. Against
   the row (order 6, I-app, `500ms`, round 2): the log's first entry at `firstStepAt` shows `1 / 80` with `first picture
   454 ms`, the next (+503 ms) `2 / 80 · …`, `owed` `7 / 80` after seven keys (*measured*, the row). Order 2's two and
   order 6's slice 6 as a later frame shown: as `steps.txt` lists them. **Holds**, but see B1 for "now fixed".
2. **The test and its mutant rerun.** `client/viewer/early-key-check.mjs` on the fix's `viewer.js` and on
   `claude/release-v0`'s (the block after the awaits: the mutant), interleaved fix/base, five rounds: fix **5/5 pass**,
   base **5/5 fail** ("1 / 8" left at "1 / 8"; in round 2 the base also showed a page error, frame 4's kept copy refused
   while the server was stopped). Logs: [`runs/`](runs/). Fixtures: headless Chromium in this container, TS client, the
   8-slice grey series the test packs, default preset; behaviour only.
3. **The moved block, handler by handler.** `losslessEl.onclick` and the `l` key: the button stays hidden until
   `exactConnected`, so neither acts early. `show`/`showFrame`/`status`: use `view`, `follow`, `shown`, `progress`, all
   declared above; no top-level `const` or `let` is declared after the awaits (no temporal dead zone). `toggleCine`,
   `display`, `zoom`, `reset`, the keys, wheel, pointer drags (`dragFrom` reads `shown`), `touchOn`, `contextmenu`,
   `resize`: none uses `pair`, `connectExact` or the exact series. **No moved handler needs the awaits.**
4. **What stayed after the awaits.** `if (preset.decode === 1) showFrame(0);` assumed no reader had stepped yet. See B1.
5. **Simpler form.** The move adds nothing; it is the simplest. B1's fix is one argument.
6. **Gate.** `scripts/comment_budget.sh` on the three changed code files: ok. `check_links.py`: 3 unresolved, the same
   3 as on `claude/release-v0` (none of the branch's). `docs/lines/client.md` 12 281 bytes (limit 12 288). The full gate
   was not run here (no WASM build in this container, as the fix row found). **CI did not run**: no check run on
   `aedcfc11b` (PR 862 into `claude/release-v0`).

## Blocker

**B1. In the on-demand preset, the preset of the very case found, a step taken early is undone when the dial settles.**
Order 6's page ran `on demand` (its row's status line). There the view paints frame 0 from the store by itself, and
after the awaits `viewer.js:211` runs `showFrame(0)`. Before the fix an early key was ignored; with the fix it moves the
view, and then the page moves it back to slice 1 without any input. *Measured*, this review's probe
([`ondemand-probe-1.mjs`](ondemand-probe-1.mjs): the test's fixture with `?preset=on-demand`, the server stopped on the
reload, one right arrow, the server continued), interleaved twice:

    fix:                      held, after one key: "2 / 8 · …"   after the dial settled: "1 / 8" slider 0   (2 of 2)
    fix, showFrame(view.current): held, after one key: "2 / 8 · …"   after the dial settled: "2 / 8" slider 1   (2 of 2)

and with two keys ([`ondemand-probe.mjs`](ondemand-probe.mjs)): fix `"3 / 8 · …"` then `"1 / 8"`; base `"1 / 8"` then
`"1 / 8"`. So the fix does not give WKWEBVIEW-PAINT-STEPS-FIX's *Decides* ("a first picture shown early can be stepped
at once") in the preset where it was found, the test (default preset) cannot see it, and the correction's "now fixed in
the viewer" (Verdict 4, the owner's paragraph) does not hold yet. Fixtures: headless Chromium here, TS client, 8 grey
slices; behaviour only. Fix row appended: WKWEBVIEW-PAINT-STEPS-FIX-2 and its review.

## Minor (no row of its own)

* m1. The owner's paragraph and Verdict 4 say "now fixed in the viewer"; PR 862 is a draft, not merged. "fixed in a
  change waiting for review" would be true.

## Verdict

`claude/app-features-by-route` `f28624dd2`: the correction holds against the rows; its "fixed" wording waits on B1.
`claude/viewer-controls-early` `aedcfc11b`: not ready to merge until B1. **Fix rows WKWEBVIEW-PAINT-STEPS-FIX-2,
WKWEBVIEW-PAINT-STEPS-FIX-2-REVIEW.**
