# Where the product keeps more than one path

*An inventory, 2026-12-21, read from the code at `claude/release-v0` `aa8e4958e`. Nothing is removed or decided here: each
row says what the paths are, which runs by default, who uses each, the evidence on file, what removing the others would
delete, and what would decide it. The owner settles each.*

**How it was found.** `client/`, `server/`, `deploy/` and `common/` searched for URL parameters (`q.get`, `q.has`), option
keys (`PRODUCT_KEYS`, `LAB_KEYS`), cargo features and `#[cfg]`, `clap` flags and environment variables, build variables and
alternate build files; each switch's name then searched in `lab/`, `scripts/`, `.github/`, the deploy and the tests for its
users. A "no user" below means that search found none outside the switch's own tests (`.md` files and committed result rows
not counted). Values with one path (a deadline, a count) are [`defaults.md`](defaults.md)'s, not this page's.

**Labels.** *decided*: the owner's standing word to keep the paths (source named); *open*: the owner's trade-off already on
file; *candidate*: no decision on file. "Lab" means `lab/` scripts or pages; "tests" means the repository's own tests and the
contract suite.

## Client

| # | place | paths (default first) | who uses each | evidence | removing the others deletes | decides it | label |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | transport client: `client/viewer/head.js` `CLIENTS`, `?client=`, the transport file's `client` | `ts` (WebTransport); `wasm` (Rust WebTransport); `ws` (TS over a WebSocket) | `ts`: the product; `wasm`: the gate's deploy job (`CLIENT=wasm`), the contract suite (`downloader-wasm`); `ws`: `?client=ws`, the published deploy's nginx on 443 | [`CLIENTS.md`](CLIENTS.md) §Choosing the client | `client/transport/wasm/` (~870 lines) or `ws-session.ts` (74) and its bundle | — | **decided**: the WASM client stays in prod (the owner, 2026-12-11, confirming 2026-10-16: "We want two product clients"); `ws` is the TCP fallback the deploy serves (row S8) |
| C2 | the race: `client/transport/ts/race-session.ts` | not loaded by the page | the contract suite only (`client/contract/adapters.ts`); built only without `--product`; no `lab/` user found, though [`CLIENTS.md`](CLIENTS.md) §The race says "the contract's and the lab's" | [`ARCHITECTURE.md`](ARCHITECTURE.md) §The TCP fallback | `race-session.ts` and its contract adapter | whether the contract still needs a racing session | candidate |
| C3 | AV1 decoder route: `client/decode/av1.js` | WebCodecs first; dav1d-WASM when WebCodecs refuses or fails, and alone above 10 bits | both product; `refuseWebCodecs` (`?opts`) forces dav1d in `demo-check.mjs --refuse-webcodecs` and lab | [`av1/payload-format.md`](av1/payload-format.md) §Decoder choice, per payload; [`client/evidence/browser-decode-routes.md`](client/evidence/browser-decode-routes.md) | not removable: dav1d is the only route above 10 bits and where WebCodecs is absent | — | kept by function (no single path covers every payload) |
| C4 | dav1d build variants | shipped: one single-thread SIMD build (`client/decode/wasm/build/inside.sh`, committed in `built/dav1d/`, hash-checked by the image); lab: `plain`, `simd`, `simd-mt`, `simd-prof` from `client/decode/wasm/dav1d/build.sh`, nothing committed | shipped: the product; variants: `lab/av1/delivery/*` and `lab/av1/decode/*` | `client/decode/wasm/dav1d/README.md` §The build | `dav1d/build.sh`'s variant arms | — | **decided**: "the wasm client along with everything it needs, including decoders and build tools, is considered another product path. We keep them" (the owner, 2026-10-16, [`CLIENTS.md`](CLIENTS.md) §Proposed: the WASM client and the dav1d tooling to `lab/`) |
| C5 | codec: `configOf`'s `CODECS` | `htj2k` (the exact series); `av1` (the view) | both product, per series | [`av1/adr-unit.md`](av1/adr-unit.md) §1 | not two paths for one job: the view and the exact frame are different series | — | kept by function |
| C6 | delivery: `?delivery=` (`client/viewer/pair.js` `DELIVERIES`) | `view` (the AV1 view, exact on request); `exact` (exact frames whole); `level` (an HTJ2K resolution preview, then whole) | `view`: the product; `exact`, `level`: links and the lab | `client/README.md` §Deliveries | `level` series serving and the level decode, or the `exact` link | the phone's comparison of the three | **decided** switchable for testing: "The three delivery candidates, switchable from the URL for testing" (the owner, `docs/queue-2026-11-30.md` on `claude/work-ledger`, Amendment 3) |
| C7 | data usage presets: `client/view/presets.js` | `nearby` (default); `on-demand`; `wider`; `whole-series`; aliases `?fill=0` → on-demand, `?window=v0` → wider | the setting on the page; the aliases: the lab's scripts | [`client/evidence/ask-model.md`](client/evidence/ask-model.md) §14; `claude/modes-one:docs/client/evidence/one-mode.md` (on demand not removed, the window not made default) | presets are one code path with two numbers; only the two aliases are extra (1 line) | — | **decided**: "`?window=v0` (keep-ahead) and `?fill=0` (on demand) both stay switchable" (the owner, 2026-12-09, `docs/queue-client-2026-12-09.md` on `claude/work-ledger`) |
| C8 | cine clock source: `client/view/clock.js` `SOURCES`, `View.play(…, source)`, `View.tick` | `timeout` (the product, `view.js:162`, and the lab, `lab/viewer/levers.js:83`); `raf`, `channel`, `wait`, `posted` | the four others: `client/view/clock.test.mjs` only; no product or `lab/` caller found | [`client/evidence/frame-clock-in-a-worker.md`](client/evidence/frame-clock-in-a-worker.md): "no clock verdict in Chromium from this container"; [`client/design.md`](client/design.md): "a lab's only" | four sources (~40 of `clock.js`'s 85 lines), their tests, `View.tick` and the worker's `tick` message | whether a GPU host's run of the clock protocol is still owed; if not, nothing | candidate (`View.tick` already removed on `claude/delete-lab-hooks`, not merged) |
| C9 | frame memory: `pixels` (`client/decode/frame-buffer.js`) | transferred `ArrayBuffer` (default since 2026-12-03); `"shared"` (`SharedArrayBuffer`) | `"shared"`: lab arms (24 files in `lab/`), `decoder.test.mjs` | [`client/evidence/navigation-memory.md`](client/evidence/navigation-memory.md) §7; `claude/client-calls-t:docs/client/evidence/transferred-buffer-per-frame.md` (transferred 4–6 % slower on one fill, a tie on another) | `frame-buffer.js`'s branch, the decoder's shared path, the lab's refusal, and one reason for cross-origin isolation (X1) | the owner: memory against a 4–6 % fill cost, perhaps after a phone run | **open** |
| C10 | the downloader's lab keys: `LAB_KEYS` in `client/transport/consumer.js` | off by default: `decode: false`, `survival` (on by default; `false` or deadlines), `readMin`, `startOnNeed`, `recycleAtBytes`, `decoderWorker`, `pixels` | `decode: false`: 7 lab files, tests; `survival`: 14 lab files; `readMin`: 3; `startOnNeed`: 5; `recycleAtBytes`: 2; `decoderWorker`: the dispatch contract and 11 lab files | `claude/delete-lab-hooks:docs/client/evidence/lab-hooks.md` (`startOnNeed`, `recycleAtBytes`, `readMin` removed there, product −123 +7, not merged) | per key, as that page lists | that branch's review, then the owner | `recycleAtBytes` **decided** kept ("(2) `recycleAtBytes` kept", the owner, 2026-12-09, `docs/queue-client-2026-12-09.md`); the rest candidate |
| C11 | the page's lab parameters: `client/viewer/head.js` (`opts`, `wt`, `hash`, `metadata`, `post`, `origin`, `busy`, `cine`, `check`, `deadline`, `mutate`, `trace`, `settle`, `after`) | refused unless the host serves `lab/viewer/levers.js` (only the dev host and the dev image) | the lab's harnesses and the viewer check | `client/README.md` §The viewer | one `import()` and the refusal (~6 lines in the product); `lab/viewer/levers.js` stays in `lab/` | — | one door by design; listed for completeness |
| C12 | `?view=` (`client/viewer/viewer.js:273`) | only `worker` is accepted; anything else is refused | no user sets it | [`client/design.md`](client/design.md) §Decided, one view | 1 line | nothing: one value | candidate (a refusal kept for old links) |
| C13 | opening: a dialling link (`?port=`, `client/viewer/dial-link.js`) or the transport file | the transport file; the link dials before the metadata | both product: the list page writes dialling links | [`client/evidence/open-dial-first.md`](client/evidence/open-dial-first.md) | `dial-link.js` (65) and the head's early dial, or the transport file read | whether old links must keep working | candidate |
| C14 | wire buffers: `FrameSession`'s `wireBuffers` | a ring of `decoders × perDecoder + 2` (the downloader always sets it); `0`, one buffer a frame | `0`: the contract suite only (`ring.ts`) | [`decode/README.md`](decode/README.md) §The wire buffer ring | the per-frame branch of `WireBuffers` | nothing: one value in the product | candidate |
| C15 | the native client: `client/native` (Rust, raw QUIC, wgpu) | not on the served path; off the default build (`-p native-client`) | `client/paint/native.mjs`, `window.mjs` | [`native/README.md`](native/README.md) | the crate, the server's `--raw-quic` (S9) | the owner resuming it | **decided** paused and kept: "for now, we are pausing the native path. we will merge it, and in the future keep experimenting with it" (the owner, 2026-11-15) |

## Server

| # | place | paths (default first) | who uses each | evidence | removing the others deletes | decides it | label |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | tile miss: feature `uring` (default on), `WTPACS_READ_PATH=auto\|pool`, `--force-pool-reads` (lab-levers) | io_uring; the blocking pool | pool: `scripts/gate.sh` (`cargo check --no-default-features`), `lab/scripts/workstation_run.sh`, `lab/disk-access-bench`, `lab/scripts/cold_series.sh`, `fill_order_cells.sh`; three switches for one choice | [`adr/disk-access.md`](adr/disk-access.md) | the pool cannot go (it is also the fallback where io_uring is refused); the env var or the flag could, one of them | whether two lab switches for the same arm are wanted | candidate (the overlap) |
| S2 | congestion controller: `--congestion` (`server/src/transport/tuning.rs`) | `bbr`; `cubic`; `cubic-restart`; `bbr-bound`; `cubic-classify` (feature `lab-classify`) | `cubic`: `lab/scripts/first_ask_cells.sh`, `controller_*.sh`; `cubic-restart`: `first_ask_cells.sh`, `blink_cells.sh`, `lab/loss-class`, `lab/av1/delivery/*`; `bbr-bound`: no user found; `cubic-classify`: `lab/cc-classify` | [`defaults.md`](defaults.md) (`bbr`, `adr/stream-shape.md` §Adopted); [`transport/design.md`](transport/design.md) open question T1 ("withdraw `bbr`, retire `bbr-bound`?") | `bbr-bound`: `loss_bound.rs` (261 lines); `cubic-restart`: `restart.rs` (341) | the loss mix on real links (T1), the owner | **open** (T1); `bbr-bound` alone has no user |
| S3 | `--websocket` | off in the binary; **always on in the deploy** (`deploy/compose.yml`, `compose.host.yml`) | the deploy, `?client=ws`, `client/contract/run_wire.sh`, `lab/origin`, `lab/admission`, `lab/stream-shape`, `lab/cert-swap` | [`WIRE.md`](WIRE.md) §The WebSocket mapping; [`ARCHITECTURE.md`](ARCHITECTURE.md) §The TCP fallback | `websocket.rs` (240) and `ws-session.ts` | — | kept by function (the fallback where QUIC is blocked); a binary default unlike every deploy's is a candidate |
| S4 | `--raw-quic` | off | the paused native client only (`client/native/src/transport.rs`, `client/paint/window.mjs`) | [`WIRE.md`](WIRE.md) §The raw QUIC mapping | `serve_raw` (~60 lines), `QuicSession::Raw` | C15 | **decided** with C15; "the native protocol off by default" (the owner, 2026-12-09) |
| S5 | `--opening-ask` | `true`; `false` | nothing passes `false` (`lab/scripts/first_ask_cells.sh` passes the bare flag, the default) | `client/README.md` (one mention) | the flag and `parse_opening_ask` | nothing: one value | candidate |
| S6 | feature `lab-levers`: `--hold-sessions`, `--reply-repeated-initial`, `--fill-resumes-after-asks`, `--stall-after-bytes`, `--segmentation-offload`, `--send-window-follows-cwnd`, `--advise-tile-names`, `--force-pool-reads` | all off (segmentation offload on) | no user found for `--hold-sessions` (only `lab/disk-access-bench/arms/*.patch`), `--reply-repeated-initial` (also needs `scripts/patch_crate.sh`'s patched quinn-proto), `--fill-resumes-after-asks`; the others have lab scripts (`recycle_cells.sh`, `lossy_link_levers.sh`, `lab/ranked-deep-cause`, `tile_advice_ab.py`, …) | `server/README.md`; [`transport/transport-conclusions.md`](transport/transport-conclusions.md) §3; [`client/evidence/ask-during-a-fill.md`](client/evidence/ask-during-a-fill.md); [`adr/disk-access.md`](adr/disk-access.md) §9 | per flag, its branch; the three unused, a few dozen lines and their tests | whether a closed measurement will be re-run | candidate (the three unused); the rest lab arms, off the product build |
| S7 | feature `lab-frame-cache` and `LAB_FRAME_CACHE_BYTES/ADMIT/MUTATE` | off | `lab/disk-access-bench/frame_cache_ab.py`, the dev image; `MUTATE=stale`: no user found | [`adr/disk-access.md`](adr/disk-access.md) §13 | `lab_frame_cache.rs` (59) and a second `read` | — | lab arm, off the product build |
| S8 | feature `telemetry` | off | the dev image, `scripts/gate.sh`, `lab/scripts/deep_queue_cells.sh`, `telemetry_e2e_baseline.sh` | [`adr/telemetry-server-pipeline.md`](adr/telemetry-server-pipeline.md) | `RecordedPipeline` and ~70 `cfg` sites with S6, S7 | — | lab, off the product build |
| S9 | feature `cert-compression` | off | `scripts/gate.sh` (builds it), `lab/scripts/cert_chain_cells.sh` | [`ARCHITECTURE.md`](ARCHITECTURE.md) §What production adds | feature wiring only, no `cfg` in `src/` | whether a deploy turns it on | candidate |
| S10 | `--series` or `--root` | one of the two, required | the deploy runs `--root` (`EVERY_SERIES=1`); the gate and the lab, both | `deploy/README.md` | — | not two paths for one job | kept by function |
| S11 | test-only state in product code: `frame_store.rs` `nowait_cap`, `read_path.rs`'s `cfg(all(test, uring))` thread-local, `Link::Detached` under `cfg(test)` | — | tests | — | — | — | listed: compiled out of the product |

## Deploy and common

| # | place | paths (default first) | who uses each | evidence | removing the others deletes | decides it | label |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D1 | image build: `deploy/Containerfile` or `Containerfile.prebuilt` | `Containerfile`; `.prebuilt` wraps a binary built elsewhere | `.prebuilt`: `deploy/README.md`, `deploy/server_start_test.sh` (its stage matches), `scripts/check_lab_absent.sh`; nothing in CI or the deploy builds it | `deploy/README.md` ("`docker build` runs in the daemon, so the compile cannot be pinned to chosen cores there") | the file (15 lines), its section and check | whether a pinned-core build is still wanted | candidate |
| D2 | `deploy/build-arm64.sh` (cross-build under emulation) | CI's native arm64 runners (`.github/workflows/image.yml`) | no script or CI runs it | `image.yml` ("one runner per platform, not emulation") | the file (41 lines) | nothing | candidate |
| D3 | network: `compose.yml` alone (published ports) or with `compose.host.yml` (host network) | host network in production (`deploy.sh`, `renew.sh`) | published: the gate's deploy job, `lab/host/deploy.sh published`; with it, nginx's WebSocket tunnel (published only) | [`transport/network-mode.md`](transport/network-mode.md); `deploy/README.md` (host mode, the owner, 2026-12-01) | the overlay or the published path and its tunnel | the gate running host mode | candidate |
| D4 | TLS: `TLS_DIR` (`./no-tls` default) | a self-minted 10-day certificate pinned by hash, restarted every 9 days; a supplied certificate | supplied: production (`host-setup.sh`); minted: the gate, local runs, the lab host | `deploy/README.md` | the minting, the hash, the restart | — | kept by function (the gate has no trusted certificate) |
| D5 | `SERVER_FEATURES`, `WEB_SET` | empty and `product`; the dev image sets `telemetry lab-levers lab-classify lab-frame-cache` and `dev` (seven `lab/` files, nginx's `/lab/`) | dev: `image.yml`'s `<commit>-dev`, `lab/host/deploy.sh` | `deploy/README.md` | the dev image | — | **decided**: "images choose what they carry by build flags" (the owner, 2026-12-11) |
| D6 | `VIEWS` (`deploy/web-files.sh`) | `view` only; anything else refused | no user sets another | `deploy/README.md` | the variable and its refusal | nothing: one value (the other candidate was removed 2026-12-15) | candidate |
| D7 | `CLIENT` | `ts`; `wasm` (the gate); `ws` is the page's `?client=` only | — | C1 | — | — | **decided** with C1 |
| D8 | `EXACT_SERIES` and the `pair` profile; `VISIT_REPORTS` | off; on | `pair`: `lab/host/deploy.sh`, `lab/page-open`; `VISIT_REPORTS=0`: the gate, the lab host | [`adr/telemetry-in-production.md`](adr/telemetry-in-production.md) §4 | the profile; the switch | — | lab and gate switches, listed |
| D9 | one-value deploy settings: `MEMLOCK`, `NOFILE`, `SERVER_CPUS=2`, `TLS_PORT=443`, `RESTART_AFTER`; `REGISTRY`, `BUILD_CA` (mirror hooks) | one value each | no override found in CI or the deploy; the hooks: `lab/scripts/workstation_run.sh`, `lab/container-bench` | [`defaults.md`](defaults.md) §Deploy | — | — | values, [`defaults.md`](defaults.md)'s |
| D10 | `deploy/wtpacs_io_uring.te` (an SELinux module) | not shipped ("untried", `deploy/README.md`) | `lab/scripts/workstation_run.sh` | `deploy/README.md` | the file | — | candidate |
| M1 | `common/` | no features and no `cfg` but tests; `series-bundle`'s `VERSION = 1` accepts one version | — | — | — | — | nothing to settle |

## Cross-origin isolation (X1)

**What the code says.** `configOf` in `client/transport/consumer.js` refuses to start a decoding downloader on a page that is
not cross-origin isolated: "the cine's clock waits on a SharedArrayBuffer: serve the page cross-origin isolated". The deploy's
nginx (`deploy/nginx/wt-pacs.conf.template`) and `server/dev-server.py` send COOP `same-origin`, COEP `require-corp` and
CORP `same-origin`, the nginx comment's reason: "The page needs SharedArrayBuffer and a 5 us performance.now()".

**What the code does now** (read at the tip, *measured* by nothing: a reading):

* The product's cine runs on source `timeout`, a worker `setTimeout` (`client/view/view.js:162`, called with no source from
  `client/viewer/viewer.js:138`). The `wait` source, the only clock that blocks on a `SharedArrayBuffer`, has no caller but
  `client/view/clock.test.mjs`. **The guard's stated reason no longer holds for the product.**
* Pixels cross in a transferred `ArrayBuffer` since 2026-12-03; a `SharedArrayBuffer` only under the lab's
  `pixels: "shared"` (C9).
* The shipped decoders are single-thread: dav1d is built `-msimd128` without `-pthread` (`inside.sh`), OpenJPH likewise; the
  WASM transport client's build names no atomics. Only the lab's `simd-mt` dav1d would need threads.
* What still needs isolation: the lab's arms (`pixels: "shared"`, the `wait` clock, `simd-mt`, the lab pages that wait on
  `crossOriginIsolated`), the contract suite and the painter's checks (`client/contract/dispatch-rig.ts`,
  `client/paint/check.html` build `SharedArrayBuffer`s), and the timer's resolution. The W3C High Resolution Time spec,
  §4 *coarsen time* (fetched 2026-12-21): "Let time resolution be 100 microseconds, or a higher implementation-defined
  value." and "If crossOriginIsolatedCapability is true, set time resolution to be 5 microseconds, or a higher
  implementation-defined value." So without isolation every stamp the page and its workers take (the telemetry's, the
  lab's) is no finer than 100 µs (*theory*, from the spec; not measured here).

**What removing it would change** (*theory*): the guard (3 lines) and its test; the headers could stay or go. Kept, they
cost every cross-origin subresource a CORP header or a CORS fetch, which the page has none of today. Dropped, `pixels:
"shared"` and the `wait` clock stop working on the deployed host, and a stamp is no finer than 100 µs.

**What decides it.** C9 (if the owner goes back to shared frames, isolation is required again) and whether a 100 µs stamp is
fine enough for the telemetry the owner compares by. Either way the guard's message is wrong today; correcting it changes no
behaviour.

## Proposed for settling first

Each is cheap, has evidence on file, and none is a trade-off the owner has open; the order is by what it simplifies.

1. **X1, the guard's reason.** The product no longer uses a `SharedArrayBuffer`; the guard and `client/README.md`'s paragraph
   "The page must be cross-origin isolated" state a reason the code dropped.
   *Evidence:* this page's reading of `view.js`, `viewer.js`, `clock.js`, `frame-buffer.js` and the decoder builds; the
   spec's 100 µs. *Decides:* C9 first; then whether the 5 µs timer alone justifies the headers.
2. **C8, the four unused clock sources.** No product or lab caller; the evidence page gave no verdict and the design calls
   them a lab's only. *Decides:* whether the clock protocol's GPU run is still owed (the evidence page names it as what
   decides). Deletes ~40 product lines, their tests and `View.tick`.
3. **S6 and S2, server levers with no user**: `--hold-sessions`, `--reply-repeated-initial` (with its patched crate),
   `--fill-resumes-after-asks`, `bbr-bound` (261 lines), `LAB_FRAME_CACHE_MUTATE=stale`. *Evidence:* the searches above;
   each lever's page holds its closed measurement. *Decides:* whether any measurement will re-run them.
4. **One-value switches**: S5 `--opening-ask`, C12 `?view=`, C14's per-frame wire buffers, D6 `VIEWS`. *Evidence:* no
   caller sets another value. *Decides:* nothing beyond whether old links or scripts must still be refused by name.
5. **Unused build paths**: D1 `Containerfile.prebuilt`, D2 `build-arm64.sh`, D10 the SELinux module. *Evidence:* no CI or
   deploy runs them. *Decides:* the owner's use of a pinned-core or emulated build.
6. **C10's three keys**, already removed on `claude/delete-lab-hooks` with its evidence; waiting on that branch's review.

**Not proposed** (the owner's word keeps them, or a trade-off is open): C1, C4, C6, C7, C15/S4, D5, `recycleAtBytes` (decided);
C9 and S2's `bbr`/`cubic-restart` (open).

## Product and lab

*Where code sits on the wrong side of the line between the product and `lab/`, or where a change on one side breaks the
other. Read 2026-12-21 at `claude/release-v0` `aa8e4958e`; nothing changed. Each row proposes one thing; the owner decides.*

**The rule on file.** [`lines/release.md`](lines/release.md) §Decisions (2026-11-04, corrected 11-11): "product code never
imports `lab/`, no lab code sits inside product modules, nothing from `lab/` enters the deploy image or the default
build; `scripts/check_lab_absent.sh` enforces it". The check holds only the last clause: the first two are broken by
rows B1–B3, B11–B13 below. The owner's rule of 2026-12-10 (the coordination line, `claude/work-ledger:docs/lines/coordination.md`, *Where
candidates live*): "`lab/` holds experiments and harness, never a product candidate". The proposal of 2026-11-11 that
counted the ties to `lab/` ([`reviews/lab-off-main.md`](reviews/lab-off-main.md), T1–T8, its option E "product test
support out") has no answer on file; its T4–T6 are all still here (B11, B12, B16).

**How it was found and checked.** Two searches. The first named `lab/` in every product file (`client/`, `server/`,
`common/`, `carrier/`, `ingest/`, `tools/`, `deploy/`, `scripts/`, `.github/`) and every product path in `lab/`'s imports.
The second, by a sub-agent told not to search for `lab/`, went by mechanism: cargo members and optional dependencies,
`#[path]`, `cfg` gates, environment variables, banner lines, `sys.path`, computed `import()`, query keys, CI and image
files. Every row below was found by both, except where *found by* says otherwise. Whether a row reaches the shipped
image was read from `deploy/Containerfile` (`SERVER_FEATURES` empty for prod), both ignore files, `deploy/web-files.sh`
and `.github/workflows/image.yml`, and checked by running, on this tree: `scripts/check_lab_absent.sh` (OK: no lab
crate, source or module in the images or the default build), `server/scripts/check_telemetry_absent.sh` (OK), and
`strings` on the default release binary (it holds `reply_repeated_initial`, `segmentation_offload=false` and
`telemetry=absent`). Git evidence is from this clone, which is shallow (1 156 commits from the tip): an older break
would be missed.

| # | crossing (direction) | in the shipped image? | what breaks, and evidence | proposal; its cost; the argument against |
| --- | --- | --- | --- | --- |
| B1 | `server` → `lab/server-telemetry` (feature `telemetry`, S8): `lib.rs` `pub use server_telemetry as record`, 24 `cfg` sites in six files; the crate takes quinn's connection and stats types from the server | no: feature off in prod; compiled into the dev image | a product change to what the server hands the sampler is an edit of a lab file, and a lab branch editing the same function clashes. **Happened**: V0-SIMPLIFY-SERVER (merged `a7a6e2d02`, 12-09) rewrote `lab/server-telemetry/src/path.rs`'s sampler to `sample(&ConnectionStats, closed)`; `claude/migration-official` (`9d1c98fe4`, `29ed6b663`, 12-07) changed it to `sample(&PathStats, remote)`; four branches wait unmerged (`docs/queue/MIGRATION-DOCS-INTO-RELEASE.md` on `claude/work-ledger`) | **move** `lab/server-telemetry` → `server/telemetry/`, still behind the off-by-default feature: it is code the server compiles, with the server's types, so the server's line owns and reviews it, and `lab/` keeps the readers of its rows. Cost: 19 files name the path (10 in `docs/`), two `Cargo.toml`, the Containerfile and both ignore files, `check_lab_absent.sh`. Against: a move does not stop two branches editing one function; the clash would have happened at the new path too. It changes who is expected to carry the edit, not whether one is needed |
| B2 | `server` → `lab/cc-classify` (feature `lab-classify`, `--congestion cubic-classify`, S2), 5 `cfg` sites | no (feature off; `check_telemetry_absent.sh` checks its controller is absent) | a quinn-proto upgrade edits a lab crate. Evidence of a break: none in this clone. Its verdict is in: "Rule: not default, in both readings … `cubic-classify` stays a lab flag" ([`transport/transport-conclusions.md`](transport/transport-conclusions.md) *Measured: CLASSIFY*, 2026-10-14) | **cut** the link: drop the feature, the dependency and `Congestion::CubicClassify`; the crate and its rows stay in `lab/` at the commit that measured it. Cost: ~10 lines in `server/`, the crate leaves the root workspace. Against: a re-run (DELAYCUT never started) restores it from git |
| B3 | `server` → `lab/disk-access-bench/src/frame_cache.rs` by `#[path]` (`server/src/media/lab_frame_cache.rs`, feature `lab-frame-cache`, S7) | no (feature off); the build stage copies the file | an edit to the bench's file breaks the server's feature build, and the dev image did not build without it: `7742e8f00` (12-11) "Without it the dev server failed to build". The cache is a product candidate: its trade-off stands and "the port is a proposal" ([`adr/disk-access.md`](adr/disk-access.md) §13) | **move** `frame_cache.rs` to `server/src/media/frame_cache.rs`, where the 12-10 rule puts a candidate; the bench reaches it through `series-server`, which it already depends on. Cost: one file, the `#[path]`, the Containerfile line and two ignore lines. Against: the candidate has not moved since 10-16; if S7 is cut, this row goes with it at no cost |
| B4 | root workspace members `lab/cc-classify`, `lab/server-telemetry`, `lab/noise-ingest` (`Cargo.toml`); the image's build stage must copy all three (`Containerfile` 27–32) | no (not `default-members`; build stage only) | the prod image's build fails if any of the three is missing or renamed. `noise-ingest` is named by no product crate; it is the Rust ingest's σ_min candidate, parked "until phase 2's window" ([`av1/noise-point.md`](av1/noise-point.md) §Measured, [`lines/codecs.md`](lines/codecs.md)) | **move** `lab/noise-ingest`'s crate to `ingest/noise-sigma/` (beside `from-parser`, which it would join), its rows staying in `lab/`. Cost: one member path, Containerfile 31–32, two ignore lines, one doc. Against: a parked candidate the PCS team may own; moving it into `lab/`'s own workspace instead would take it out of the product's build and lock altogether, at the price of breaking the 12-10 rule. B1 and B2 settle the other two |
| B5 | lab-only state compiled ungated into the default server: `Sessions`' `advise_tile_names`, `stall`, `cwnd_follows`, `fill_resumes` (`transport/server.rs` 174–178); `TransportTuning`'s `reply_repeated_initial`, `segmentation_offload` (`tuning.rs` 80–85); `FrameStore::force_pool_reads`, `advised`, `with_index`; `FillReader::two_frames`; `Planner::fill_resumes`; the banner's `telemetry=absent`. *Found by*: the second search (the first had only the tuning fields) | yes, inert: each is set only by `lab_levers.rs` or a bench; `strings` finds three of their names in the prod binary | none observed: each is a bool or an `Option` read once. They make a reader of the product read the lab's levers | **leave**; the levers with no user go with S6. Cost: none. Against: gating each under `lab-levers` would add ~20 `cfg` sites, the shape that made B1 clash |
| B6 | `patches/quinn-proto-0.11.19-reply-repeated-initial.patch`, applied by `patched/quinn-proto/build.rs` to every build, for the lab lever `--reply-repeated-initial` (S6: no user) | **yes**: the patched handshake code is in the prod binary, off at run time | every quinn-proto upgrade re-ports a lab lever's patch to the shipped dependency. Evidence of a break: none in this clone | **cut** with S6: the patch, the field, the flag. Cost: one patch file and ~15 lines. Against: the measurement it served cannot re-run without it (restored from git) |
| B7 | `lab/` patches against product source: 14 files in `lab/disk-access-bench/arms`, `lab/view-dk/opening`, `lab/ranked-deep-cause`, `lab/read-ahead`; the gate checks that the two `arms/` patches still apply to `server/` (`gate.sh` 101–102). *Found by*: the second search (the first had `arms/` only) | no | a product edit near their hunks (`server/Cargo.toml`, `read_path.rs`, `uring_reader.rs`, `banner.rs`) fails the gate on a closed lab arm. Evidence of a break: none in this clone | **cut** the gate step: a closed arm's patch applies at the commit its result names, as the twelve unchecked ones already do. Cost: one gate step. Against: the arm can no longer be re-run on a newer tree without re-porting |
| B8 | `lab/` crates on product crates: `container-bench`, `disk-access-bench` → `series-server` (its `pub mod media`); `window-harness` → `native-client`, `fod`, `frame-envelope`, `series-bundle` | no | a product API change breaks a lab crate; the gate's `cd lab && cargo test` (`gate.sh` 374) catches it, and the product's author fixes it | **leave**: the lab measuring the product through its library is the intended direction. Against: it is one reason `FrameStore` and the readers are `pub` |
| B9 | `client/viewer/head.js` → `/lab/viewer/levers.js` (C11); the dev web set serves it and six more `lab/` modules (`web-files.sh`, nginx `location /lab/`) | the import ships; the file does not, so the page refuses (`web-files_test.sh`, `crafted.mjs`, `check_lab_absent.sh`) | a change to what levers set breaks the dev page; the gate runs `lab/viewer/levers.test.mjs` | **leave**: the one decided path from a page to `lab/` |
| B10 | lab seams in the shipped client: `LAB_KEYS` (C10); `View`'s `lab` option, `view-worker.js`'s computed `import(lab.check)`, the painter's `settle` hook; `controller.js` `ledger({flip})`; the boot stamps "for the lab's ledger"; the downloader's computed transport and `decoderWorker` URLs; `presets.js` `ALIASES` (C7); `refuseWebCodecs` (C3). *Found by*: the second search for the hooks and stamps | yes, inert without `levers.js` | a client refactor must keep the seam's shape for `lab/viewer/levers.js` and `hooks.js`; product commits that also edited `lab/viewer`: `3d9e25c4e` (12-01, ask-order settings removed), `a3a24708d` (12-03, transferred frames the default) | **cut by a named interface**: the `lab` object `levers.js` returns is already the one seam; name its fields in one place (`client/README.md` §The viewer), so a product change sees the contract it is breaking. Cost: a paragraph. Against: C10 and C11 may remove most of it |
| B11 | product checks and tests that import or run `lab/` helpers (lab-off-main T4): `client/paint/check.mjs` → `lab/order.mjs`; `settle-check.mjs` → `lab/opfs-cache/browser.mjs`; `client/view/presets.test.mjs` → `lab/view-dk/trace.mjs`; `client/viewer/demo-check.mjs` runs `lab/scripts/link_impair.py`; `client/paint/cells.mjs` and `client/decode/wasm/dav1d/make_*.sh` run `lab/scripts/gen_frame_pnm.py`; `client/paint/window.mjs` and `client/native/src/view.rs` read `lab/fixtures/window_grey16`; and one product check living in `lab/`: `lab/page-open/stale-port.mjs`, run by the gate as a "client:" step (`gate.sh` 208, *found by* the second search) | no (checks are kept out of the web set; `check_lab_absent.sh`) | a lab edit can red a product check; a lab clean-up can delete one (`stale-port.mjs`). Product commits that also edited the lab helper: `bd438f103` (12-16, presets renamed: `lab/view-dk`, `lab/read-ahead`) | **move** `lab/page-open/stale-port.mjs` to `client/viewer/`; **leave** the helpers (`lab/order.mjs` is named by 119 files, `link_impair.py` by 77). Cost: one file and one gate line. Against: lab-off-main E moves all of them; that is worth it only if `lab/` leaves `main` |
| B12 | the product's served series are made through `lab/` (lab-off-main T6): `scripts/demo-series.sh` runs `lab/av1/fetch_data.sh` and `lab/av1/tools/ingest_coded.py` (the ingest's command) and imports `lab/av1/size.py`'s `Set` (the set reader); `ingest/from-parser/same.py` (the gate's two-ingest equivalence) imports `size`; `ingest/coded-frames/make_golden.py` (the contract's golden payloads) and `lossy_test.py` run `ingest_coded.py` | no (series are data, copied to the host) | a lab edit to `size.py` or `ingest_coded.py` changes what the demo serves and what the product's tests compare. Evidence of a break: none in this clone | **move** `ingest_coded.py` and `size.Set` into `ingest/coded-frames/` (product function, against the 12-10 rule); `fetch_data` stays the fixtures' tool. Cost: 68 files name `ingest_coded.py`, 33 import from `lab/av1`; a shim at the old path would keep the lab's callers. Against: the largest repoint here, for a break not yet seen |
| B13 | `deploy/agent.py`, the deploy host's agent (`wt-pacs-deploy.service`), imports `runner` (`COMMIT`, `answer`, `cleaned`, `git`, `hidden_of` …) from `lab/host/`. *Found by*: the second search only | not in an image; it runs on the deploy host | a lab-host change to `runner.py` changes the production deploy's agent; the gate runs `lab/host/runner_test.py` and `deploy/agent_test.py`. Evidence of a break: none in this clone | **move** the shared part of `runner.py` to `deploy/`, and let `lab/host` import it from there (the lab → product direction). Cost: one module, two imports, their tests. Against: both hosts deliberately share one protocol; the move keeps that and only changes its owner |
| B14 | the gate, CI and tooling run `lab/`: 14 `lab:` steps and four `client:` steps that run `lab/` code in `gate.sh`; `gate.yml` installs `lab/av1/requirements.txt` and fetches fixtures with `lab/av1/fetch_data.sh`; `image.yml` builds the dev image with the lab features; `scripts/perf_nightly.mjs`, `perf_counts.mjs`, `pgo_build.sh` (trained on `lab/fixtures`, run by no CI or deploy); `server/dev-server.py` serves `lab/` | no | a product change that breaks a gated lab tool fails the gate: the protection B15 lacks | **leave** |
| B15 | `lab/` modules that import product internals and are run by no gate step: `lab/av1`, `devices`, `decode-bench`, `faultbench`, `harness`, `htj2k-tiles`, `downloader-cost`, `stream-shape`, `visit-report`, `view-dk`. *Found by*: the first search, which resolved every named import | no | they break unseen. **Broken now**: `lab/view-dk/order-compare.mjs` and `dk-exact.mjs` import `wantFrom` and `windowOrder`, which `client/view/controller.js` no longer exports (run: `SyntaxError … does not provide an export named 'wantFrom'`); `lab/av1/delivery/total-time/deflate-worker.js` imports `units` from `av1-frame.js`, which now lives in `av1-payload.js`. 109 named imports resolve; the five that do not are these, and one names a bundle a build writes (`ws-session.js`) | **leave** the direction; a lab tool's evidence file names the commit it runs at, and a broken tool is fixed by the row that re-runs it. Cost: none. Against: a gate step resolving every named import (~30 lines) would catch it, and would hand each product change the lab's dead tools |
| B16 | `client/decode/wasm/dav1d/build.sh`, `exact.mjs`, `make_*.sh`: `BUILD` defaults to `lab/.av1-build` (T5) | no | nothing: an untracked directory name | **leave** (a rename prevents no failure) |

**The rule the proposals imply.** Code the product compiles, deploys or tests lives in the product tree, even when only
a lab feature turns it on; `lab/` imports the product, and the product names `lab/` only through `head.js`'s gate and the
helpers and fixtures its checks list by name. A lab arm whose verdict is in leaves the product's source, features,
patches and gate steps with that verdict, and keeps its own code at the commit that measured it.

**Could the gate hold it?** The first sentence, yes: `check_lab_absent.sh` gains three greps — no path dependency or
`#[path]` from `server/` or `common/` into `lab/`, no root workspace member under `lab/`, and no file outside `lab/`,
`docs/`, the gate and CI naming a `lab/` path but `head.js` and a short allow-list (B11's helpers). After B1–B4, B11–B13
it would pass. The second sentence is a judgement on each verdict and no check can hold it; B5's inert fields fall on
the same side.

**Limits.** One tree, one commit, read by text search and two runs of the existing checks; a crossing through a computed
name (B10's URLs) is found only where a comment or a lab caller names it. The clone's history is shallow, so "no
evidence of a break" means none in 1 156 commits. Nothing was timed; no fixture is involved; costs are file counts from
`git grep`, not estimates of review time.

*In plain words:* the product and the lab are tangled in sixteen places. Most are harmless or protected by the gate. Five
are worth fixing because they have broken or will: the server's telemetry and frame cache live in `lab/` although the
server compiles them (one of them caused today's clash); a measured-and-rejected congestion controller and an unused
handshake patch still ride in the product; and the production deploy agent and the demo's data pipeline borrow lab
scripts. Three lab tools are already broken by product changes nobody saw. Moving the five takes a few files each;
the gate can then enforce the boundary with three more searches.

## Found on the way (not changed here)

* `client/README.md` §*A frame can be transferred instead of shared* says `pixels: "transfer"` is "a lab setting, off by
  default": inverted since 2026-12-03 (the setting is `pixels: "shared"`, and transfer is the default).
* [`transport/design.md`](transport/design.md) §Decided names `cubic-restart` "the default controller"; the code's default is
  `bbr` (`tuning.rs`, `#[default]`), as [`defaults.md`](defaults.md) says.
* [`client/design.md`](client/design.md) says "Behind a lab setting only: the ring of slots"; no such setting is in the
  client at the tip (the lab's `wireBuffers` lever was removed; the ring is always on, C14).
* [`CLIENTS.md`](CLIENTS.md) §Choosing the client says the race "stays the contract's and the lab's"; no `lab/` user found.

**Limits.** A reading of one tree at one commit, by text search: a switch reached by a computed name, or a user outside this
repository (the owner's own scripts), would be missed. Nothing was run or timed; the per-file line counts are `wc -l`, the
"deletes" columns are estimates from the files named. No fixture is involved.
