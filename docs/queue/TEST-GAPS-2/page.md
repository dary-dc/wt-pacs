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
