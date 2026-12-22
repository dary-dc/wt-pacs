# TEST-GAPS: which product behaviour can break with the gate still green

Row TEST-GAPS (`docs/queue-measure-2026-12-22.md`), written by the session that runs it. This page was pushed with
`mutants.py`, `mutate.py` and `js_unit.sh` **before the first counted run**; the commit is cited under *Run*.

## The decision

Which of the product's silent errors — a wrong frame, wrong bytes, a frame lost or asked twice, a cancel or a lost session
not honoured, a stale cache entry, an ingest check that passes what it should refuse — the gate's tests would let through.
Outcomes and what each leads to:

* **killed** — a test fails on the mutant: that behaviour is held; nothing to do.
* **survived** — no test fails: a gap. Sorted by what a reader would suffer; the worst (at most 10) get a test on
  `claude/test-gaps`, each shown failing on its mutant and passing on the product.
* **equivalent** — the mutant cannot change behaviour the product can reach: said so, with why; no test.
* **build-error** — the mutant does not compile: not counted.

## Method

* 70 mutants planted by hand (`mutants.py`), one small change each, at the brief's parts: frame identity and
  integrity, order and re-asks, cancel, session loss and re-dial, cache keys, ingest's verification. 22 server and
  wire, 35 client, 13 ingest.
* Each runs against its own suite (`mutate.py` `SUITES`), in a work tree at `claude/release-v0` `aa8e4958e`, in an
  order shuffled with seed 20261222; the file is put back after each.
  * server and wire: `cargo test -p series-server` (default features), with `frame-envelope` and `fod` for theirs;
  * client JS: the gate's 28 node unit tests that need no build (`js_unit.sh`);
  * client TS transport: its build, `ts/test/run.mjs` and `product_test.sh`;
  * ingest: `cargo test -p pacs-receiver -p series-bundle -p study-db -p pacs-verify -p pack-series`.
* **Stage 2**, each survivor only: the gate's steps that also reach its code and stage 1 did not run — the browser
  contract (`client/contract/run.mjs`, headless Chromium) for the client; `native-client` and the `telemetry` feature
  for the server. A survivor of both is a gap of the gate as a whole, within what this container runs.

## Predictions (theory, before the run)

* Frame-envelope, planner and receiver checks are unit-tested by name: killed.
* The read path's partial-read arithmetic (S11, S13, S14) is reached only through forced short reads: the likeliest
  server survivors.
* Client: the cache's identity and digest checks are tested (`cache.test.mjs`); the downloader's re-dial and
  session-recycle paths are tested mostly in the browser contract, so stage 1 should miss several that stage 2 kills.
* At least 8 of 70 survive both stages. Refuted if fewer than 4 survive.

## Fixtures and limits

A 4-core cloud container, no GPU, headless Chromium; no lab host, no phone. The gate is red at the base on its
link check (3 unresolved links in `docs/`, before any mutant), so "gate green" here means every test step it runs
after that. Not run here: the decoders' docker rebuild, the Python ingest tests that need `xxhash`/`pydicom`
(not installed), and the GPU paint steps. A mutant killed only by a step not run is reported as survived, with the step named.

## Run

(filled in from `rows.tsv`)
