# Where the product keeps more than one path

*An inventory, 2026-12-21, read from the code at `claude/release-v0` `aa8e4958e`. Nothing is removed or decided here: each
row says what the paths are, which runs by default, who uses each, the evidence on file, what removing the others would
delete, and what would decide it. The owner settles each. Corrected the same day from the review's findings (M1, m1–m5,
n1–n2, `docs/queue/PATHS-INVENTORY-REVIEW/findings.md` on `claude/work-ledger`) and S1 re-read; a proposal for each row:
§Proposals.*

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
| C10 | the downloader's lab keys: `LAB_KEYS` in `client/transport/consumer.js` | off by default: `decode: false`, `survival` (on by default; `false` or deadlines), `readMin`, `startOnNeed`, `recycleAtBytes`, `decoderWorker`, `pixels` | `decode: false`: 7 lab files, tests; `survival`: 14 lab files; `readMin`: 3; `startOnNeed`: 5; `recycleAtBytes`: 2; `decoderWorker`: the dispatch contract and 11 lab files | `claude/delete-lab-hooks:docs/client/evidence/lab-hooks.md` (`startOnNeed`, `recycleAtBytes`, `readMin` removed there, product −123 +7, not merged) | per key, as that page lists | that branch's review, then the owner; settling takes `startOnNeed` and `readMin` from it and leaves its `recycleAtBytes` deletion out (the branch predates the owner's keep) | `recycleAtBytes` **decided** kept ("(2) `recycleAtBytes` kept", the owner, 2026-12-09, `docs/queue-client-2026-12-09.md`); the rest candidate |
| C11 | the page's lab parameters: `client/viewer/head.js` (`opts`, `wt`, `hash`, `metadata`, `post`, `origin`, `busy`, `cine`, `check`, `deadline`, `mutate`, `trace`, `settle`, `after`) | refused unless the host serves `lab/viewer/levers.js` (only the dev host and the dev image) | the lab's harnesses and the viewer check | `client/README.md` §The viewer | one `import()` and the refusal (~6 lines in the product); `lab/viewer/levers.js` stays in `lab/` | — | one door by design; listed for completeness |
| C12 | `?view=` (`client/viewer/viewer.js:273`) | only `worker` is accepted; anything else is refused | `?view=worker`: five `lab/` scripts (`ranked-deep-cause`, `asks-first`, `window-v0/jump.mjs`, `read-ahead`, `av1/delivery/total-time`); `?view=page`, refused: `lab/proposals/r5_cells.mjs`, `link_cells.mjs` and `lab/viewer/navigation-memory.mjs` (its `--view` default), all stale | [`client/design.md`](client/design.md) §Decided, one view | 1 line | whether a stale `?view=page` link should fail loudly or run the one view silently | candidate (a refusal kept for old links and stale lab scripts) |
| C13 | opening: a dialling link (`?port=`, `client/viewer/dial-link.js`) or the transport file | the transport file; the link dials before the metadata | both product: the list page writes dialling links | [`client/evidence/open-dial-first.md`](client/evidence/open-dial-first.md) | `dial-link.js` (65) and the head's early dial, or the transport file read | whether old links must keep working | candidate |
| C14 | wire buffers: `FrameSession`'s `wireBuffers` | a ring of `decoders × perDecoder + 2` (the downloader always sets it); `0`, one buffer a frame | `0`: the contract suite only (`ring.ts`) | [`decode/README.md`](decode/README.md) §The wire buffer ring | the per-frame branch of `WireBuffers` | nothing: one value in the product | candidate |
| C16 | diagnostic views in the product page: `?overlay=1`, `?strip=1` (`client/viewer/viewer.js:31,33,387`; `strip.js`) | off | `lab/net-client/exact.mjs:49`, `lab/proposals/*`, `lab/viewer/check-page.js:42` | — | the overlay's text and `strip.js` (loaded only on `?strip=1`) | — | candidate |
| C15 | the native client: `client/native` (Rust, raw QUIC, wgpu) | not on the served path; off the default build (`-p native-client`) | `client/paint/native.mjs`, `window.mjs` | [`native/README.md`](native/README.md) | the crate, the server's `--raw-quic` (S9) | the owner resuming it | **decided** paused and kept: "for now, we are pausing the native path. we will merge it, and in the future keep experimenting with it" (the owner, 2026-11-15) |

## Server

| # | place | paths (default first) | who uses each | evidence | removing the others deletes | decides it | label |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | tile miss: feature `uring` (default on), `WTPACS_READ_PATH=auto\|pool`; and `--force-pool-reads` (lab-levers), which is not this choice | io_uring; the blocking pool | pool: `scripts/gate.sh` (`cargo check --no-default-features`), `lab/scripts/workstation_run.sh` (`WTPACS_READ_PATH`), `lab/disk-access-bench`; `--force-pool-reads` turns the page-cache try off (`frame_store.rs` `force_pool_reads`: `nowait = false`), so every read is a miss down whichever path runs: the store's miss lever (`cold_series.sh`, `fill_order_cells.sh`, `CLAUDE.md` §Measurement) | [`adr/disk-access.md`](adr/disk-access.md) | the pool cannot go (it is also the fallback where io_uring is refused); the feature off is the build for a host without io_uring | — | kept by function (corrected: the first reading counted three switches for one choice) |
| S2 | congestion controller: `--congestion` (`server/src/transport/tuning.rs`) | `bbr`; `cubic`; `cubic-restart`; `bbr-bound`; `cubic-classify` (feature `lab-classify`) | `cubic`: `lab/scripts/first_ask_cells.sh`, `controller_*.sh`; `cubic-restart`: `first_ask_cells.sh`, `blink_cells.sh`, `lab/loss-class`, `lab/av1/delivery/*`; `bbr-bound`: no user found; `cubic-classify`: `lab/cc-classify` | [`defaults.md`](defaults.md) (`bbr`, `adr/stream-shape.md` §Adopted); [`transport/design.md`](transport/design.md) open question T1 ("withdraw `bbr`, retire `bbr-bound`?") | `bbr-bound`: `loss_bound.rs` (261 lines); `cubic-restart`: `restart.rs` (341) | the loss mix on real links (T1), the owner | **open** (T1); `bbr-bound` alone has no user |
| S3 | `--websocket` | off in the binary; **always on in the deploy** (`deploy/compose.yml`, `compose.host.yml`) | the deploy, `?client=ws`, `client/contract/run_wire.sh`, `lab/origin`, `lab/admission`, `lab/stream-shape`, `lab/cert-swap` | [`WIRE.md`](WIRE.md) §The WebSocket mapping; [`ARCHITECTURE.md`](ARCHITECTURE.md) §The TCP fallback | `websocket.rs` (240) and `ws-session.ts` | — | kept by function (the fallback where QUIC is blocked); a binary default unlike every deploy's is a candidate |
| S4 | `--raw-quic` | off | the paused native client only (`client/native/src/transport.rs`, `client/paint/window.mjs`) | [`WIRE.md`](WIRE.md) §The raw QUIC mapping | `serve_raw` (~60 lines), `QuicSession::Raw` | C15 | **decided** with C15; "the native protocol off by default" (the owner, 2026-12-09) |
| S5 | `--opening-ask` | `true`; `false` | nothing passes `false` (`lab/scripts/first_ask_cells.sh` passes the bare flag, the default) | `client/README.md` (one mention) | the flag and `parse_opening_ask` | nothing: one value | candidate |
| S6 | feature `lab-levers`: `--hold-sessions`, `--reply-repeated-initial`, `--fill-resumes-after-asks`, `--stall-after-bytes`, `--segmentation-offload`, `--send-window-follows-cwnd`, `--advise-tile-names`, `--force-pool-reads` | all off (segmentation offload on) | no user found for `--hold-sessions` (only `lab/disk-access-bench/arms/*.patch`), `--reply-repeated-initial` (also needs `scripts/patch_crate.sh`'s patched quinn-proto), `--fill-resumes-after-asks`; the others have lab scripts (`recycle_cells.sh`, `lossy_link_levers.sh`, `lab/ranked-deep-cause`, `tile_advice_ab.py`, …) | `server/README.md`; [`transport/transport-conclusions.md`](transport/transport-conclusions.md) §3; [`client/evidence/ask-during-a-fill.md`](client/evidence/ask-during-a-fill.md); [`adr/disk-access.md`](adr/disk-access.md) §9 | per flag, its branch; the three unused, a few dozen lines and their tests; some of it compiles into the product build (below) | whether a closed measurement will be re-run | candidate (the three unused); the rest lab arms, their flags off the product build but not all their code: `Link::Quic`'s `stall_left`, `cwnd_ahead` (`link.rs:23-26`), `TransportTuning`'s `reply_repeated_initial`, `segmentation_offload` (`tuning.rs:80-86`, `#[arg(skip)]`, also set directly by tests) and `Sessions`' lever fields carry no `cfg` |
| S7 | feature `lab-frame-cache` and `LAB_FRAME_CACHE_BYTES/ADMIT/MUTATE` | off | `lab/disk-access-bench/frame_cache_ab.py`, the dev image; `MUTATE=stale`: no user found | [`adr/disk-access.md`](adr/disk-access.md) §13 | `lab_frame_cache.rs` (59) and a second `read` | — | lab arm; its flag and module off the product build |
| S8 | feature `telemetry` | off | the dev image, `scripts/gate.sh`, `lab/scripts/deep_queue_cells.sh`, `telemetry_e2e_baseline.sh` | [`adr/telemetry-server-pipeline.md`](adr/telemetry-server-pipeline.md) | `RecordedPipeline` and ~70 `cfg` sites with S6, S7 | — | lab; behind its feature |
| S9 | feature `cert-compression` | off | `scripts/gate.sh` (builds it), `lab/scripts/cert_chain_cells.sh` | [`ARCHITECTURE.md`](ARCHITECTURE.md) §What production adds | feature wiring only, no `cfg` in `src/` | whether a deploy turns it on | candidate |
| S10 | `--series` or `--root` | one of the two, required | the deploy runs `--root` (`EVERY_SERIES=1`); the gate and the lab, both | `deploy/README.md` | — | not two paths for one job | kept by function |
| S12 | `--allow-origin` (`server/src/transport/origin.rs`, `Origins::{SameHost, Listed}`) | same host; a listed origin | `scripts/demo-pair.sh:36`, `lab/origin/probe.cjs:14`, a test | [`WIRE.md`](WIRE.md) | `Origins::Listed` and the flag | — | kept by function (a page on another port or host) |
| S13 | the listening address (`server.rs:279-283`) without `--bind` | `[::]` dual-stack; then `0.0.0.0` | the host decides, not a caller | the code's comment | the fallback | — | kept by function (host adaptation) |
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
| D8 | `EXACT_SERIES` and the `pair` profile; `VISIT_REPORTS` | off; on | `pair`: `lab/host/deploy.sh`, `lab/page-open`; `VISIT_REPORTS=0`: the gate, the lab host | [`adr/telemetry-in-production.md`](adr/telemetry-in-production.md) §4 | the profile; the switch | — | `pair`: lab; `VISIT_REPORTS` **decided**: "a user's yes is the only switch the client's telemetry has, and a deployment that wants none shows no option" (the owner, 2026-12-18, `docs/lines/coordination.md` on `claude/work-ledger`); `=0` installs no receiver, so `offered()` (`telemetry.js:73`) hides the option |
| D9 | one-value deploy settings: `MEMLOCK`, `NOFILE`, `SERVER_CPUS=2`, `TLS_PORT=443`, `RESTART_AFTER`; `REGISTRY`, `BUILD_CA` (mirror hooks) | one value each | no override found in CI or the deploy (`lab/scripts/stop_timing.sh:5` overrides `MEMLOCK`, `NOFILE`); the hooks: `lab/scripts/workstation_run.sh`, `lab/container-bench` | [`defaults.md`](defaults.md) §Deploy | — | — | values, [`defaults.md`](defaults.md)'s |
| D10 | `deploy/wtpacs_io_uring.te` (an SELinux module) | not shipped ("untried", `deploy/README.md`) | `lab/scripts/workstation_run.sh` | `deploy/README.md` | the file | — | candidate |
| D11 | `deploy/check_equivalence.sh --cert [PEM]` (the PEM check alone) | the image mode (CI, `gate.yml:153`); `--local` (`gate.sh:405`); `--cert` | `--cert`: no caller found | `deploy/README.md` | the mode's argument handling (the check itself runs in the other modes) | — | candidate |
| D12 | the `<commit>-stats` server tag (`.github/workflows/image.yml:87`, a second name for `-dev`) | `-dev`; `-stats` | `-stats`: "for a host whose deploy.sh predates `-dev`"; `lab/host/deploy.sh` pulls `-dev` | `image.yml`'s comment | one line of the workflow | — | candidate |
| D13 | `WS_URL`'s default | `wss://127.0.0.1/` in `deploy/compose.yml:20`; empty in `deploy/server-start.sh:6` | compose: every deploy; the script's own default: a run outside compose | `deploy/README.md` | one of the two defaults | — | candidate |
| M1 | `common/` | no features and no `cfg` but tests; `series-bundle`'s `VERSION = 1` accepts one version | — | — | — | — | nothing to settle |

Left out: the firewall in `deploy/host-setup.sh:20-40` (ufw, iptables, or neither) adapts to the host rather than choosing a
behaviour; the lab-only transport flags with one value each (`--initial-window-bytes`, `--initial-rtt-ms`, the timeouts,
`--send-window-bytes`, the admission limits) are [`defaults.md`](defaults.md)'s.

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
  lab's) is no finer than 100 µs (*theory*, from the spec; not measured here). And the lab's in-browser memory measure,
  `performance.measureUserAgentSpecificMemory` (`lab/av1/decode/memory/page.js`, `lab/downloader-cost/page.js`), is offered
  only to cross-origin isolated pages (*theory*, from the API's definition; not re-fetched here): it is how C9's memory side
  is read.
* The nginx comment's second clause is stale too: "losing these degrades the client silently rather than failing"; at the
  tip losing isolation fails loudly at `configOf`'s guard (`client/transport/consumer.js:243`).

**What removing it would change** (*theory*): the guard (3 lines) and its test; the headers could stay or go. Kept, they
cost every cross-origin subresource a CORP header or a CORS fetch, which the page has none of today. Dropped, `pixels:
"shared"`, the `wait` clock and the lab's memory measure stop working on the deployed host, and a stamp is no finer than
100 µs.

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
6. **C10's two keys**, `startOnNeed` and `readMin`, already removed on `claude/delete-lab-hooks` with its evidence; settling
   takes those two deletions and leaves that branch's `recycleAtBytes` deletion out (the owner kept it, 2026-12-09).

**Not proposed** (the owner's word keeps them, or a trade-off is open): C1, C4, C6, C7, C15/S4, D5, `recycleAtBytes` (decided);
C9 and S2's `bbr`/`cubic-restart` (open).

## Found on the way

The first, second, fourth and last bullets are the four stale lines this page named; each was corrected on 2026-12-21 in the
same change as the proposals. The lab scripts' stale readings are left to their owners.

* `client/README.md` §*A frame can be transferred instead of shared* says `pixels: "transfer"` is "a lab setting, off by
  default": inverted since 2026-12-03 (the setting is `pixels: "shared"`, and transfer is the default).
* [`transport/design.md`](transport/design.md) §Decided names `cubic-restart` "the default controller"; the code's default is
  `bbr` (`tuning.rs`, `#[default]`), as [`defaults.md`](defaults.md) says.
* [`client/design.md`](client/design.md) says "Behind a lab setting only: the ring of slots"; no such setting is in the
  client at the tip. (Corrected: this is M5's ring of frame slots, `opts.pixels=ring` in its evidence, proposed and not
  built; `LAB_KEYS`' `pixels` takes `"shared"` alone. It is not C14's wire-buffer ring.)
* `lab/av1/delivery/top-first/run.mjs:316` and `total-time/run.mjs:367` take `cubic`/`cubic-restart` as the server's default when
  its banner names none; the default is `bbr`.
* [`CLIENTS.md`](CLIENTS.md) §Choosing the client says the race "stays the contract's and the lab's"; no `lab/` user found.

**Limits.** A reading of one tree at one commit, by text search: a switch reached by a computed name, or a user outside this
repository (the owner's own scripts), would be missed. Nothing was run or timed; the per-file line counts are `wc -l`, the
"deletes" columns are estimates from the files named. No fixture is involved.
