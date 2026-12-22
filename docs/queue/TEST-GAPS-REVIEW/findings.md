# TEST-GAPS-REVIEW: findings

Blind review of TEST-GAPS (`claude/test-gaps` `1a0b0fecf`, draft PR 619 into `claude/release-v0`, base `aa8e4958e`, still
that branch's tip) and its page `docs/queue/TEST-GAPS/page.md`. 2026-12-22, a session that wrote none of it.

## Reran (measured, this container: 4 cores, no GPU, no lab host, no phone)

* **Nothing outside the brief:** the diff is three test files (`decoder.test.mjs`, `dial-link.test.mjs`, the server's
  `mod tests`) and one row in `docs/lines/transport.md`. No product code.
* **The mutants redone** with the page's own `mutants.py` text: the new tests pass on `1a0b0fecf`, and each fails on its
  mutant: C01, C02, C03, C04 (`decoder.test.mjs`), C11, C12 (`dial-link.test.mjs`); S22's server test passed 10 of 10 on
  the product and failed 5 of 5 on the mutant. The base's versions of the two JS tests pass on all six mutants, so the
  new lines are what kills them.
* **The killed ones, a sample, one per suite:** I01 (ingest), S03 (server), C06 (client cache) killed again, by the
  tests `rows.tsv` names.
* **The numbers recomputed from the rows:** 70 mutants (22 S, 35 C, 13 I); stage 1 51 killed + 2 by timeout, 17
  survive; stage 2 kills 8; the 9 survivors and the per-part counts are the page's.
* **Equivalence, by reading (theory):** C35 agreed: `#asked.set` runs only in `showExact` for an absent or failed
  slice, `failed` is set only after its fetch ends, and `#askExactAhead` never fetches a slice in `#fetching`, so no
  second fetch of a slice runs while its first is in flight. S21 agreed: the only product caller,
  `client/transport/wasm/src/session.rs:397`, passes exactly `4 + len` bytes.
* **Simpler form:** none found; each test reuses its file's fixture (`wire_test`, `cacheOf`, `frameUnder`).
* Comment budget ok; link check 0 unresolved (after `git fetch --unshallow`); `docs/lines/transport.md` 9 597 bytes.

## Not run here

`scripts/gate.sh` stops at its prerequisites: `client/transport/wasm/pkg/transport_wasm_bg.wasm` is missing and this
container has neither `wasm-pack` nor the `wasm32` target; building them is an install (procedure step 6). Run instead:
the gate's 28 node unit tests (`TEST-GAPS/js_unit.sh`, all pass), `cargo test -p series-server` (168 pass) and with
`--features telemetry` (173 pass). TEST-GAPS's own gate log shows the browser steps and the type-check green on
`1a0b0fecf`. [`gate.log`](gate.log) is this review's stopped run.

## Findings

No blocker.

* **m1** (page, §Gate on the branch): "The steps after the stop are CI's to run on the PR." `.github/workflows/gate.yml`
  runs on pull requests into `main` and four other branches, not into `claude/release-v0`; it runs on a push to
  `claude/release-*`. PR 619 has no check run; the steps after `merge_test.py` first run on the push that merges it.
  Correct the sentence in place. The change is tests only, and the server's tests, the only ones it adds after that
  stop, pass here under both features.
* **m2** (page, verdict): C18 and C19 are listed "reach not shown" with no test; that is inside the brief (worst ones
  only), but nothing tracks them. A future row could show their reach or drop the guards.

ready to merge: claude/test-gaps, 1a0b0fecf
