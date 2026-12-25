# Where the product keeps more than one path

*An inventory, 2026-12-21, read from the code at `claude/release-v0` `aa8e4958e`. Nothing is removed or decided here: each
row says what the paths are, which runs by default, who uses each, the evidence on file, what removing the others would
delete, and what would decide it. The owner settles each. Corrected the same day from its blind review's findings and S1
re-read; a proposal for each row: §Proposals, corrected the same day from its own review.*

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
| C2 | the race: `client/transport/ts/race-session.ts` | not loaded by the page | the contract suite only (`client/contract/adapters.ts`); built only without `--product`; no `lab/` user found, though [`CLIENTS.md`](CLIENTS.md) §The race says "the contract's and the lab's" | [`ARCHITECTURE.md`](ARCHITECTURE.md) §The TCP fallback | `race-session.ts` and its contract adapter | whether the contract still needs a racing session | removed 2026-12-22 for the WebSocket fallback ([`transport/evidence/websocket-fallback.md`](transport/evidence/websocket-fallback.md)) |
| C3 | AV1 decoder route: `client/decode/av1.js` | WebCodecs first; dav1d-WASM when WebCodecs refuses or fails, and alone above 10 bits | both product; `refuseWebCodecs` (`?opts`) forces dav1d in `demo-check.mjs --refuse-webcodecs` and lab | [`av1/payload-format.md`](av1/payload-format.md) §Decoder choice, per payload; [`client/evidence/browser-decode-routes.md`](client/evidence/browser-decode-routes.md) | not removable: dav1d is the only route above 10 bits and where WebCodecs is absent | — | kept by function (no single path covers every payload) |
| C4 | dav1d build variants | shipped: one single-thread SIMD build (`client/decode/wasm/build/inside.sh`, committed in `built/dav1d/`, hash-checked by the image); lab: `plain`, `simd`, `simd-mt`, `simd-prof` from `client/decode/wasm/dav1d/build.sh`, nothing committed | shipped: the product; variants: `lab/av1/delivery/*` and `lab/av1/decode/*` | `client/decode/wasm/dav1d/README.md` §The build | `dav1d/build.sh`'s variant arms | — | **decided**: "the wasm client along with everything it needs, including decoders and build tools, is considered another product path. We keep them" (the owner, 2026-10-16, [`CLIENTS.md`](CLIENTS.md) §Proposed: the WASM client and the dav1d tooling to `lab/`) |
| C5 | codec: `configOf`'s `CODECS` | `htj2k` (the exact series); `av1` (the view) | both product, per series | [`av1/adr-unit.md`](av1/adr-unit.md) §1 | not two paths for one job: the view and the exact frame are different series | — | kept by function |
| C6 | delivery: `?delivery=` (`client/viewer/pair.js` `DELIVERIES`) | `view` (the AV1 view, exact on request); `exact` (exact frames whole); `level` (an HTJ2K resolution preview, then whole) | `view`: the product; `exact`, `level`: links and the lab | `client/README.md` §Deliveries | `level` series serving and the level decode, or the `exact` link | the phone's comparison of the three | **decided** switchable for testing: "The three delivery candidates, switchable from the URL for testing" (the owner, `docs/queue-2026-11-30.md` on `claude/work-ledger`, Amendment 3) |
| C7 | data usage presets: `client/view/presets.js` | `nearby` (default); `on-demand`; `wider`; `whole-series`; aliases `?fill=0` → on-demand, `?window=v0` → wider | the setting on the page; the aliases: the lab's scripts | [`client/evidence/ask-model.md`](client/evidence/ask-model.md) §14; `claude/modes-one:docs/client/evidence/one-mode.md` (on demand not removed, the window not made default) | presets are one code path with two numbers; only the two aliases are extra (1 line) | — | **decided**: "`?window=v0` (keep-ahead) and `?fill=0` (on demand) both stay switchable" (the owner, 2026-12-09, `docs/queue-client-2026-12-09.md` on `claude/work-ledger`) |
| C8 | cine clock source: `client/view/clock.js` `SOURCES`, `View.play(…, source)`, `View.tick` | `timeout` (the product, `view.js:162`, and the lab, `lab/viewer/levers.js:83`); `raf`, `channel`, `wait`, `posted` | the four others: `client/view/clock.test.mjs` only; no product or `lab/` caller found. *Corrected 2026-12-22:* `raf`, `channel` and `wait` moved to `lab/frame-clock/sources.js`, still uncalled, and were deleted there the same day (last at `b1c7a996f`); `clock.js` keeps `timeout` and `posted` | [`client/evidence/frame-clock-in-a-worker.md`](client/evidence/frame-clock-in-a-worker.md): "no clock verdict in Chromium from this container"; [`client/design.md`](client/design.md): "a lab's only" | four sources (~40 of `clock.js`'s 85 lines), their tests, `View.tick` and the worker's `tick` message | whether a GPU host's run of the clock protocol is still owed; if not, nothing | `raf`, `channel`, `wait` deleted 2026-12-22 (PR 637); `posted` and `View.tick` a candidate (`View.tick` already removed on `claude/delete-lab-hooks`, not merged) |
| C9 | frame memory: `pixels` (`client/decode/frame-buffer.js`) | transferred `ArrayBuffer` (default since 2026-12-03); `"shared"` (`SharedArrayBuffer`) | `"shared"`: lab arms (24 files in `lab/`), `decoder.test.mjs` | [`client/evidence/navigation-memory.md`](client/evidence/navigation-memory.md) §7; `claude/client-calls-t:docs/client/evidence/transferred-buffer-per-frame.md` (transferred 4–6 % slower on one fill, a tie on another) | `frame-buffer.js`'s branch, the decoder's shared path, the lab's refusal, and one reason for cross-origin isolation (X1) | the owner: memory against a 4–6 % fill cost, perhaps after a phone run | **open** |
| C10 | the downloader's lab keys: `LAB_KEYS` in `client/transport/consumer.js` | off by default: `decode: false`, `survival` (on by default; `false` or deadlines), `readMin`, `startOnNeed`, `recycleAtBytes`, `decoderWorker`, `pixels` | `decode: false`: 7 lab files, tests; `survival`: 14 lab files; `readMin`: 3; `startOnNeed`: 5; `recycleAtBytes`: 2; `decoderWorker`: the dispatch contract and 11 lab files | `claude/delete-lab-hooks:docs/client/evidence/lab-hooks.md` (`startOnNeed`, `recycleAtBytes`, `readMin` removed there, product −123 +7, not merged) | per key, as that page lists | that branch's review, then the owner; settling takes `startOnNeed` and `readMin` from it and leaves its `recycleAtBytes` deletion out (the branch predates the owner's keep) | `recycleAtBytes` **decided** kept ("(2) `recycleAtBytes` kept", the owner, 2026-12-09, `docs/queue-client-2026-12-09.md`); the rest candidate |
| C11 | the page's lab parameters: `client/viewer/head.js` (`opts`, `wt`, `hash`, `metadata`, `post`, `origin`, `busy`, `cine`, `check`, `deadline`, `mutate`, `trace`, `settle`, `after`) | refused unless the host serves `lab/viewer/levers.js` (only the dev host and the dev image) | the lab's harnesses and the viewer check | `client/README.md` §The viewer | one `import()` and the refusal (~6 lines in the product); `lab/viewer/levers.js` stays in `lab/` | — | one door by design; listed for completeness |
| C12 | `?view=` (`client/viewer/viewer.js:273`) | only `worker` is accepted; anything else is refused | `?view=worker`: five `lab/` scripts (`ranked-deep-cause`, `asks-first`, `window-v0/jump.mjs`, `read-ahead`, `av1/delivery/total-time`); `?view=page`, refused: `lab/proposals/r5_cells.mjs`, `link_cells.mjs` and `lab/viewer/navigation-memory.mjs` (its `--view` default), all stale | [`client/design.md`](client/design.md) §Decided, one view | 1 line | whether a stale `?view=page` link should fail loudly or run the one view silently | candidate (a refusal kept for old links and stale lab scripts) |
| C13 | opening: a dialling link (`?port=`, `client/viewer/dial-link.js`) or the transport file | the transport file; the link dials before the metadata | both product: the list page writes dialling links | [`client/evidence/open-dial-first.md`](client/evidence/open-dial-first.md) | `dial-link.js` (65) and the head's early dial, or the transport file read | whether old links must keep working | candidate |
| C14 | wire buffers: `FrameSession`'s `wireBuffers` | a ring of `decoders × perDecoder + 2` (the downloader always sets it); `0`, one buffer a frame | `0`: the contract suite only (`ring.ts`) | [`decode/README.md`](decode/README.md) §The wire buffer ring | nothing: `0` is a value of `WireBuffers`' one path (`client/transport/ts/frame-session.ts:79-92`, the default at `:106`) | — | kept by function: one path, a value |
| C16 | diagnostic views in the product page: `?overlay=1`, `?strip=1` (`client/viewer/viewer.js:31,33,387`; `strip.js`) | off | `lab/net-client/exact.mjs:49`, `lab/proposals/*`, `lab/viewer/check-page.js:42` | — | the overlay's text and `strip.js` (loaded only on `?strip=1`) | — | candidate |
| C15 | the native client: `client/native` (Rust, raw QUIC, wgpu) | not on the served path; off the default build (`-p native-client`) | `client/paint/native.mjs`, `window.mjs` | [`native/README.md`](native/README.md) | the crate, the server's `--raw-quic` (S9) | the owner resuming it | **decided** paused and kept: "for now, we are pausing the native path. we will merge it, and in the future keep experimenting with it" (the owner, 2026-11-15) |

## Server

| # | place | paths (default first) | who uses each | evidence | removing the others deletes | decides it | label |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | tile miss: feature `uring` (default on), `WTPACS_READ_PATH=auto\|pool`; and `--force-pool-reads` (lab-levers), which is not this choice | io_uring; the blocking pool | pool: `scripts/gate.sh` (`cargo check --no-default-features`), `lab/scripts/workstation_run.sh` (`WTPACS_READ_PATH`), `lab/disk-access-bench`; `--force-pool-reads` turns the page-cache try off (`frame_store.rs` `force_pool_reads`: `nowait = false`), so every read is a miss down whichever path runs: the store's miss lever (`cold_series.sh`, `fill_order_cells.sh`, `CLAUDE.md` §Measurement) | [`adr/disk-access.md`](adr/disk-access.md) | the pool cannot go (it is also the fallback where io_uring is refused); the feature off is the build for a host without io_uring | — | kept by function (corrected: the first reading counted three switches for one choice) |
| S2 | congestion controller: `--congestion` (`server/src/transport/tuning.rs`) | `bbr`; `cubic`; `cubic-restart`; `bbr-bound`; `cubic-classify` (feature `lab-classify`) | `cubic`: `lab/scripts/first_ask_cells.sh`, `controller_*.sh`; `cubic-restart`: `first_ask_cells.sh`, `blink_cells.sh`, `lab/loss-class`, `lab/av1/delivery/*`; `bbr-bound`: no user found; `cubic-classify`: `lab/cc-classify` | [`defaults.md`](defaults.md) (`bbr`, `adr/stream-shape.md` §Adopted); [`transport/design.md`](transport/design.md) open question T1 ("withdraw `bbr`, retire `bbr-bound`?") | `bbr-bound`: `loss_bound.rs` (261 lines); `cubic-restart`: `restart.rs` (341) | the loss mix on real links (T1), the owner | **open** (T1); `bbr-bound` alone has no user |
| S3 | `--websocket` | off in the binary; **always on in the deploy** (`deploy/compose.yml`, `compose.host.yml`) | the deploy, `?client=ws`, `client/contract/run_wire.sh`, `lab/origin`, `lab/admission`, `lab/stream-shape`, `lab/cert-swap` | [`WIRE.md`](WIRE.md) §The WebSocket mapping; [`ARCHITECTURE.md`](ARCHITECTURE.md) §The TCP fallback | `websocket.rs` (240) and `ws-session.ts` | — | kept by function (the fallback where QUIC is blocked); a binary default unlike every deploy's is a candidate |
| S4 | `--raw-quic` | off | the paused native client only (`client/native/src/transport.rs`, `client/paint/window.mjs`) | [`WIRE.md`](WIRE.md) §The raw QUIC mapping | `serve_raw` (~60 lines), `QuicSession::Raw` | C15 | **decided** with C15; "the native protocol off by default" (the owner, 2026-12-09) |
| S5 | `--opening-ask` | `true`; `false` | nothing passes `false` (`lab/scripts/first_ask_cells.sh` passes the bare flag, the default) | `client/README.md` (one mention) | the flag and its gate (`parse_opening_ask` is the opening ask itself and stays) | nothing: one value | candidate |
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
| D2 | `deploy/build-arm64.sh` (cross-build under emulation) | CI's native arm64 runners (`.github/workflows/image.yml`) | no script or CI runs it | `image.yml` ("one runner per platform, not emulation") | the file (41 lines) | nothing | removed 2026-12-25 (the owner's yes) |
| D3 | network: `compose.yml` alone (published ports) or with `compose.host.yml` (host network) | host network in production (`deploy.sh`, `renew.sh`) | published: the gate's deploy job, `lab/host/deploy.sh published`; with it, nginx's WebSocket tunnel (published only) | [`transport/network-mode.md`](transport/network-mode.md); `deploy/README.md` (host mode, the owner, 2026-12-01) | the overlay or the published path and its tunnel | the gate running host mode | candidate |
| D4 | TLS: `TLS_DIR` (`./no-tls` default) | a self-minted 10-day certificate pinned by hash, restarted every 9 days; a supplied certificate | supplied: production (`host-setup.sh`); minted: the gate, local runs, the lab host | `deploy/README.md` | the minting, the hash, the restart | — | kept by function (the gate has no trusted certificate) |
| D5 | `SERVER_FEATURES`, `WEB_SET` | empty and `product`; the dev image sets `telemetry lab-levers lab-classify lab-frame-cache` and `dev` (seven `lab/` files, nginx's `/lab/`) | dev: `image.yml`'s `<commit>-dev`, `lab/host/deploy.sh` | `deploy/README.md` | the dev image | — | **decided**: "images choose what they carry by build flags" (the owner, 2026-12-11) |
| D6 | `VIEWS` (`deploy/web-files.sh`) | `view` only; anything else refused | no user sets another | `deploy/README.md` | the variable and its refusal | nothing: one value (the other candidate was removed 2026-12-15) | removed 2026-12-25 (the owner's yes): the one view's files are in `web-files.sh`'s list |
| D7 | `CLIENT` | `ts`; `wasm` (the gate); `ws` is the page's `?client=` only | — | C1 | — | — | **decided** with C1 |
| D8 | `VISIT_REPORTS` (`EXACT_SERIES` and the `pair` profile removed 2026-12-24: a pair is one server under `EVERY_SERIES`, `claude/simplify-search-1224:docs/proposals/next-simplifications.md` §3 item 3) | on | `VISIT_REPORTS=0`: the gate, the lab host | [`adr/telemetry-in-production.md`](adr/telemetry-in-production.md) §4 | the switch | — | **decided**: "a user's yes is the only switch the client's telemetry has, and a deployment that wants none shows no option" (the owner, 2026-12-18, `docs/lines/coordination.md` on `claude/work-ledger`); `=0` starts the server without `--reports` and its transport file names no `reports_url`, so the page hides the option (`list.js:133`, `viewer.js:250`) |
| D9 | one-value deploy settings: `MEMLOCK`, `NOFILE`, `SERVER_CPUS=2`, `TLS_PORT=443`, `RESTART_AFTER`; `REGISTRY`, `BUILD_CA` (mirror hooks) | one value each | no override found in CI or the deploy (`lab/scripts/stop_timing.sh:5` overrides `MEMLOCK`, `NOFILE`); the hooks: `lab/scripts/workstation_run.sh`, `lab/container-bench` | [`defaults.md`](defaults.md) §Deploy | — | — | values, [`defaults.md`](defaults.md)'s |
| D10 | `deploy/wtpacs_io_uring.te` (an SELinux module) | not shipped ("untried", `deploy/README.md`) | `lab/scripts/workstation_run.sh` | `deploy/README.md:868` | the file | the owner: `label=disable` or this module | **open**: "the owner's call: `label=disable` or a policy module granting `io_uring { allowed }`; neither ships." (`deploy/README.md:868`) |
| D11 | `deploy/check_equivalence.sh --cert [PEM]` (the PEM check alone) | the image mode (CI, `gate.yml:153`); `--local` (`gate.sh:405`); `--cert` | `--cert`: no caller found | `deploy/README.md` | the mode's argument handling (the check itself runs in the other modes) | — | removed 2026-12-25 (the owner's yes); the check stays in the image and `--local` modes, under `CERT_PEM` |
| D12 | the `<commit>-stats` server tag (`.github/workflows/image.yml:87`, a second name for `-dev`) | `-dev`; `-stats` | `-stats`: "for a host whose deploy.sh predates `-dev`"; `lab/host/deploy.sh` pulls `-dev` | `image.yml`'s comment | one line of the workflow | — | removed 2026-12-25 (the owner's yes): both names, `image.yml` and `name-main-images.sh` |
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

## Proposals

*One per row, 2026-12-21, each claim re-read in the code at `claude/release-v0` `aa8e4958e`. Nothing here is built; the owner
settles each. Per row: the proposal and why; the strongest argument against; what is lost; what it deletes; how cheap it is
to undo; what would change it. "Deletes" counts are estimates from `wc -l` and a reading, not a built diff. Every remove is
undone by a revert while the code around it stands still, and costs a re-port once it moves.*

**Decided, keep** (the owner's word, the fact it rested on unchanged at the tip): C1, D7 (two product clients: `wasm/` and
`ws-session.ts` are both still built and served); C4 (dav1d's build tools); C6 (three deliveries switchable); C7 (the two
aliases); C10's `recycleAtBytes`; C15 and S4 (native paused, `--raw-quic` off); D5 (images by build flags); D8's
`VISIT_REPORTS`.

**Kept by function** (one path cannot do the other's job). Each deletes nothing and has nothing to undo; per row, the
argument against and what would change it:

* C3: two decoders to test. Changes if WebCodecs decodes above 10 bits wherever the product runs.
* C5: none sourced; the view and the exact frame are different series. Changes if one series serves both.
* C11: about six product lines kept for the lab. Changes if `lab/` leaves `main` (`docs/reviews/lab-off-main.md`).
* C14: none; `wireBuffers: 0` is a value of `WireBuffers`' one path, not a second path, and the session cannot size the ring
  itself (`decoders × perDecoder + 2` is the downloader's, `downloader.js:816`). §Proposals' C14.
* S1: two read paths to keep correct. Changes if io_uring is open on every host the product runs on (D10).
* S3: a binary default (`--websocket` off) unlike every deploy's. Kept so, because a server run by hand or by the lab opens
  no TCP listener it was not asked for; the deploy asks. Changes if every run wants the fallback.
* S8: about 70 `cfg` sites in product source (with S6 and S7), off the product build. Changes if production needs the telemetry, or it retires.
* S10: two ways to name the data. Changes if the gate and the lab serve by `--root` alone.
* S11: test state in product files, compiled out of the product. Changes if the types can carry it instead.
* S12: a door for another origin. Changes if the page and the server always share a host.
* S13: a fallback seldom taken. Changes if every host is dual-stack.
* D4: two certificate modes. Changes if the gate gets a trusted certificate.
* D9: one-value settings and mirror hooks the product does not use. Changes if one needs a second value.
* M1: none: nothing to settle.

**C2, the race: keep.** *Corrected 2026-12-22: removed; the automatic fallback is now the downloader's, after a failed dial or a silent session ([`transport/evidence/websocket-fallback.md`](transport/evidence/websocket-fallback.md)).* It was built for a network that swallows UDP, where a QUIC dial waits out Chromium's four-second
handshake timeout before the `ws` client could start (`race-session.ts`'s header; `ARCHITECTURE.md` §Race it). That need is
not gone: the product's fallback is a link (`?client=ws`) or a deploy's choice, never automatic. *Against:* it ships in no
bundle and no `lab/` script loads it, so the contract suite tests code no user runs. *Lost by removing:* the one automatic
fallback the repository has. *Deletes if removed:* `race-session.ts` and its adapter in `client/contract/adapters.ts`.
*Undo:* a revert. *Would change it:* the network-change line's design of a client that migrates or redials: if it takes
another way to leave a blocked path, remove; if it races, this is where it starts.

**C8, the four unused clock sources: remove.** They were the arms of the clock protocol
(`client/evidence/frame-clock-in-a-worker.md`, pre-registered; run in Chromium on 2026-11-03 with no verdict). The product
took `timeout` (`view.js:162`), and `client/design.md` calls the others a lab's only; no queue row on file owes the GPU
host's run. *Against:* `timeout` won by default, not by a verdict, so a GPU run could still prefer `raf` or `wait`. *Lost:*
the protocol's arms ready to run. *Deletes:* `raf`, `channel`, `wait`, `posted` (~40 of `clock.js`'s 85 lines), their tests,
`View.tick` and the view worker's `tick` message (`view-worker.js:118`). *Undo:* a revert of one module. *Would change it:*
the owner queuing the GPU run: then **measure first**, that protocol, its rule, a GPU host with a display.

**C9, frame memory: measure first** (the owner's trade-off stays open). Transferred frames cost 4–6 % on one fill and tie on
another (`transferred-buffer-per-frame.md`); shared frames' memory saving is read only from the lab. *Measurement:* peak
memory and fill time, interleaved `pixels: "shared"` against the default, on a phone; the machine: an Android phone in
Chromium, cross-origin isolated (X1). *Rule (proposed, still to be pre-registered by a session that builds nothing,
`CLAUDE.md` §Measurement):* shared stays only if its renderer peak is lower than transferred's in every interleaved pair, by
more than the pairs' 95 % interval, and its fill is no slower; otherwise the shared path is removed.
*Against:* the owner can settle it now on the numbers on file. *Lost if shared is removed:* the lab's memory arm and one
reason for X1's isolation. *Deletes then:* `frame-buffer.js`'s shared branch, the decoder's shared path, the lab's refusal,
24 lab files' arm. *Undo:* a revert. *Would change it:* a phone where the transferred copy shows in the paint, or none.

**C10, `startOnNeed` and `readMin`: remove**, as `claude/delete-lab-hooks` already does with its evidence
(`lab-hooks.md` there). *What they were for:* `startOnNeed` starts decoders on first need, which saves decoder CPU;
`readMin` reads the media stream through a BYOB reader, "−97 ms downloader CPU and −38 MB renderer peak a fill at 16 KB"
(`lab-hooks.md`), at the risk of a re-dial on a very slow link. *Is that need gone:* no; both are trades the owner left open
(`docs/merge-readiness.md` H3), so this remove is choosing their default side, not a cleanup. *Against:* the two savings
above; 3 lab scripts set `startOnNeed` (2 READMEs name it) and 3 set `readMin`; they lose those arms. *Lost:* the two trades
and their re-runs. *Deletes:* `startOnNeed` in `downloader.js` and its test; `readMin` is product session code
(`frame-session.ts:107,197`, `ws-session.ts`, `client/contract/dispatch-rig.ts`), with its clause and tests. *Cost:*
`claude/delete-lab-hooks` `b8e35c57b` (2026-12-06) differs from the tip in 80 files (+2 840 −621 from their merge base), so
taking its two deletions is a re-port, not a cherry-pick. *Undo:* a revert. *Would change it:* the owner taking either trade,
or that branch's review finding a key still read by an open measurement.
The other `LAB_KEYS` (`decode: false`, `survival`, `decoderWorker`, `pixels`): **keep**, each has lab users and an open
question, `pixels` is C9.

**C12, `?view=`: keep the refusal.** It makes a stale `?view=page` link fail by name instead of opening the one view
silently, and three `lab/` scripts still send `page` (`proposals/r5_cells.mjs`, `link_cells.mjs`,
`viewer/navigation-memory.mjs`). *Against:* a refusal for a value no product link writes. *Lost by removing:* a loud failure
for those scripts. *Deletes if removed:* 1 line. *Undo:* trivial. *Would change it:* those three scripts corrected or
retired, after which the line guards nothing.

**C13, the dialling link: keep.** Both are product paths: the list page writes dialling links where it knows the port, and
the transport file serves every other link and still checks the dialled port. The dial-first measured 0.97 round trips
fewer to frame 0's last byte (`open-dial-first.md` §Verdict). *Against:* two ways to open a series. *Lost by removing either:*
the round trip, or every link that does not carry a port. *Deletes while kept:* nothing; removing either deletes
`dial-link.js` (65 lines) and the head's early dial, or the transport file's read. *Undo:* a revert. *Would change it:* a link
format that always carries the port.

**C14, the wire buffers: kept by function, a value** (corrected: the first proposal merged a branch that does not exist).
`WireBuffers` (`client/transport/ts/frame-session.ts:79-92`) has one path: `take` pops a free buffer or allocates, `release`
keeps a buffer while fewer than `cap` are free; `wireBuffers ?? 0` (`:106`) is a value of it, not a second path. The session
cannot size the ring itself (`decoders × perDecoder + 2` is the downloader's, `downloader.js:816`), and `0` is "what a
consumer that hands nothing back gets anyway" (`client/README.md`). *Against:* none. *Deletes:* nothing. *Would change it:* a
second read path in `WireBuffers`.

**C16, `?overlay=1` and `?strip=1`: keep.** Diagnostics for reading a phone's run by eye; the strip's module loads only when
asked. *Against:* C11's door exists for exactly this, and would keep them off the product host. *Lost by moving them behind it:*
the overlay and strip on a deployed host. *Deletes:* nothing; they move. *Undo:* a move back. *Would change it:* the owner not using them on a deployed host: then
**move to `lab/`** behind C11's door.

**S2, the controllers: measure first** (T1 open). T1's own protocol: the loss mix on real links, read from the server's
round-trip samples; the machine: a host, a phone, a real link (`transport/design.md` T1). *Rule (proposed, still to be
pre-registered by a session that runs nothing):* `cubic-restart` becomes the default if it fills faster than `bbr` in at least
8 of 10 interleaved pairs on the phone's real links, else it is removed and `bbr` stays; `bbr-bound` is removed unless it beats
both. `bbr-bound` has no user and is
in T1's question ("retire `bbr-bound`?"). *Against:* `bbr-bound` alone could go now (261 lines, `loss_bound.rs`) without
waiting. *Lost by removing `cubic-restart`:* the controller that was faster on the phone's Wi-Fi in 9 of 10 pairs.
*Undo:* a revert per controller. *Would change it:* T1's reading.

**S5, `--opening-ask`: remove the flag**, the opening ask always on. It was the off arm of the 2026-10-02 measurement that
put it on (`transport/design.md` §Decided); nothing passes `false`. *Against:* the server's test fixtures set
`opening_ask: false` (`server.rs:602,804`), so every fixture's behaviour moves, and `first_ask_cells.sh` passes the bare flag
and must drop it. *Lost:* a one-flag A/B. *Deletes:* the flag, `ServeConfig`'s and `Sessions`' field, the gates at
`server.rs:358` and `websocket.rs:171`, a test; `parse_opening_ask` stays (it is the opening ask; the first reading listed it
as deleted). *Undo:* a revert. *Would change it:* a measurement owed that compares the opening ask off.

**S6, the three unused levers: remove** `--hold-sessions`, `--reply-repeated-initial` (with `scripts/patch_crate.sh`'s
patch of quinn-proto for it) and `--fill-resumes-after-asks`. Each was a lab arm whose measurement closed
(`transport-conclusions.md` §3, `ask-during-a-fill.md`, `adr/disk-access.md` §9). *Against:* re-running any of them needs a
re-port, and two `lab/disk-access-bench/arms/*.patch` name `--hold-sessions` (whether they still apply was not tried).
*Lost:* three closed measurements' cheap re-run. *Deletes:* each flag's branch and fields, some of them in the product build
(m3); for `--reply-repeated-initial`, `patches/quinn-proto-0.11.19-reply-repeated-initial.patch` (removed; at `524e57ed0`), its word in
`scripts/patch_crate.sh`'s `WHAT`, and its lines in `patched/quinn-proto/{build.rs,Cargo.toml}`. That patch is applied to the
quinn-proto every build compiles, so this changes the shipped binary's dependency; for it, one patch fewer to carry at the
next quinn-proto bump. *Undo:* a revert while the transport stands still. *Would change it:* a queued re-run. *Done for
`--reply-repeated-initial`, 2026-12-22.*
The other levers: **keep**, each has lab scripts; their product-build fields (S6's row) **merge into one**
`cfg(feature = "lab-levers")` where the type allows, a separate change.

**S7, the frame cache's levers: keep**, `LAB_FRAME_CACHE_MUTATE=stale` with them: it is the A/B's own mutant (`CLAUDE.md`
§Measurement, mutate every new test), run by hand, so no script names it. *Against:* a lab module and a second `read` in server source, off the product build.
*Deletes:* nothing. *Would change it:* the frame cache's question closed.

**S9, `cert-compression`: keep.** Feature wiring only, no `cfg` in `src/`; one gate step keeps it building, and
`lab/scripts/cert_chain_cells.sh` measures it. *Against:* a feature no deploy turns on. *Deletes:* nothing. *Would change it:* that measurement
on a supplied certificate chain: then turn it on in the deploy, or remove it.

**D1, `Containerfile.prebuilt`: remove.** It was for compiling on chosen cores, which `docker build` cannot do; the deploy
now pulls CI's images (`image.yml`), so a deploy needs no local build. *Against:* a workstation build outside this repository
may use it (the page's limits). *Deletes:* the file (15 lines), its `deploy/README.md` section, `server_start_test.sh`'s
stage check, its line in `check_lab_absent.sh`. *Undo:* a revert. *Would change it:* the owner naming that use.

**D2, `deploy/build-arm64.sh`: remove.** It cross-built arm64 under emulation; CI builds arm64 on native runners ("one runner
per platform, not emulation", `image.yml`). Nothing runs it. *Against:* a build without CI. *Deletes:* 41 lines. *Undo:* a
revert. *Would change it:* CI's arm64 runners going away.

**D3, published or host network: keep.** Production runs host mode, the gate's deploy job and nginx's WebSocket tunnel run
published. *Against:* two network modes to test. *Deletes:* nothing while kept; merged, the overlay or the published path and
its tunnel. *Undo:* a revert. *Would change it:* the gate running host mode and the tunnel working there; then merge.

**D6, `VIEWS`: merge into one** (remove the variable). It carried several view candidates in one web image; one view is
decided (`client/design.md` §Decided) and the other candidate was removed on 2026-12-15. *Against:* a build passing
`VIEWS=…` is then ignored instead of refused. *Deletes:* the `ARG` (`Containerfile:89`), the loop and refusal in
`web-files.sh`, `web-files_test.sh:36`'s two `VIEWS` cases, `deploy/README.md:374,439,441`. *Undo:* a revert. *Would change it:* a second view candidate.

**D10, the SELinux module: open, keep it beside the deploy until the owner chooses** (corrected: the first proposal moved it
to `lab/`). `deploy/README.md:868`: "the owner's call: `label=disable` or a policy module granting `io_uring { allowed }`;
neither ships." Its one user today is `lab/scripts/workstation_run.sh`, but moving it to `lab/` would be choosing
`label=disable` for production on an SELinux host, and breaks that line's link. *Against:* a deploy file nothing ships.
*Deletes:* nothing. *Would change it:* the owner's call: `label=disable` chosen, then **move to `lab/`**; the module chosen,
then it ships.

**D11, `check_equivalence.sh --cert`: keep, weakly.** It checks that a supplied PEM carries its chain, which production's
supplied certificate needs, without an image. *Against:* no caller, `deploy/README.md` does not name it, and the full mode runs
the same check under `CERT_PEM` (`check_equivalence.sh:119`), so it is a second door into one check. *Deletes:* nothing;
removed, the mode's argument handling. *Undo:* a revert. *Would change it:* the owner naming no use for a PEM check without
an image: then remove.

**D12, the `-stats` tag: remove.** A second name for `-dev`, kept for a host whose `deploy.sh` predates `-dev`;
`lab/host/deploy.sh` pulls `-dev`. *Against:* an old `deploy.sh` still in use would pull nothing. *Deletes:* one line of
`image.yml` (`:87`) and its comment's clause (`:64`), `deploy/README.md:131,450`'s mentions. *Undo:* a revert. *Would change it:* the owner knowing such a host.

**D13, `WS_URL`'s two defaults: keep.** Compose's `wss://127.0.0.1/` serves the deploy; the start script's empty value means
no `ws_url` in a run outside compose. *Against:* two defaults for one value. *Deletes:* nothing. *Would change it:* the start script run only under compose.

**X1, cross-origin isolation: keep the headers, restate their reason, and scope the guard.** The product no longer needs
isolation (the `timeout` clock, transferred frames, single-thread decoders); the lab's arms, the memory measure and the 5 µs
timer do. "Keep" covers the headers. The guard (`consumer.js:243-245`) refuses every decoding downloader on a page without
isolation, for a reason the product no longer has, so a proxy or host that drops COOP/COEP becomes an outage; scoped to
refuse only what needs a `SharedArrayBuffer` (`pixels: "shared"`, the `wait` clock), it keeps every lab use and removes that
failure (*theory*, not built). *Against the headers:* every deployed page carries them for the lab's sake. *Lost by dropping it:* C9's measurement on a deployed host, the `wait`
clock, stamps finer than 100 µs (*theory*). *Deletes if dropped:* the guard (3 lines) and its test. *Would change it:* C9
settled for transferred frames and C8's sources removed: then isolation's only use is the timer.

## Groups, simplest and surest first

Each builds and reviews alone, but some share a file, with small textual conflicts: 1, 3 and 5 edit
`client/transport/consumer.js`; 2 and 3 edit `deploy/README.md`; 3 and 4 edit `server/src/transport/server.rs` and `main.rs`.
They land in their numbers' order, each rebased on the one before.

1. **Text only**, no behaviour: X1's guard message, `client/README.md`'s "The page must be cross-origin isolated", the nginx
   comment; the stale lab scripts (C12's three, the two `cubic` readings). *Owner:* nothing.
2. **Build leftovers**: D2, D12, D1. *Owner:* whether any workstation or host still uses D1 or an old `deploy.sh` (D12).
3. **One value in the product**: S5, D6, and X1's guard scoped. *Owner:* nothing beyond the proposals.
4. **Server levers no one runs**: S6's three. *Owner:* that no re-run is wanted.
5. **C10's two keys**, from `claude/delete-lab-hooks` without its `recycleAtBytes` deletion. *Owner:* that branch's review
   first.
6. **C8's sources.** *Owner:* that the GPU run of the clock protocol is not wanted. *Done for `raf`, `channel`, `wait`
   2026-12-22* (the owner's removals); `posted` remains.
7. **Measure first**: C9 (a phone), S2 (T1: a host, a phone, a real link); X1 follows C9; C2 follows the network-change
   design. *Owner:* the order and the machines.

D10 is in no group: it waits on the owner's SELinux call.

## Found on the way

The first, second, third and last bullets are the four stale lines this page named; each was corrected on 2026-12-21 (`client/README.md`,
`transport/design.md` §Decided, `client/design.md`, `CLIENTS.md`). The lab scripts' stale readings are corrected in group 1.

## Product and lab

*Where code sits on the wrong side of the line between the product and `lab/`, or where a change on one side breaks the
other. Read 2026-12-21 at `claude/release-v0` `aa8e4958e`; nothing changed. Each row proposes one thing; the owner decides.
Corrected 2026-12-22 after a blind review: B1's commit, the gate check's third search, B7's count, two quotes, and the
git evidence, now from the full history.*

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
`telemetry=absent`). Git evidence is from the full history (8 851 commits to `e4c90544a`); the first reading's
clone was shallow.

| # | crossing (direction) | in the shipped image? | what breaks, and evidence | proposal; its cost; the argument against |
| --- | --- | --- | --- | --- |
| B1 | `server` → `lab/server-telemetry` (feature `telemetry`, S8): `lib.rs` `pub use server_telemetry as record`, 24 `cfg` sites in six files; the crate takes quinn's connection and stats types from the server | no: feature off in prod; compiled into the dev image | a change to what the server hands the sampler is an edit of a lab file too, and another branch editing the same function clashes. **Happened**: `d8c177f07` (12-09, a lab-host change: the servers' path rows per session) changed `lab/server-telemetry/src/path.rs`'s sampler to `sample(&ConnectionStats, closed)` and its call in `server/src/transport/server.rs` in one commit, and reached the release through both parents of `a7a6e2d02`; `claude/migration-official` (`9d1c98fe4`, `29ed6b663`, 12-07) changed it to `sample(&PathStats, remote)`; four branches wait unmerged (`docs/queue/MIGRATION-DOCS-INTO-RELEASE.md` on `claude/work-ledger`). Both sides were lab instruments for lab runs, each editing the server's call and the lab crate together | **Decided** (the owner, 2026-12-22: the server's telemetry is product code, not an experiment; in flight on `claude/telemetry-into-product`): **move** `lab/server-telemetry` → `server/telemetry/`, still behind the off-by-default feature, `check_telemetry_absent.sh` kept: it is code the server compiles, with the server's types, so the server's line owns and reviews it, and `lab/` keeps the readers of its rows. Cost: 19 files name the path (10 in `docs/`), two `Cargo.toml`, the Containerfile and both ignore files, `check_lab_absent.sh`. Against: a move does not stop two branches editing one function; since both changes were lab instruments, the clash would have happened at the new path too. It changes who reviews the edit, not whether one is needed |
| B2 | `server` → `lab/cc-classify` (feature `lab-classify`, `--congestion cubic-classify`, S2), 6 `cfg` sites (`main.rs` 2, `tuning.rs` 4) | no (feature off; `check_telemetry_absent.sh` checks its controller is absent) | a quinn-proto upgrade edits a lab crate. Evidence of a break: none in the full history (`git log -- lab/cc-classify`). Its verdict is in: "Rule: not default, in both readings … `cubic-classify` stays a lab flag" ([`transport/transport-conclusions.md`](transport/transport-conclusions.md) *Measured: CLASSIFY*, 2026-10-14) | **cut** the link: drop the feature, the dependency and `Congestion::CubicClassify`; the crate and its rows stay in `lab/` at the commit that measured it. Cost: ~10 lines in `server/`, the crate leaves the root workspace. Against: a re-run (DELAYCUT never started) restores it from git |
| B3 | `server` → `lab/disk-access-bench/src/frame_cache.rs` by `#[path]` (`server/src/media/lab_frame_cache.rs`, feature `lab-frame-cache`, S7) | no (feature off); the build stage copies the file | an edit to the bench's file breaks the server's feature build, and the dev image did not build without it: `7742e8f00` (12-11) "Without it the dev server failed to build". The cache is a product candidate: its trade-off stands and "the port is a proposal" ([`adr/disk-access.md`](adr/disk-access.md) *Next round for the readers*, item 4; §13: "**B1 goes to the owner as a proposal**") | **move** `frame_cache.rs` to `server/src/media/frame_cache.rs`, where the 12-10 rule puts a candidate; the bench reaches it through `series-server`, which it already depends on. Cost: one file, the `#[path]`, the Containerfile line and two ignore lines. Against: the candidate has not moved since 10-16; if S7 is cut, this row goes with it at no cost |
| B4 | root workspace members `lab/cc-classify`, `lab/server-telemetry`, `lab/noise-ingest` (`Cargo.toml`); the image's build stage must copy all three (`Containerfile` 27–32) | no (not `default-members`; build stage only) | the prod image's build fails if any of the three is missing or renamed. `noise-ingest` is named by no product crate; it is the Rust ingest's σ_min candidate, parked: "σ_min waits for phase 2's window" ([`av1/noise-point.md`](av1/noise-point.md) §Measured, [`lines/codecs.md`](lines/codecs.md)) | **move** `lab/noise-ingest`'s crate to `ingest/noise-sigma/` (beside `from-parser`, which it would join), its rows staying in `lab/`. Cost: one member path, Containerfile 31–32, two ignore lines, one doc. Against: a parked candidate the PCS team may own; moving it into `lab/`'s own workspace instead would take it out of the product's build and lock altogether, at the price of breaking the 12-10 rule. B1 and B2 settle the other two |
| B5 | lab-only state compiled ungated into the default server: `Sessions`' `advise_tile_names`, `stall`, `cwnd_follows`, `fill_resumes` (`transport/server.rs` 174–178); `TransportTuning`'s `reply_repeated_initial`, `segmentation_offload` (`tuning.rs` 80–85); `FrameStore::force_pool_reads`, `advised`; `FillReader::two_frames`; `Planner::fill_resumes`; the banner's `telemetry=absent`. *Found by*: the second search (the first had only the tuning fields) | yes, inert: each is set only by `lab_levers.rs` or a bench; `strings` finds three of their names in the prod binary | none observed: each is a bool or an `Option` read once. They make a reader of the product read the lab's levers | **leave**; the levers with no user go with S6. Cost: none. Against: gating each under `lab-levers` would add ~20 `cfg` sites, the shape that made B1 clash *`reply_repeated_initial` removed 2026-12-22.* |
| B6 | `patches/quinn-proto-0.11.19-reply-repeated-initial.patch`, applied by `patched/quinn-proto/build.rs` to every build, for the lab lever `--reply-repeated-initial` (S6: no user) | **yes**: the patched handshake code is in the prod binary, off at run time | every quinn-proto upgrade re-ports a lab lever's patch to the shipped dependency. **Happened once, at no cost**: the security upgrade to 0.11.19 (`3828400d4`, 12-06) moved it, hunk offsets only | **cut** with S6: the patch, the field, the flag. Cost: one patch file and ~15 lines. Against: the measurement it served cannot re-run without it (restored from git) *Removed 2026-12-22 (at `524e57ed0`), transport-conclusions §3.* |
| B7 | `lab/` patches against product source: 9 of `lab/`'s 14 patches, 8 in `lab/disk-access-bench/arms`, `lab/view-dk/opening`, `lab/ranked-deep-cause`, `lab/read-ahead` and `lab/decode-bench/copy/wrapper.patch` (→ `client/decode/wasm/openjph/htj2k_decoder.cpp`); the other 5 patch external coders (`lab/av1`); the gate checks that the two `arms/` patches still apply to `server/` (`gate.sh` 101–102). *Found by*: the second search (the first had `arms/` only) | no | a product edit near their hunks (`server/Cargo.toml`, `read_path.rs`, `uring_reader.rs`, `banner.rs`) fails the gate on a closed lab arm. **Happened once**: `2a36c526e` (10-26, many series under `--root`) re-ported `arms/ring-no-coop.patch` (22 lines) inside a product change | **cut** the gate step: a closed arm's patch applies at the commit its result names, as the seven other product patches already do. Cost: one gate step. Against: the arm can no longer be re-run on a newer tree without re-porting |
| B8 | `lab/` crates on product crates: `container-bench`, `disk-access-bench` → `series-server` (its `pub mod media`); `window-harness` → `native-client`, `fod`, `frame-envelope`, `series-bundle` | no | a product API change breaks a lab crate; the gate's `cd lab && cargo test` (`gate.sh` 374) catches it, and the product's author fixes it | **leave**: the lab measuring the product through its library is the intended direction. Against: it is one reason `FrameStore` and the readers are `pub` |
| B9 | `client/viewer/head.js` → `/lab/viewer/levers.js` (C11); the dev web set serves it and six more `lab/` modules (`web-files.sh`, nginx `location /lab/`) | the import ships; the file does not, so the page refuses (`web-files_test.sh`, `crafted.mjs`, `check_lab_absent.sh`) | a change to what levers set breaks the dev page; the gate runs `lab/viewer/levers.test.mjs` | **leave**: the one decided path from a page to `lab/` |
| B10 | lab seams in the shipped client: `LAB_KEYS` (C10); `View`'s `lab` option, `view-worker.js`'s computed `import(lab.check)`, the painter's `settle` hook; `controller.js` `ledger({flip})`; the boot stamps "for the lab's ledger"; the downloader's computed transport and `decoderWorker` URLs; `presets.js` `ALIASES` (C7); `refuseWebCodecs` (C3). *Found by*: the second search for the hooks and stamps | yes, inert without `levers.js` | a client refactor must keep the seam's shape for `lab/viewer/levers.js` and `hooks.js`; product commits that also edited `lab/viewer`: `3d9e25c4e` (12-01, ask-order settings removed), `a3a24708d` (12-03, transferred frames the default) | **cut by a named interface**: the `lab` object `levers.js` returns is already the one seam; name its fields in one place (`client/README.md` §The viewer), so a product change sees the contract it is breaking. Cost: a paragraph. Against: C10 and C11 may remove most of it |
| B11 | product checks and tests that import or run `lab/` helpers (lab-off-main T4): `client/paint/check.mjs` → `lab/order.mjs`; `settle-check.mjs` → `lab/opfs-cache/browser.mjs`; `client/view/presets.test.mjs` → `lab/view-dk/trace.mjs`; `client/viewer/demo-check.mjs` runs `lab/scripts/link_impair.py`; `client/paint/cells.mjs` and `client/decode/wasm/dav1d/make_*.sh` run `lab/scripts/gen_frame_pnm.py`; `client/paint/window.mjs` and `client/native/src/view.rs` read `lab/fixtures/window_grey16`; and one product check living in `lab/`: `lab/page-open/stale-port.mjs`, run by the gate as a "client:" step (`gate.sh` 208, *found by* the second search) | no (checks are kept out of the web set; `check_lab_absent.sh`) | a lab edit can red a product check; a lab clean-up can delete one (`stale-port.mjs`). Product commits that also edited the lab helper: `bd438f103` (12-16, presets renamed: `lab/view-dk`, `lab/read-ahead`) | **move** `lab/page-open/stale-port.mjs` to `client/viewer/`; **leave** the helpers (`git grep -l` at `e4c90544a`: `lab/order.mjs` in 120 files, 69 outside `docs/`; `link_impair.py` in 99, 63 outside `docs/`). Cost: one file and one gate line. Against: lab-off-main E moves all of them; that is worth it only if `lab/` leaves `main` |
| B12 | the product's served series are made through `lab/` (lab-off-main T6): `scripts/demo-series.sh` runs `lab/av1/fetch_data.sh` and `lab/av1/tools/ingest_coded.py` (the ingest's command) and imports `lab/av1/size.py`'s `Set` (the set reader); `ingest/from-parser/same.py` (the gate's two-ingest equivalence) imports `size`; `ingest/coded-frames/make_golden.py` (the contract's golden payloads) and `lossy_test.py` run `ingest_coded.py` | no (series are data, copied to the host) | a lab edit to `size.py` or `ingest_coded.py` changes what the demo serves and what the product's tests compare. Evidence of a break: none in the full history | **move** `ingest_coded.py` and `size.Set` into `ingest/coded-frames/` (product function, against the 12-10 rule); `fetch_data` stays the fixtures' tool. Cost: 68 files name `ingest_coded.py`, 33 import from `lab/av1`; a shim at the old path would keep the lab's callers. Against: the largest repoint here, for a break not yet seen |
| B13 | `deploy/agent.py`, the deploy host's agent (`wt-pacs-deploy.service`), imports `runner` (`COMMIT`, `answer`, `cleaned`, `git`, `hidden_of` …) from `lab/host/`. *Found by*: the second search only | not in an image; it runs on the deploy host | a lab-host change to `runner.py` changes the production deploy's agent; the gate runs `lab/host/runner_test.py` and `deploy/agent_test.py`. Evidence of a break: none in the full history | **move** the shared part of `runner.py` to `deploy/`, and let `lab/host` import it from there (the lab → product direction). Cost: one module, two imports, their tests. Against: both hosts deliberately share one protocol; the move keeps that and only changes its owner |
| B14 | the gate, CI and tooling run `lab/`: 14 `lab:` steps and four `client:` steps that run `lab/` code in `gate.sh`; `gate.yml` installs `lab/av1/requirements.txt` and fetches fixtures with `lab/av1/fetch_data.sh`; `image.yml` builds the dev image with the lab features; `scripts/perf_nightly.mjs`, `perf_counts.mjs`, `pgo_build.sh` (trained on `lab/fixtures`, run by no CI or deploy); `server/dev-server.py` serves `lab/` | no | a product change that breaks a gated lab tool fails the gate: the protection B15 lacks | **leave** |
| B15 | `lab/` modules that import product internals and are run by no gate step: `lab/av1`, `devices`, `decode-bench`, `faultbench`, `harness`, `htj2k-tiles`, `downloader-cost`, `stream-shape`, `visit-report`, `view-dk`. *Found by*: the first search, which resolved every named import | no | they break unseen. **Broken now**: `lab/view-dk/order-compare.mjs` and `dk-exact.mjs` import `wantFrom` and `windowOrder`, which `client/view/controller.js` no longer exports (run: `SyntaxError … does not provide an export named 'wantFrom'`); `lab/av1/delivery/total-time/deflate-worker.js` imports `units` from `av1-frame.js`, which now lives in `av1-payload.js`. 109 named imports resolve; the five that do not are these, and one names a bundle a build writes (`ws-session.js`). The same class, by text: the server's start-up banner (`transport/banner.rs`, `key=value` lines that harnesses and `lab/` scripts such as `lab/disk-access-bench/*_ab.py` read) has no check, so a key rename breaks them unseen; the lab's flag names are held by `main.rs`'s test `every_transport_flag_the_lab_passes_parses` | **leave** the direction; a lab tool's evidence file names the commit it runs at, and a broken tool is fixed by the row that re-runs it. Cost: none. Against: a gate step resolving every named import (~30 lines) would catch it, and would hand each product change the lab's dead tools |
| B16 | `client/decode/wasm/dav1d/build.sh`, `exact.mjs`, `make_*.sh`: `BUILD` defaults to `lab/.av1-build` (T5) | no | nothing: an untracked directory name | **leave** (a rename prevents no failure) |

**The rule the proposals imply.** Code the product compiles, deploys or tests lives in the product tree, even when only
a lab feature turns it on; `lab/` imports the product, and the product names `lab/` only through `head.js`'s gate and the
helpers and fixtures its checks list by name. A lab arm whose verdict is in leaves the product's source, features,
patches and gate steps with that verdict, and keeps its own code at the commit that measured it.

**Could the gate hold it?** The first sentence, partly: `check_lab_absent.sh` gains three greps — no path dependency or
`#[path]` from `server/` or `common/` into `lab/`, no root workspace member under `lab/`, and no file outside `lab/`,
`docs/`, the gate and CI naming a `lab/` path but an allow-list. The third must match a path built from parts as well as
a written one, or it passes on B13, whose `deploy/agent.py:14` builds `parent.parent / "lab" / "host"` and never writes
`lab/`. Measured at `e4c90544a`, Markdown and comment lines left out:
`git grep -nE "(^|[^A-Za-z0-9_.-])lab/|[\"']lab[\"']" -- ':!lab' ':!docs' ':!scripts/gate.sh' ':!.github' ':!*.md'`
names 41 files, `deploy/agent.py:14` among them; written as `lab/` alone it misses that line. The cost is the allow-list:
after B1–B4 and B11–B13 it still holds the ignore files, the Containerfile, the dev server, the absence checks themselves,
`head.js`, B11's helpers' callers and B16's build scripts, tens of files rather than a short list, and a quoted `"lab"`
used as a word (`scripts/dep_audit.py`'s label) needs an entry too. It cannot hold a path it does not see whole: one
read from a variable or the environment (`PYTHONPATH` set by a caller), a string split or joined, or a `..` walk to a
constant defined elsewhere. For those the only check is a sweep by mechanism, as this section's second search. The
second sentence is a judgement on each verdict and no check can hold it; B5's inert fields fall on the same side.

**Limits.** One tree, one commit, read by text search and two runs of the existing checks; a crossing through a computed
name (B10's URLs) is found only where a comment or a lab caller names it. "No evidence of a break" means none in the full
history. Nothing was timed; no fixture is involved; costs are file counts from
`git grep`, not estimates of review time.

*In plain words:* the product and the lab are tangled in sixteen places. Most are harmless or protected by the gate. Five
are worth fixing because they have broken or will: the server's telemetry and frame cache live in `lab/` although the
server compiles them (the owner has decided the telemetry moves into the server); a measured-and-rejected congestion controller and an unused
handshake patch still ride in the product; and the production deploy agent and the demo's data pipeline borrow lab
scripts. Three lab tools are already broken by product changes nobody saw. Moving the five takes a few files each;
the gate can then enforce most of the boundary with three more searches, though one needs a list of tens of allowed
files and none can see a path a program assembles while it runs.

## Found on the way (not changed here)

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
