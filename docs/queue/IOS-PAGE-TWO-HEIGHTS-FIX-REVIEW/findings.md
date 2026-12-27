# IOS-PAGE-TWO-HEIGHTS-FIX-REVIEW: findings (2026-12-27)

Reviewed: PR 1056, `claude/ios-page-heights` at `5a86a3a21` into `claude/page-whole-iphone` (`956fa267d`); the fix is
`63b7f8726`. Blind: this session wrote none of the work. **No blocker. Ready to merge: claude/ios-page-heights, 5a86a3a21.**

## What changed in code

*Read.* Since `83f93b4a3` the only product change is `client/viewer/viewer.js`'s `makeRoom`: its write of `--bar` or
`--counts` wrapped in one `requestAnimationFrame` (2 + / 1 −, a one-line comment). Nothing in `client/`, `server/` or
`common/` changed after `63b7f8726`; the later commits are the evidence page, rows and the line doc. `#view` and `#bar`
are both children of `<body>` (`client/viewer/index.html`), so the comment's "at the bar's depth" is right as read.

## The page check, rerun (measured)

Fixtures: headless Chromium (Playwright's), SwiftShader, this container; the gate's grey-16 series ×3 packed here; the 12
steps of `client/viewer/run_check.sh` this container runs (the ts client; the wasm client's 2 need wasm-pack, absent;
the cross-codec arm and Firefox are skipped by the script itself). Arms `viewer.js` at `83f93b4a3` (parent) and at
`63b7f8726` (fix), interleaved, parent first in round 1, 2 rounds (`pagecheck.sh`, `page-check.rows`).

| arm | pass | fail | the loop error |
| --- | --- | --- | --- |
| fix | **24 of 24** | 0 | in none |
| parent (= the fix's mutant: the write back inside the callback) | 10 of 24 | 14 | in all 14 fails: `--cine`, `on-demand`, the three `--strip`, `--phones`, `--cine --tabs`, each round |

The fix row's counts (fix 24 of 24, parent 10 of 24, the error in 7 steps each round) reproduce exactly.

## `late.mjs`, with a mutant (measured)

The cause review's `late.mjs` (mode css: `--top` 59 px and `--bottom` 34 px set 300 ms after the view's start; 390×760
CSS px, dpr 1). Arms: the fix; the mutant, the fix without its canvas `ResizeObserver` line. Interleaved, 3 rounds
(`late.rows`). Fix: the last size sent is the canvas's box, 390×613, **3 of 3**; mutant: only `start 390x731` sent,
0 of 3. 3 of 3 frames exact in all six. Behaviour only.

## The iOS run, reread from its artifact (measured)

Run 52070117254 (`ios-page-heights.yml`, head `136a80a61`, created 06:39:43Z, success); the protocol `366c0838e`
committed 06:22:20Z, an ancestor of the head, so pushed before the run. Artifact 17966347135 downloaded again: its 73
files are byte-identical (sha256) to `lab/page-whole/rows/ios-heights-loop-fix-52070117254/`. Recount (`ios-recount.txt`):
fix 1179×2277 in 12 of 12 with `innerHeight` 852; page parent 2277 in 8, 2556 in 4; shell parent 1998 in 12 of 12 with
`innerHeight` 759; 56 of 56 exact and `errors` empty in all 36. Arms interleaved by a per-round seed, as the order of the
visits' first events shows. At `136a80a61` `viewer.js` is the fix's (no code changed between). The evidence page's table
and the fix row's Result match.

## The simpler form, looked for

(b), taken, is the smallest diff. (a), the canvas in CSS flow beside the bar and the counts, would remove `makeRoom`,
`watchRoom` and the two variables (about 8 lines of `viewer.js`), but `--base`/`--edge` place seven absolutely positioned
elements in `index.html`, so it is a layout rewrite that `check.mjs --phones` would have to re-prove: structural
(`CLAUDE.md`: propose first), not a blocker here. (c) adds an observer's worth of code. No form found that removes code
without that rewrite.

## Minors (no fix row: the queue's rule gathers them at the end)

* m1 (*theory*): a write in `requestAnimationFrame` waits while the tab is hidden; nothing is painted then, and the canvas's
  observer resizes the view when it lands. No change asked.
* m2: the fix row's m4 kept (the observer's first call re-sends the start size, one repaint): agreed, not a defect.

## Not run here

The gate's product part (`gate.sh --quick` here stops at its prerequisites, `gate.log`: the WASM transport needs wasm-pack, absent; comment budget and the viewer's `*.test.mjs` pass), the wasm
client's two page-check steps, Firefox, and anything on iOS (read from the artifact only). CI does not gate PRs into
`claude/page-whole-iphone`. The merge onto `claude/page-whole-iphone` is clean in a scratch tree, and every line doc there
is within 12 288 bytes.
