# TEST-GAPS-2-REVIEW: findings

Blind review of `claude/test-gaps-2` `41966600f8` (draft PR 1046) against TEST-GAPS-2's brief and
[`../TEST-GAPS-2/page.md`](../TEST-GAPS-2/page.md). Reviewer: a session that wrote none of it, 2026-12-27.
Runner and its rows pushed before the runs (ledger `1d99ea7a6e`).

## Reruns (measured, this container: 4 cores, no WASM build, no browser contract, no GPU)

* **The seven tests** ([`tests.tsv`](tests.tsv)): each passes on the branch and fails with its mutant from
  `mutants.py` planted (I07, I03, S07, S19, C07, C11, C24); C07 fails at its own assertion ("a 2 × 3 frame was uploaded
  into a 2 × 2 texture"), C11 with `lost: false` and a null-dereference reason, as the page says.
* **20 under load** ([`load.tsv`](load.tsv)): each of the seven 20 of 20 with four busy loops on the four cores
  (load average 4.47 at the end).
* **The mutants redone** at `f85ee6319` with the page's own runner and suites ([`rows.tsv`](rows.tsv)): all 11 stage-1
  survivors survive again (I07 rechecked by hand: `pacs-receiver` recompiled, 53 passed); 5 killed ones (S01, S03, I01,
  C01, C10) killed again. 16 of 16 agree with the page.
* **Nothing outside the brief:** 8 files, 6 test files and the code files' changes all inside `mod tests`, plus the
  release line doc; no product line changed. Merged in a scratch tree onto `claude/release-v0` `2c2fc1849e`: no
  conflict, `docs/lines/release.md` 12 278 bytes (limit 12 288), comment budget ok.
* **CI**: the gate's runs on `41966600f8` are green (product, native, lab, deploy, parts) — the Result's "CI did not
  run" was true when written, not now.

## Read (theory)

* S19's test holds by arithmetic: the existing test shows one report's line exceeds 40 bytes, so two cannot fit in 80.
* C22: `failure-check.mjs` asserts the label "AV1 view · no lossless copy to come" on a refused pair, before and after
  the first picture: held by the browser step, as the page says.
* C14: no viewer check fires `pageshow`: agreed.

## Blockers

None.

## Minors

* **m1** C15: the page says no gate step reaches the `pagehide` close; `check.mjs --leave` (`run_check.sh`) is the
  check aimed at that behaviour (a left page gives its place back within 1 s). Whether it kills C15 is unmeasured: a
  document unloaded outside the back-forward cache has its sessions closed by the browser itself (theory). The owed
  browser test starts from it: VIEWER-PAGE-CACHE-TEST, appended with its review.
* **m2** The line doc's entry owes "a browser test of `pageshow`"; the page owes `pagehide` too.
* **m3** PR 1046's diff into `claude/release-v0` carries gather 13 (PR 999) until that merges (717 files): merge it after 999.
* **m4** nit: `an_addition_adding_a_key_is_refused` builds its metadata with `json!`, then clones it as a map to add
  `codec`; indexing the `Value` (`metadata["codec"] = codec.into()`) is the simpler form.

## Verdict

ready to merge: claude/test-gaps-2, 41966600f8 (after PR 999).

## For the owner

The seven new tests do what the page says: each passes on the product and fails when its fault is put back, every time
under load, and nothing but tests changed. The break-and-test run was repeated for every fault that slipped through and
for five that did not, with the same answers. The two phone lines left untested (a page restored from the browser's
history, a page left) now have a row to test them in the browser on CI.
