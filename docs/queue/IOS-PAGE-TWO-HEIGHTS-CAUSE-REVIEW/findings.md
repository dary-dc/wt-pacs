# IOS-PAGE-TWO-HEIGHTS-CAUSE-REVIEW: findings (2026-12-27)

Reviewed blind: `claude/ios-page-heights` at `520e2c68f` (PR 1056, into `claude/page-whole-iphone` at `956fa267d`, its
ancestor: the merged tree is the tip). Verdict: **not ready to merge, one blocker (B1)**; fix rows appended.

## What holds

* **Pre-registered.** `fe9b87de3` (the cause's protocol) is an ancestor of `f00b4c807`, the head of the counted run
  52038135017 (created 01:28:41); `bca89c382` (the fixes' protocol) is an ancestor of `83f93b4a3`, the head of run
  52040445224 (created 01:50:31). The workflow ignores `docs/**`, so neither protocol commit started a run of its own.
* **The rows are the artifacts.** Both runs' `ios-page-heights` artifacts (ids 17947961152, 17953970345) re-downloaded:
  `diff -r` against `lab/page-whole/rows/ios-heights-52038135017` and `ios-heights-fix-52040445224` is empty.
* **The numbers recompute** (measured, from those rows), except m1 and m2 below: cause run 10 visits 1179×1998 and 2
  (6th, 9th) 1179×2277, `innerHeight` 759 in every note of all 12, insets 0 + 0 at `DOMContentLoaded` in all 12, the
  first size 393×759 in 11 (the 1st visit 393×666, the resize 34 ms before its start), a size sent after the resize in
  the 10 shorter visits and none in the 2 taller; the shell's safe area and scroll inset 59 + 34 at load, scroll inset
  0 + 0 at the result, 12 of 12. Fixes' run: fix 12 of 12 at 1179×2277, `innerHeight` 852, three visits (rounds 1, 3,
  12) sized 852 then 759; page parent 1179×2556 in rounds 2, 4, 11 and 1179×2277 in 9; shell parent 12 of 12 at
  1179×1998, `innerHeight` 759; 56 of 56 exact in all 36. The mutants are what the workflow says: the page parent is
  `viewer.js` at `956fa267d` (`git diff 956fa267d 83f93b4a3 -- client` is that file only, 3 + / 4 −), the shell parent
  the one `.never` line removed, its application checked.
* **The cause's notes against the code** (*read*, `viewer.js` at `956fa267d`): `view = new View(… size: size() …)` at
  line 103, `await connectView()` at 108, `await pairing` at 110, `addEventListener("resize", …)` at 211; a window
  resize between 103 and 211 is lost. `makeRoom` re-sizes only when a bar's height changes the canvas.
* **The page's mechanism, redone in a second engine** (*measured*, `late.rows`, headless Chromium, 390×760 CSS px,
  dpr 1, the gate's grey-16 series × 3, ts client): a CSS-only change of the canvas's room (`--top` 59 px, `--bottom`
  34 px, as late insets are) 300 ms after the view's start: the parent's last size sent stays 390×706 with the canvas
  at 390×613 and its read-backs 390×706, 3 of 3; the fix sends 390×613, 3 of 3. Behaviour only.
* Viewer unit tests 12 of 12 files pass; `scripts/comment_budget.sh` ok; every line doc under 12 288 bytes (app.md
  9 479) on the merged tree.

## Blocker

**B1. The page's fix fails the viewer's own page check in Chromium** (*measured*, `check.rows`): `client/viewer/check.mjs
--series grey.sbnd --decoder htj2k --client ts`, `--cine` and `--phones` (two of `client/viewer/run_check.sh`'s steps,
the gate's product part), fix and parent interleaved, 2 rounds: fix **4 of 4 fail** `uncaught: ResizeObserver loop
completed with undelivered notifications.`; parent 4 of 4 pass. With no lever at all (`late.rows`, mode `none`) the
fixed page's check stops on the same error before a frame arrives, 3 of 3. *Read:* `lab/viewer/hooks.js` stops a
check on any uncaught `error`; the bar's observer (`watchRoom` → `makeRoom`) sets `--bar` inside a ResizeObserver
callback, which changes the canvas's box, and the canvas, now observed and at the bar's depth, cannot be delivered in
that loop, so the browser reports the loop error (*theory* as to the depth rule, unconfirmed by a trace). The row's
gate ran `--parts lab,native` only (wasm-pack absent) and CI runs no gate on a PR into this branch, so nothing ran the
page check. On iOS the 36 visits ended exact: the phone's tap mode observes the counts, not the bar (*read*, lines 481 and 483 at `83f93b4a3`; that the simulator ran in tap mode is *theory*).

## Minors (one gathering row may take them; none blocks alone)

* **m1.** The table's "the window's `resize` … 100 to 400 ms after load" does not recompute: after the page's
  `DOMContentLoaded` note it is 63 to 702 ms, after the page's time origin 340 to 787 ms; the shell's `loaded` is on
  another clock.
* **m2.** "the shorter ones too sized first at 0 + 0 in 11 of 12 visits": 9 of the 10 shorter (11 of all 12).
* **m3.** "The two taller visits are those where that `resize` came before the page listened" is *derived* (the rows do
  not note when the listener was added; it follows from the code read and the absent size): label it so.
* **m4.** The canvas's observer re-sends the size the view started with at once, 12 of 12 fix visits (`start` then
  `size`, equal), one repaint with nothing new (*theory*: cheap before a frame).
* **m5.** *Theory, unconfirmed:* a change of `devicePixelRatio` alone (a window moved to a screen of another scale)
  changes no CSS box, so the canvas's observer does not fire where the window's `resize` might have.

## Fix rows appended

IOS-PAGE-TWO-HEIGHTS-FIX and IOS-PAGE-TWO-HEIGHTS-FIX-REVIEW (`docs/queue-measure-2026-12-22.md`).
