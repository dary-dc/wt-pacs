# What the product's code runs

**Question (the owner, 2026-12-25).** Unused mechanisms keep turning up after several simplification studies: are the
studies doing their job, and how entangled is the code? Every study so far searched the text. This one runs the product
and looks at what executes.

**Decides** what share of what we ship the product really runs, and what stops a finding from waiting again.

**Outcomes and what each leads to.**

* Most lines of `client/`, `server/src` and `common/` run on the reader's and the operator's paths, the rest is error
  handling: the studies did their job; the guard (§Guard) is enough.
* A large share is a second way, a lab arm or dead: the fix rows (§Fix rows) remove them, and the guard stops new ones.

**Prediction (theory, before any run):** under half of `server/src`'s lines run on the deploy's paths (the planner's lab
arms, io_uring's fallback, the relay and HTTP/3 pieces are reached only by flags the deploy does not set); about 60–70 %
of the page's JavaScript runs. *Refuted* if `server/src` runs over 70 %, or the page under 40 %.

## Pre-registered (2026-12-25, before the first counted run)

**Fixtures.** The contract's 16-bit grey HTJ2K frame (`client/contract/frames/grey-16.j2c`) three times, as
`client/viewer/run_check.sh` builds it; and a synthetic 12-bit ultrasound-like set, 24 frames of 256 × 192 (a
gradient and a moving disc), ingested by `scripts/demo-series.sh` into its exact HTJ2K series, its level series and its
AV1 view at Q 8 G 8 paired with the exact one. *Limits:* no real study; one size; no colour series; no DBT stack; the AV1
view's frames are small, so WebCodecs and dav1d each decode a picture far under a real one.

**Builds.** The server built with `-C instrument-coverage` (rustc's source-based coverage, its LLVM tools), counters
mapped so a killed server keeps them (`-runtime-counter-relocation`, `LLVM_PROFILE_FILE=%c…`). The page under V8's
precise block coverage in headless Chromium, every page and every worker (`lab/coverage/browser-coverage.cjs`), read
off the page's own files as served. Tests and lab pages are excluded from the totals, never from the run.

**Visits**, each run once, interleaving nothing (coverage, not time):

1. *The viewer's page check as the gate runs it*: `client/viewer/run_check.sh` whole: both clients, a cine, on demand,
   the strip, the phone widths, a page left, the cache across tabs, the level preview, a finger, several series, the
   WebSocket fallback. It runs with `?check=1`, whose own code is named as such.
2. *A reader's visit* (`lab/coverage/visit.mjs`), no `check` parameter, the server as the deploy starts it
   (`deploy/server-start.sh` with `EVERY_SERIES`: `--root` from `scripts/series-root.sh`, `--websocket`, client `ts`), on
   each series of the synthetic set: open; ten wheel steps and five arrow steps; a jump by the slider to the end and to the
   middle; play two seconds and stop; a window drag, a pan, a zoom, `r h v i 0`; on the AV1 view, `l` lossless and back;
   another tab in front for three seconds and back; the server killed and started again on its port (a lost
   connection); the same series with `WebTransport` removed, over the WebSocket; `?preset=on-demand` stepped; a series
   the host does not have (`?series=` an unknown id).

**Classes**, for each function or branch never run: *error handling* (what triggers it), *another browser or system*
(named), *a lab arm* (the flag that reaches it), *a second way* (of something the product does another way), *dead*
(nothing reaches it). *Not reached by the visits* is not a class: such code is read and put in one of the five.

**Checked by:** a function known to run and one known not to, shown right by each tool; ten "dead" verdicts attacked by
hand.

## Tools

`lab/coverage/browser-coverage.cjs` starts V8's precise block coverage on every page before it navigates and on every
worker before playwright resumes it, by a line put into playwright's worker attach at load (it fails by name if that
line moves). A function counts as run when V8 counted it in any take; a line, when its first character lies in a range
counted in any take and in no function that no take ran. A take that falls while an async function waits on an `await`
counts the continuation as one block over the nested functions that never ran, which V8 leaves out of that take: without
the second condition their lines counted as run (*corrected 2026-12-25*: the first rows had them run). A script's rows are
keyed by its length, the largest end any take reports, so a file a check serves changed (`fallback-check.mjs` puts one
line before `session.js`) is kept apart and its offsets moved back (*corrected 2026-12-25*: keyed by each take's largest
reported end, a take reporting fewer functions made a second, shorter key and that file's offsets were not moved).
`lab/coverage/browser-coverage.test.mjs`: a run and an unrun function on a page and in a worker each reported as such, and
a function defined after an `await` and never called reported unrun with its body; four mutants (no worker coverage; a
zero count taken as run; the unrun functions' spans kept; a take's own length as the key) each fail it, and so does the
preload as first committed.
`lab/coverage/report.mjs` makes the page's rows; the server's are `llvm-cov report` and `export` on the merged profile.

## Results (2026-12-25, measured)

Raw rows: [`what-the-product-runs/`](what-the-product-runs/) (`page-*.json`, `page-*.tsv`, `server-*.tsv`,
`server-never.tsv`), *check* = visit 1, *visit* = visit 2, *both* = their union. Container: 4 cores, Linux, headless
playwright 1.63's Chromium (SwiftShader GL), io_uring available, every read a page-cache hit.

*Corrected 2026-12-25:* the page's rows (`page-*`, `check.log`, `visit.log`) are a rerun of both visits under the
corrected tool (§Tools), in another container of the same form, with the synthetic set made again as §Pre-registered
describes it. One difference: no WASM client was built there (`wasm-pack` absent), so visit 1 ran `run_check.sh`'s
checks on the ts client alone, and `client/transport/wasm/session-adapter.js`'s 9 lines did not run. The same rerun under
the tool as first committed (`page-*-old-tool.tsv`) gives 4 091 of the loaded lines on both visits, 3 364 on the reader's,
3 612 on the check, against the first rows' 4 092, 3 354, 3 622: the container and the missing client move the totals by
about 10 lines; the correction moves them by 31, 100 and 62. The server's rows are the first run's: the correction is the
page's tool alone.

**Checked by the tools on the product:** the server's `SeriesTree::open` (the deploy's `--root`) is run, `LossBound::new`
(`--congestion bbr-bound`, set by nothing) is not; the page's `toggleCine` (space, both visits) is run,
`controller.js`'s `valueAt` (called by nothing) is not.

| part | code lines | run, both | run, the reader's visit alone |
| --- | ---: | ---: | ---: |
| `server/src` and `common/` as `series-server` builds them (default features) | 2 175 | 1 341 (62 %) | 1 185 (54 %) |
| the page's files the viewer loads (`client/`, TypeScript counted in its bundle) | 4 820 | 4 060 (84 %; *corrected*, was 4 092, 85 %) | 3 264 (68 %; *corrected*, was 3 354, 70 %) |
| `client/telemetry/` (loaded only by `lab/harness/shell.js`) | 1 342 | 0 | 0 |
| `client/` node tools and checks (`*.mjs`: paint cells and window, depth-cut, OPFS stand-in, crafted, one-port, dav1d's) | 815 | 0 | 0 |
| `client/paint/painter.js` and its worker (the viewer paints with `paint-worker.js`; in `lab/painter/` since `1fd30a51b`) | 72 | 0 | 0 |

Lines are llvm-cov's (lines in a counted region) for Rust and code lines outside comments for the page; the two do not
compare. `lab-levers`, `lab-frame-cache` and `telemetry` are features off in the default build and not counted: no lab
lever's code is in the shipped server but its flag parsing's fields (`tuning.rs`'s `#[arg(skip)]` ones). Not measured:
`client/transport/wasm/src` (Rust in WASM, no V8 coverage), the WASM decoders, `deploy/`'s shell and Python (read, not run:
`server-start.sh` and the compose files only pass the flags counted below), `client/native/`.

**What the 834 server lines no visit ran are** (each file's unrun lines read; classes by the brief):

| class | lines | what |
| --- | ---: | --- |
| a lab arm or a second way, reached by a flag nothing sets | 322 | `--congestion bbr-bound` (`loss_bound.rs`, 109) and `cubic-restart` (`restart.rs`, 100); `cubic` and the lab tuning (`--initial-rtt-ms`, `--send-window-*`, `--keep-alive-interval-ms`, `tuning.rs`, 33); `--raw-quic` for the paused native client (`common/fod` 17, `frame-envelope` 21, `wire.rs` 16, `serve_raw` and `Link::Raw`, about 25) |
| the product's path, not visited (a class the pre-registration lacked) | about 185 | the cold read, 165: a page-cache miss goes to the ring or the pool (`read_path.rs` about 90, `uring_reader.rs` 45, `frame_store.rs` about 25, `frame_pool.rs` 4); every read here was a hit. The default deploy's WebSocket behind its proxy, about 20 (read, not recounted): `deploy/compose.yml` starts the server with `--websocket --websocket-behind-proxy`, so every WebSocket reader is named by `X-Real-IP` (`websocket.rs`'s `named_reader`) and admitted by it (`admit`); the visit started the server as `compose.host.yml` does, no proxy (*corrected 2026-12-25*: these lines were counted as error handling) |
| error handling | about 235 (the rest, read) | refusals by name (a series the server lacks, `series_tree.rs` 28; admission and size limits; an origin not listed, `origin.rs` 22, `--allow-origin` the demo's setting), a dual-stack bind falling back, a peer's stop and reset (*corrected 2026-12-25*: this said about 255, the proxy's path included) |
| not the server's | 84 | `series-bundle`'s writer, compiled into the crate, called by `pack-series` alone |
| dead | 8 | `TransportTuning::default` and `AdmissionLimits::default`, used by tests alone |

So **most of the server is one way of doing each thing**: of what the default build ships, 62 % ran on two visits, 19 %
more is error handling and the product's paths no visit took (the cold read, the proxy's), and the rest is 15 % (322 lines) of second ways and lab arms that flags reach
and nothing sets, under 1 % dead. The prediction (under half of `server/src` run) is refuted for the default build:
the lab's bulk is already behind features.

**The page** ran 84 % of what it loads (*corrected 2026-12-25*: 85 %; `cache.js` was 91 of 91 lines with four functions
never run, now 80; `viewer.js` 429 of 429, now 411). Its unrun functions (`page-both.json`, 180 of them; 181 in the first
rows): error and message-error handlers (most), the network-change and recycle answers of the downloader
(`cfg.networkChange`, a lab arm), the BYOB reader of a media stream (`readMin`: `byobReader`, `readEnvelopeInto`,
`readInto` in `session.js` and `ws-session.js`, a second way of reading a stream, set only by the contract's rig and the
telemetry tests; *added 2026-12-25*), a frame asked
while it waits in the fill (`promote`), the list's dialling link and preset choice (the visits opened `?series=`, not the
list), `valueAt` through `controller.js`, `view.js` and `view-worker.js` (dead: nothing calls it), `View.cine` (called by
`lab/viewer/levers.js` alone, a lab arm), the decoder's `threads` (set by nothing). Two whole parts load in no product page:
`client/telemetry/` (1 342 lines, the lab harness's recorder) and `client/paint/painter.js` (72, a second painter used by
`paint/check.html` and `lab/paint-reuse`; in `lab/painter/` since `1fd30a51b`).

**Ten "dead" verdicts attacked by hand** (`git grep` at `68d63d034`): `valueAt` ×3 — no caller anywhere: holds;
`TransportTuning::default` — tests and a doc line only: holds; `AdmissionLimits::default` — no caller: holds;
`FrameStore::read_at_blocking` — `lab/disk-access-bench` calls it: **a lab arm, not dead**; `nowait_supported_at` —
`tools/check-fastpath` calls it: **not dead**; `force_pool_reads` — tests and the lab build: **a lab arm**; the
series-bundle writer — `pack-series`: **not dead**; `choosePreset` — `viewer/list.js`: **the product, missed by the visits**.
Six of ten "dead by search" were not dead: coverage finds candidates, a reading decides them.

## Guard

`scripts/unset_settings.sh` (58 lines, in the gate): every `series-server` flag (`#[arg(long)]` in `server/src`, features
included), every environment setting the default build reads (`std::env::var("…")` in `server/src`, a module under
`#[cfg(feature …)]` left out) and every client option read (`d.x ??` and its kin, and any `cfg.x`) must be set by a
product or deploy file (no `*.md`, no tests, no checks, no lab, not the owners file, not `scripts/`' measurement drivers;
`x: undefined`, a key table such as `consumer.js`'s `LAB_KEYS` and a TypeScript field do not set it), or be owned in
`scripts/settings-owners.txt` by an operator page that exists or by a queue row's name. It reads the tree alone, so a
commit that passed stays green.

*Corrected 2026-12-25:* the guard took a row as owner only while the work ledger showed it neither done nor blocked, so
a row that ended before the change removing its settings landed turned every branch red without a commit: CI on a
release branch at `9ac4bb5df` failed on the 14 settings of two rows that had ended, a tree green at its own CI an hour
before. The ledger moves without the code; the owner is now checked for its form, and a stale row's claim is the
reviewer's to catch, not the gate's. Shown in [`guard-checks.log`](what-the-product-runs/guard-checks.log), 2026-12-25's
second section: green as committed and with an owner set to a done row; red with an owner line removed, with an owner
that is neither a row's name nor a page, and with a page that does not exist; the mutant that takes any owner lets the
second of those through.

*Corrected 2026-12-25:* as first committed the guard took the owners file for a product file, so every owned flag was
found in it and no owner was ever checked; the sentence above held for `threads` alone. It did not see
`WTPACS_READ_PATH=pool` (the tile reader's pool in place of the ring, an environment setting), `cfg.networkChange` (read
without `??`, a lab arm), or `readMin` (the BYOB reader, "set" by `ws-session.ts`'s `readMin: undefined`), nor the
options listed only in `LAB_KEYS`. Shown in [`guard-checks.log`](what-the-product-runs/guard-checks.log): green as
committed; red with `--congestion` owned by a row that does not exist, green on that edit with the owners file counted
again; red with each of the owners lines for `WTPACS_READ_PATH`, `networkChange`, `readMin` removed; and each new form's
mutant lets its case through.

On this branch with an empty owners file it fails on 17 flags, `WTPACS_READ_PATH`, `threads` and eight client options
(`decodeFirst`, `decoderWorker`, `networkChange`, `readMin`, `recycleAtBytes`, `refuseWebCodecs`, `startOnNeed`,
`transportFileOnFailure`) — among them `--hold-sessions` and `--fill-resumes-after-asks`, two of the three levers found
unused on 12-21 (the third, `--reply-repeated-initial`, is gone); the owners file names the row that decides each (the server's lab flags, the client's
options, the levers). `--advise-tile-names` is owned by the levers' row, which no longer removes it: it is kept for an owed run of the disk readers' lab arm that has no row yet.

*2026-12-25, after PRs 894 and 895 (measured, an empty owners file on `claude/release-gather-10`):* it fails on 14 flags,
`WTPACS_READ_PATH`, `threads` and four client options; `--stall-after-bytes`, `--opening-ask`, `--fill-resumes-after-asks`,
`decodeFirst`, `readMin`, `recycleAtBytes` and `startOnNeed` are gone with their owners' lines. `networkChange`,
`transportFileOnFailure` and `refuseWebCodecs` are owned by [`lab-only-in-the-product.md`](lab-only-in-the-product.md) §2,
which keeps them, and `decoderWorker`, the contract's decoder seam, by [`client/README.md`](../client/README.md).

**What it does not see:** an option read through another name than `d`, `opts`, `o`, `options` or `cfg`, or by
destructuring; one set by a computed key or a spread; an environment setting read by `var_os`, through a constant, or
outside `server/src`; a flag not declared by `#[arg(long …)]`; a file of `scripts/` that drives a measurement but is not
in the list of drivers. Nor a row that owns a setting and has ended, or never existed.

## Findings that waited

Of 54 earlier findings that said "remove" or "move to `lab/`" (the paths inventory, the surface census, the lab-only
census, the complexity and simplify pages, `decision.md` §7, one PR), 21 are removed, 13 wait on the owner, 9 on nobody, 6
on a run nobody queued, 4 were refused or deferred by the owner, 1 was reversed; the median wait of those still present is
4 days, the longest 44. The table is in the work ledger. **Why they waited:** every inventory was barred from removing and
handed each item to "the owner settles each"; once the owner said yes, removal took a day; the held removals were never put
to the owner on the decision page.

## Verdict, scope and fixes

**Scope:** two visits on synthetic fixtures (§Pre-registered), one container, headless Chromium, every read a page-cache
hit; no phone, no Safari or Firefox, no real study; the server started as `deploy/compose.host.yml` starts it, so no proxy
in front of the WebSocket and no visit reports, which the default deploy (`deploy/compose.yml`) has. The visit's "a series
the host does not have" stopped at `dev-server.py`'s 404 for its transport file and reached no server: the server's
refusal of a series (`SeriesRefusal`, `log_series_refusal`) was not exercised by it. **Verdict:** what the product ships
is mostly one way of doing each thing (the server 62 % run, the page 84 % of what it loads); the second ways that remain
sit behind flags and options nobody sets, and two whole client parts (`client/telemetry/`, `client/paint/painter.js`) load
in no product page. The studies found these by search and were right about most of them; what failed was the hand-over.
**Fixes, held for the owner's yes** (in the work ledger): each flag and option nobody sets removed, moved behind the lab
build or given its live owner; the uncalled `valueAt`, the two test-only defaults and the second painter out of the product.
Not fixed by this page: the cold read and the proxy's path have no visit; a visit that forces misses through the store's
levers would reach them.

**For the owner, plainly.** We ran the viewer and the server the way a reader and the deploy use them and recorded which
lines executed. Most of the code does run, and most of what does not is error handling or the slow read from disk that a
cached test never takes. What is left over is a short list: congestion and tuning variants and a raw QUIC mode, reachable
only by flags nobody sets, a telemetry recorder only the lab loads, a second painter, and a handful of functions nobody
calls. The earlier studies had found almost all of it; it stayed because every study was told not to remove anything and to
leave the choice to you, and the choice was never put to you on the decision page. The new gate check stops that from
happening again: a setting nobody sets now fails the build unless a live task owns it, and when that task ends the build
fails until the setting is gone.
