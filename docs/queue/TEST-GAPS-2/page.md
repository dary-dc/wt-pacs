# TEST-GAPS-2: which behaviour added since 12-22 can break with the gate green

Row TEST-GAPS-2 (`docs/queue-measure-2026-12-22.md`), written by the session that runs it. As TEST-GAPS
([`../TEST-GAPS/page.md`](../TEST-GAPS/page.md), read first). This page was pushed with `mutants.py`, `mutate.py` and
`js_unit.sh` **before the first counted run**; the commit is cited under *Run*.

## The decision

Which of the behaviours that `git diff aa8e4958e...claude/release-gather-13` (`f85ee6319`) adds in `client/`,
`server/src`, `common/` and `ingest/` the gate's tests would let break silently. Outcomes and what each leads to:

* **killed** — a test fails on the mutant: held; nothing to do.
* **survived** — no test fails: a gap, sorted by what a reader would suffer; the worst (at most 10) get a test on
  `claude/test-gaps-2`, each shown failing on its mutant and passing 20 times under load (4 cores busy).
* **equivalent** — the mutant cannot change behaviour the product reaches: said so, with why; no test.
* **build-error** — does not compile: not counted.

## Method

* 52 mutants drafted by reading the added lines (`mutants.py`), one small change each, weighted by what a silent error
  would cost a reader: 20 server, 24 client, 8 ingest and `common/`. Spots the two hunts of 12-26 already test
  (`DEFECT-HUNT-SERVER-2` S4, A1, I5–I8, D1; `DEFECT-HUNT-PAGE-2` T1–T4, P1, P2) and TEST-GAPS' 70 are left out.
* Each runs against its own suite (`mutate.py` `SUITES`) in a work tree at `f85ee6319`, order shuffled with seed
  20261227, the file put back (with its time) after each:
  * server and wire: `cargo test -p series-server`, with `frame-envelope` and `fod` for `common/`;
  * client JS: the gate's 34 node unit tests that need no build (`js_unit.sh`);
  * client TS transport: its build, `ts/test/run.mjs`, `product_test.sh`;
  * telemetry: its build, `test/run.mjs`, `test/session.mjs`;
  * ingest: `cargo test -p pacs-receiver -p series-bundle -p study-db -p pacs-verify -p pack-series`.
* **Stage 2**, survivors only: `native-client` and the `telemetry` feature for the server. The browser contract
  (`client/contract/run.mjs`, `run_browser.sh`) **cannot run in this container**: it needs the transport's WASM build and
  the decoder vendor (wasm-pack, the wasm32 target, a fetch), which would be an install. A client survivor is therefore
  a gap of the node suites and of `scripts/gate.sh --no-browser`; whether the browser contract kills it is said per
  survivor by reading the contract, labelled theory.

## Predictions (theory, before the run)

* Server admission, goodbye and replacement logic is tested by name in `server.rs`'s tests: mostly killed; reports and
  the bounded classifier, new files with their own tests: killed.
* The downloader's new re-dial and fallback paths are tested chiefly in the browser contract, so the node suites miss
  several: the likeliest survivors.
* Ingest's package checks have their refusals tested: killed.
* At least 8 of 52 survive stage 1. Refuted if fewer than 4 survive.

## Fixtures and limits

A 4-core cloud container, no GPU, no browser contract (above), no lab host, no phone. Not run: the decoders' docker
rebuild, the Python ingest tests, the GPU paint steps, the browser steps.

## Run

Pushed before the first counted run: ledger `c9000bb3e`. Raw rows: [`rows.tsv`](rows.tsv) (stage 1, 52),
[`rows-stage2.tsv`](rows-stage2.tsv) (stage 2, the three server survivors, at `f85ee6319`).

One fault of the runner, found and run again, the faulty rows kept apart: putting a file back **with its old time**
(TEST-GAPS' runner did so for the browser's WASM staleness check, not run here) leaves cargo taking the mutant's build
as fresh when nothing else in that crate changes next. In stage 1 every cargo mutant rewrote its crate's file, so each
built from the sources as they stood, and the one in `common/fod` (E01) ran last: stage 1 is not touched. The first
stage 2 ran after E01 with its mutant still built into `fod`: those rows are `rows-stage2-stale.tsv`. A second stage 2
ran in the branch carrying the new tests (`rows-stage2-new-tests.tsv`: S07 and S19 killed by them, as they should be).
The counted stage 2 ran in a work tree at `f85ee6319`; the runner now gives a file put back a new time.

## Results (measured)

| | stage 1: killed | stage 1: survived | stage 2: killed | survive what runs here |
| --- | --- | --- | --- | --- |
| server (20) | 17 | 3 | 1 (S06, by `native-client`) | 2 |
| client JS (22) | 17 | 5 | not run (browser) | 5 |
| telemetry (2) | 1 | 1 | not run | 1 |
| ingest and `common/` (8) | 6 | 2 | — | 2 |
| **all (52)** | **41** | **11** | **1** | **10** |

No build errors, no mutant not planted. The prediction held: 11 of 52 survived stage 1 (predicted at least 8; refuted
below 4).

### The ten survivors, worst first

| mutant | what a reader would suffer | verdict | test |
| --- | --- | --- | --- |
| I07 | an addition whose bundle carries a frame attribute the series lacks (`codec` AV1 into a series read as HTJ2K for want of the key) is merged: frames the series' decoder cannot read, or reads wrongly (shown: `Stored`) | gap | `addition.rs` `an_addition_adding_a_key_is_refused` |
| C07 | a frame of the same width and a new height is uploaded into the last frame's textures: rows past the old height cut | gap (shown on stub WebGL2 with stable format constants) | `paint-worker.test.mjs` |
| C11 | an exact ask with no session and failed re-dials is failed as a refusal, not as lost, with a `null` error for its reason: the lossless copy withheld for the rest of the session after one outage (shown: `lost: false`) | gap | `downloader.test.mjs` `anExactAskWithNoSessionIsFailed` |
| S07 | an ask for the first exact entry ends the fill: the rest of the view's fill is not pushed and must be asked again | gap | `planner.rs` `the_first_exact_entry_keeps_the_fill_and_the_last_view_entry_ends_it` |
| I03 | a package with two exam groups passes the package check; refused only later by the study DB's read-back, with that check's reason (shown) | gap, caught downstream | `receive.rs` `a_package_with_two_exam_groups_is_refused` |
| C22 | a refused pair's label still says lossless is to come | gap of the node suites; held by the browser viewer check `failure-check.mjs` (theory, by reading: it asserts that label) | none: browser step |
| C14 | a page restored from the back-forward cache is not reloaded: no sessions, nothing arrives | gap of the gate (theory: no check fires `pageshow` at the viewer; `dispatch-rig.ts` fires it at the downloader only) | none here: viewer.js boot code, testable only in a browser |
| C15 | a left page's sessions and decoders kept to the idle timeout | gap of the gate (theory, the same) | none here, the same |
| S19 | reports kept by this server never count toward the day's cap: one day's file grows past 64 MiB (server disk) | gap | `reports.rs` `the_reports_kept_count_toward_the_days_cap` |
| C24 | telemetry's statistics sort as text: min, median, percentiles wrong | gap, measurement only | `test/run.ts` |

S06 (the restart's reset keys) survives the server's suites and is killed by `native-client`'s
`a_restarted_server_resets_its_predecessors_session`: held by the gate. No survivor is judged equivalent.

### Tests written (on `claude/test-gaps-2`, from `f85ee6319`; tests only)

Seven, each shown failing on its mutant and passing 20 of 20 on the product with four busy loops on the four cores
(load average 4.5): I07, C07, C11, S07, I03, S19, C24 above. C07's stub answers each GL constant by its name, so a
format compares equal from one paint to the next as a real context's numbers do; the earlier stub's fresh function per
read hid the mutant.

## Verdict

Scope: 52 mutants on the lines added since 12-22, the gate's node and cargo suites, this container; the browser
contract and viewer checks not run. 10 of 52 survive what runs here. **The gaps that reach a reader are an ingest merge
that lets in a frame attribute the series lacks, a paint that keeps a texture across a height change, and an exact
frame withheld for the session after an outage**; each now has a test, as have three smaller ones. Three viewer boot
lines (C14, C15, C22) are untested in node; C14 and C15 by any step of the gate, by reading. What the two hunts test
was not planted.

## For the owner

We broke the code added since 12-22 on purpose 52 times and ran the tests after each break. 41 were caught by the
usual tests and one more by the native client's. Of the 10 left, the ones a reader could feel are: a later addition to
a series could be merged although its frames are coded differently; a picture of a new height could be cut; and after
a short network outage the lossless copy of a frame could be given up for the rest of the visit. Those three, and four
smaller ones, now have tests that fail if the fault comes back, and nothing but tests changed. Two lines that matter on
phones (reloading a page the browser restores from its history, and closing connections when a page is left) are
checked by no test, and can only be checked in a real browser; that is owed to a browser row.
