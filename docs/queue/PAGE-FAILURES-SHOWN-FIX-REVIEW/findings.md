# PAGE-FAILURES-SHOWN-FIX-REVIEW, 2026-12-25 (blind: this session wrote none of the work)

Reviewed: `claude/page-failures-shown-fix` 44df77d45 (fixes at eb4a213ea, then `claude/release-v0` 9c7399ff8 merged in),
draft PR 903 into `claude/release-v0`, against PAGE-FAILURES-SHOWN-FIX's brief, fixes (1) to (8). Not merged (the row's rule).

Fixtures and limits: one Linux container, 4 cores, node 22.24.0, Playwright's Chromium, SwiftShader (software GL); the
check's own series (3-frame grey HTJ2K, one frame 200 bytes of `0x55` or a wrong digest; the depth-cut AV1 view); the
`series-server` and `pack-series` built from 44df77d45 serve both trees. Behaviour only; no phone, no Safari, no Firefox,
no real GPU. Load: 8 shell busy loops on the 4 cores. No transport WASM build here: `scripts/gate.sh` stops at its
prerequisites and was not run (nothing installed).

## Blocker

**B1. CI's gate is red on PR 903's head and the fix's Result says it did not run.** Run 51822733032 (`gate`,
`pull_request`, 44df77d45, 17:35–17:38 UTC, before the row ended at 17:44): `gate (product)` fails at
`scripts/check_links.py`, 2 unresolved:

```
PATH docs/client/evidence/what-the-page-shows-on-failure.md:4: `docs/what-the-tests-reach.md`
PATH docs/client/evidence/what-the-page-shows-on-failure.md:17: `lab/coverage/browser-coverage.cjs`
```

Both paths are on other branches (PR 876's, PR 858's) and came with PR 883 (a1b11bc48), not with the fix; PR 883 had no CI.
The gate stops at that step, so none of the product part's tests or browser checks ran on CI. `claude/release-v0`
9c7399ff8 is green on every check. Fix: name the commit beside each path (the form `check_links.py` accepts,
`HISTORICAL`), push, and read CI's whole gate on the new head.

## Major

**M1. `client/transport/downloader.test.mjs` fails under load on PR 903's head, as on `claude/release-v0`'s tip: fix (8)'s
"20 of 20" holds for eb4a213ea only (measured).** Under 8 busy loops, 20 of 20 runs on 44df77d45 failed (run alone, one
after another), each with three `FAIL a world left a decoder owing a frame: decoder 1 answered nothing in 10000 ms (lost 2
times)` lines, the guard `claude/release-v0` brought in (PR 893). Interleaved, same load, 5 each
(`downloader-loaded-interleaved.tsv`): 44df77d45 5 of 5 failed, `claude/release-v0` 9c7399ff8 5 of 5 failed, eb4a213ea
0 of 5 failed; each run 13–15 s. Unloaded, 44df77d45 passed 3 of 3 in 12.1–12.2 s. So a world on the release's side still
leaves a decoder owing a frame (theory: one of the release's newer worlds; not traced here); it is not this fix's change,
but the PR carries it and its Result quotes (8) as solved. A same-day action: find the world, answer what it owes, as
`answerAll` does; check by 20 loaded runs on the PR's head.

## Minor

**m1. One mutant survived (measured, `mutants.log`).** Of 15 own mutants, 14 fail a test. `controller.js` `#progress`
without `this.store.withheld.has(this.#whole(i))` fails nothing: a level series whose whole frame is refused (the refusal
withholds `n + i`, the fill lists `i`) is the arm, and no test makes it. Removed, such a fill never ends (fix (3)'s bug,
on the level path). A controller test: a level series, its whole refused, the fill ends with `failed: 1`.

**m2. Reading (5) names the series only inside a URL and an HTTP code.** `error: refused: http://…/series/absent/metadata
answered 404` is right and has no page error, but a reader reads a fault, not "this series is not on this server"; on a
phone the page is black (PAGE-REFUSAL-SEEN, queued, puts the refusal's reason over the picture: its words matter there).
Added to PAGE-REFUSAL-SEEN's brief, not a fix row of its own.

## Claims rerun (measured)

* `client/viewer/failure-check.mjs` on 44df77d45: passes at 412 px (touch) and 800 px. The same check (and
  `lab/viewer/check-page.js`) on `claude/page-failures-shown` 0a6d99cc0: 20 asserts fail, as the fix's Result says.
* `series-check.mjs`, `level-check.mjs`, `early-key-check.mjs`, `finger-check.mjs` on 44df77d45: level, early-key and
  finger pass. series-check exited 1 once, beside the loaded downloader runs, and passed alone after them (behaviour
  under load, not traced).
* The gate's 42 node test files (`run 1 node …test.mjs` in `scripts/gate.sh`): 42 of 42 pass, beside the loaded runs.
* Comment budget and the line-doc size: green on CI (run above).

## Scope and form

Nothing outside the brief: `htj2k.js` (one try around the decode), `controller.js` (`#progress`, two emits, the reason's
order), `view-worker.js` and `view.js` (a `restored` event), `head.js` (the three catches in one place), `screen.js`,
`viewer.js`, `index.html` (the mark's class and width), the checks' allowance dropped, the evidence, `design.md`'s two
lines, the line doc. Each fix is one change where the text is made; `refuse()` returning a promise that never settles
replaces the throw and removes the checks' `refused:` allowance, the simplest form found. The merge's resolution in
`viewer.js` keeps the release's `ended` handler beside `restored`.

## How each reading reads on the page (measured, screenshots here)

1. A refused codestream: `NOT SHOWN — undecodable: the decoder refused the codestream` over the picture at 412 px and at
   800 px, and the same at the status line's end (`1-refused-412-touch.png`, `1-refused-1920-bar.png`). Reads right.
2. Frames from 1: `error: frame 1: …` beside `frame 1 of 3` and the number `1 / 3`. Reads right.
3. The fill's end: `fill 91 ms, 1 failed`. Reads right (`2-3-failed-check-412-touch.png`). The failed check's mark,
   `NOT EXACT, not shown — htj2k gave X, not Y; htj2k gave X`, no longer reads as "X, not shown"; the second digest
   alone is still terse.
4. The painter's loss: `error: worker: painter: the WebGL2 context was lost` while lost, gone once the picture is back
   (`4-painter-restored-412-touch.png`). Reads right.
5. A dialling link to an unserved series: see m2 (`5-dialling-unserved-1920.png`; `5-dialling-unserved-412-touch.png`
   black).

ready to merge: no — B1 and M1 first: PAGE-FAILURES-SHOWN-FIX-2 and its review appended.
