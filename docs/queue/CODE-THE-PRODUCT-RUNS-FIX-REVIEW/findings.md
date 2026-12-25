# CODE-THE-PRODUCT-RUNS-FIX-REVIEW: findings (2026-12-25)

Reviewed: PR 858, `claude/code-the-product-runs` at `62bb787a5` (draft into `claude/release-v0`, which it contains), the fix of
`b1caadc78` against CODE-THE-PRODUCT-RUNS-FIX's brief and `../CODE-THE-PRODUCT-RUNS-REVIEW/findings.md`. Reviewer: a session that
wrote none of it. Fixtures: one cloud container (Linux), headless Chromium from the pre-installed playwright; the review's repro
(`../CODE-THE-PRODUCT-RUNS-REVIEW/repro/`); no WASM client (`wasm-pack` absent); the two visits **not** rerun here (the committed
rows read and summed). Coverage and exit codes only: nothing timed.

## What holds (rerun, measured)

* **B1.** The repro under the preload at `b1caadc78`: two keys (`/mod.js@157`, `@156`), the second running `[78, 155]`, over
  `remember` (`98:128`, never run): line 4 `return i * 2` run. Under `62bb787a5`: one key `/mod.js@157`, run `[0, 98], [128, 157]`,
  `remember` never run: line 4 not run (`repro/old-tool.json`, `repro/fixed-tool.json`). m1 fixed by the same change (one row a script).
* **The test** `lab/coverage/browser-coverage.test.mjs` passes; three mutants of the preload each fail it: the subtraction removed
  (`run: f.run`), no function counted unrun (`filter(() => false)`), a key not the script's length — the first two on
  "neverAfterAwait: the function and its body agree", the third on "page.js: one row, keyed by its length".
* **The rows.** `cache.js` 80 of 91 (was 91, 9 functions never run), `viewer.js` 411 of 429 (was 429, 26 never) in `page-both.tsv`;
  `page-visit.tsv` 66 and 339, `page-check.tsv` 80 and 376. The two files still 100 % with a function never run (`touch.js`'s
  `tapped = () => {}`, `fullscreen.js:14`) are a one-line default on a line that ran: right. `page-both.tsv`'s total row
  4 060 matches the page.
* **B2.** The guard green as committed; red with `--raw-quic`'s owner set to `NO-SUCH-ROW-DONE` ("owner … is not a live row");
  that edit green with the owners file put back into `product_files` (the mutant).
* **M2.** Each owners line for `WTPACS_READ_PATH`, `networkChange`, `readMin` removed: red, naming it. Mutants: the `cfg.x` form
  removed, `networkChange` unowned: green; the `x: undefined` exclusion removed, `readMin` unowned: green. So each form is tested by
  the case it names.
* **M1, M3, m2** said on the page; the corrections dated in place in `docs/adr/disk-access.md` §2's form; the pre-registered part
  untouched (`git diff b1caadc78 62bb787a5` touches `docs/what-the-product-runs.md` outside it only, read).
* **Nothing outside the findings changed:** the diff is `lab/coverage/browser-coverage.{cjs,test.mjs}`, `scripts/unset_settings.sh`,
  `scripts/settings-owners.txt`, the page and its rows, `docs/lines/release.md`; no `client/`, `server/`, `deploy/` file.
* **Gate.** `scripts/gate.sh --quick --brief` stops at its prerequisites (no WASM client; `gate.log`). By hand (`steps.log`):
  comment budget ok, guard green, line docs within 12 288 bytes, no personal path, `check_links.py` the same three unresolved links
  as `claude/release-v0` (`docs/av1/queue.md:180`, `docs/cloud-queue.md:9`, `:230`). CI did not run (0 check runs on `62bb787a5`).

## Blockers

None.

## Minors (for the gathering row; no fix row)

* m1. LAB-FLAGS-OWNED's brief names eight server flags, not `--force-pool-reads` or `WTPACS_READ_PATH`; UNCALLED-CODE's names none
  of the eight client options its owners lines now give it (the fix's Result says the second). Either row ending done without them
  turns the gate red, which is the guard working, but the briefs should name them. The coordinator's.
* m2. M4 stays the coordinator's: `--advise-tile-names` is still owned by SIMPLIFY-NOW, and no row runs PR 648's owed run yet; the
  page says so.
* m3. The line doc on the branch was not touched by this review (nothing merged; the review lives here).

ready to merge: claude/code-the-product-runs, 62bb787a5
