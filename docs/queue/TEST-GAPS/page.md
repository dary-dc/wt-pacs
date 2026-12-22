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

A 4-core cloud container, no GPU, headless Chromium; no lab host, no phone. Not run here: the decoders' docker
rebuild, the Python ingest tests that need `xxhash`/`pydicom` (not installed), and the GPU paint steps. A mutant
killed only by a step not run would be reported as survived; none of the nine survivors' code is reached by those.

*Corrected 12-22 03:40:* this page first said the gate is red at the base on its link check. It is not: the 3
unresolved links were this container's shallow clone (`scripts/check_links.py` reads history for removed files);
after `git fetch --unshallow` the check passes, as CI's gate does on `aa8e4958e`.

## Run

Pushed before the first counted run: ledger `519fac662`. Raw rows: [`rows.tsv`](rows.tsv) (stage 1, 70),
[`rows-stage2.tsv`](rows-stage2.tsv) (stage 2, the 17 stage-1 survivors).

Two faults of the runner, each found and run again, the faulty rows kept apart:

* The first pass ran S09 and S13, which hang the server's tests; the runner timed out the suite but left the test
  binary running, and two such binaries starved the host for the 14 mutants after S09. Those rows are in
  `rows-starved.tsv`; the runner now kills a suite's whole process group (ledger `344070b44`) and all 14 were run again.
  The outcomes did not change.
* In stage 2, putting S21's file back gave `common/fod` a new time, so the browser steps refused the WASM build as stale
  for the rows after it. C18 and C03, the two whose kill was that refusal, are in `rows-stage2-stale.tsv` and were
  run again with the file's time kept (C18 now survives; C03 is killed by name).

## Results (measured)

| | stage 1: killed | stage 1: survived | stage 2: killed | survive the gate |
| --- | --- | --- | --- | --- |
| server and wire (22) | 20 (2 by hanging) | 2 | 0 | 2 |
| client (35) | 20 | 15 | 8 | 7 |
| ingest (13) | 13 | 0 | — | 0 |
| **all (70)** | **53** | **17** | **8** | **9** |

By the brief's parts, survivors of the gate: cache keys 3 of 8, re-asks 2 of 6, identity 1 of 7, integrity 1 of 19,
re-dial 1 of 5, session 1 of 7, order 0 of 5, cancel 0 of 3, ingest verification 0 of 10. No build errors.

Stage 2 killed C01–C04 (the decoder's digest check and the frame's index) only in the browser contract
(`run_browser.sh`), and C26, C28, C29, C33 in the contract (`run.mjs`, `run_browser.sh`): under
`scripts/gate.sh --no-browser`, a documented mode, those four decoder mutants pass.

### The nine survivors, worst first

| mutant | what a reader would suffer | verdict | test |
| --- | --- | --- | --- |
| C11 | a lossy series re-ingested from another source paints the old frames from the cache, labelled as the new | gap | `dial-link.test.mjs` |
| C12 | a lossy series coded again at another Q, G or depth paints the old frames | gap | `dial-link.test.mjs` |
| S22 | a client that says goodbye right after its asks loses the frames still unacknowledged (shown: frames lost on loopback) | gap | `server.rs` `a_goodbye_right_after_the_asks_still_gets_every_frame` |
| C18 | a cache read that resolves after its record was replaced is dispatched for the stale record: a second decode | gap, reach not shown | none: no product path found here that replaces a record mid-read |
| C19 | after a re-dial, a frame forgotten meanwhile is asked anyway: one frame's bytes wasted | gap, reach not shown | none, the same |
| C07 | a frame written to the cache twice: a second write, `waitingPeak` over-counted | gap, low | none |
| C16 | a recycle that crossed a re-dial adopts a second session | lab only: `recycleAtBytes` is a lab key (`consumer.js` `LAB_KEYS`) | none |
| C35 | an exact frame held after its slice was asked again | equivalent (theory, by reading): `#asked.set` runs only for an absent or failed slice, and `failed` is set only after the fetch ends, so the guard is always true where reached | none |
| S21 | the framed FoD decoder ignores the length prefix | equivalent in the product: its only product caller, the WASM session, passes exactly `4 + len` bytes | none |

### Tests written (on `claude/test-gaps`, each shown failing on its mutant, passing on the product)

* `client/viewer/dial-link.test.mjs`: a series' cache identity changes with its source fingerprint and with each of
  Q, G and depth. Fails on C11 and C12.
* `server/src/transport/server.rs` `a_goodbye_right_after_the_asks_still_gets_every_frame`: a fill of 24 frames,
  the control stream finished at once, every frame whole. Fails on S22 3 of 3; passes 10 of 10 on the product.
* `client/decode/decoder.test.mjs`: each frame checked against its own index's digest, under its own index, a mismatch
  never exact. Fails on C01, C02, C03, C04. These four are killed by the browser contract already; the node test holds
  the clinical invariant (`lossless` only for a frame whose digest matched) where `--no-browser` runs, and in a second.

## Verdict

Scope: 70 hand-planted mutants at this release's tip, the gate's own suites, this container. The prediction held:
9 of 70 survive the gate (predicted at least 8; refuted below 4). The gate holds frame integrity, order, cancel and
ingest's verification well: no ingest mutant survived, and of 19 integrity mutants one survived, an equivalent one.
**The gaps are the client cache's identity** (a re-ingested or re-coded lossy series painted from stale frames) **and
the server's goodbye grace**; both now have a test. Two stale-record guards in the downloader (C18, C19) are untested
and their reach unshown: listed, not fixed.

## For the owner

We broke the product on purpose 70 times, one small change each, in the places where a wrong answer would reach a
reader silently, and ran the tests after each break. 61 breaks were caught. Of the 9 that were not, two are not real
breaks (the code they change can never run differently), one is lab-only, and three are small waste (an extra write, an extra ask, a second decode) on paths we could not show
the product reaching. The three that
matter: the viewer's cache would keep showing an old version of a lossy series after it was re-ingested from a
different source, or coded at a different quality, because nothing tested that the cache's name for a series changes
with those; and the server could cut off the last frames of a client that hangs up right after asking. Each now has a
test that fails when the break is put back. No product code changed.

## Gate on the branch

`claude/test-gaps` `1a0b0fecf`, full gate in this container ([`gate.log`](gate.log)): every step green through the
client's browser steps and type-check, then it stops at `ingest/coded-frames/merge_test.py`, which needs `xxhash`, not
installed here (the gate checks numpy alone before it). The server's tests, which hold the new server test, were run
apart: 168 passed. The steps after the stop are CI's to run on the PR.
