# Surface census by reading: server side and ingest

Read at `claude/surface-census` = `origin/claude/release-v0` `524e57ed0`, 2026-12-22. Nothing was built or run. "Callers"
means `git grep` over the whole repository; `docs/` and committed `*.jsonl` rows are counted only where a row says so.
A prior inventory already covers much of this area: `docs/paths-inventory.md` (S1–S13, D1–D13, at `aa8e4958e`). Where a
row repeats one of it, the row says so; the S/D rows were not re-proposed.

## 1. Command-line flags

### series-server (`ServeConfig`, `server/src/transport/server.rs:35-72`; `TransportTuning`, `tuning.rs:57-86`; `AdmissionLimits`, `admission.rs:11-19`; `LabLevers`, `lab_levers.rs:9-38`)

| flag | defined | passed by (product) | passed by (lab / test) | verdict |
| --- | --- | --- | --- | --- |
| `--port` | server.rs:37 | `deploy/compose.host.yml:16` (exact, 4434) | many lab scripts, `deploy/server_start_test.sh` | product |
| `--series` | server.rs:40 | `deploy/server-start.sh:34` | gate checks, lab | product |
| `--root` | server.rs:43 | `deploy/server-start.sh:28` (EVERY_SERIES) | `client/viewer/series-check.mjs`, lab | product (S10) |
| `--cert-pem`, `--key-pem` | server.rs:45-48 | `deploy/server-start.sh:28,34-35` | lab, `server/tests/probe.rs` | product |
| `--bind` | server.rs:51 | `deploy/compose.host.yml:8,16` | lab | product |
| `--websocket` | server.rs:61 | `deploy/compose.yml:21`, `compose.host.yml:8,16` | `client/contract/run_wire.sh:34`, lab | product (S3); **not** passed to `exact` under `compose.yml` alone, see §6 |
| `--allow-origin` | server.rs:67 | `README.md:476,495,498,559`, `scripts/demo-pair.sh` (no compose passes it; default same-host) | `lab/origin/probe.cjs:14` | product (S12) |
| `--max-sessions`, `--max-sessions-per-address` | admission.rs:14,17 | operator knobs, `deploy/README.md:219,400`; no compose passes them | `lab/admission/cell.sh`, `client/viewer/check.mjs` | product (documented operator knob, default in every shipped config) |
| `--max-idle-timeout-ms` | tuning.rs:64 | operator knob, `deploy/README.md:223`; no compose passes it | `lab/scripts/first_ask_cells.sh`, `lab/session-survival/cells.sh`, `idle_session_cost.sh` | product (documented) |
| `--keep-alive-interval-ms` | tuning.rs:68 | none | `first_ask_cells.sh`, `lab/session-survival/cells.sh` | lab; ADR `transport-idle-sessions.md` *proposed* (`docs/defaults.md:38`) — owner's open question |
| `--initial-window-bytes` | tuning.rs:74 | none | `first_ask_cells.sh`, `lab/proposals/{p4,r4}.sh`, `lab/devices/arms.json`, `lab/host/arms_test.py` | lab; owner made it "proposed, opt-in" 2026-10-13 (`docs/defaults.md:39`) |
| `--send-window-bytes` | tuning.rs:61 | none | `client/contract/run_wire.sh:34` (gate), `lab/asks-first/run.mjs:67`, `lab/scripts/lossy_link_levers.sh:22`, `telemetry_e2e_baseline.sh:26` | lab + test; "windows stay at quinn's defaults" (`docs/defaults.md:35`) |
| `--initial-rtt-ms` | tuning.rs:78 | none | `lab/scripts/controller_cells.sh:126` only | lab; "not changed" (`docs/defaults.md:40`) |
| `--congestion` `bbr` (default) / `cubic` / `cubic-restart` / `bbr-bound` | tuning.rs:12-25,70 | none (default `bbr`) | many lab scripts and rows | product default; the others lab (the complexity summary item 6; S2) |
| `--congestion cubic-classify` | tuning.rs:22-24 | — | `lab/cc-classify/run.sh` | lab (feature `lab-classify`) |
| `--opening-ask [true\|false]` | server.rs:58 | none (default on) | bare flag only: `lab/scripts/first_ask_cells.sh:211,226,255-256,292-293`, `lab/page-open/run.mjs:197`; nothing passes `false` | none for `false` (S5) |
| `--raw-quic` | server.rs:64 | none (`deploy/README.md:280`) | `lab/switch-client/*`, `lab/loopback-relay/run.sh`, `client/paint/window.mjs`, `client/native/src/transport.rs` | lab / paused native client (S4) |
| `--force-pool-reads` | lab_levers.rs:12 | — | `lab/scripts/cold_series.sh`, `fill_order_cells.sh`, `scripts/perf_counts.mjs`, disk-access-bench | lab (feature) |
| `--hold-sessions` | lab_levers.rs:15 | — | only context lines of `lab/disk-access-bench/arms/{fit-zeroed,ring-no-coop}.patch:11` | none (S6) |
| `--stall-after-bytes` | lab_levers.rs:18 | — | `lab/session-survival/recycle_cells.sh` | lab |
| `--segmentation-offload` | lab_levers.rs:22 | — | `lab/scripts/lossy_link_levers.sh:24`, `README.md:563` | lab |
| `--send-window-follows-cwnd` | lab_levers.rs:26 | — | `lab/ranked-deep-cause/run.mjs`, `lab/host/arms_test.py` | lab (moving the lab's code out of the product touches it) |
| `--reply-repeated-initial` | lab_levers.rs:30 | — | none outside `server/` and docs | none (S6; the complexity summary item 7) |
| `--advise-tile-names` | lab_levers.rs:33 | — | `lab/disk-access-bench/tile_advice_ab.py` | lab (already covered: moving the lab's code out of the product) |
| `--fill-resumes-after-asks` | lab_levers.rs:36 | — | none outside `server/` and docs | none (S6) |

### Other product binaries

| binary / flag | defined | passed by | verdict |
| --- | --- | --- | --- |
| `series-probe --addr` | `server/src/bin/series-probe.rs:21` | `deploy/compose.host.yml:12,18`; `server/tests/probe.rs:79` | product |
| `series-probe --cert-pem` | series-probe.rs:24 | `deploy/compose.yml:32`, `compose.host.yml:12,18` | product |
| `series-probe --timeout-ms` (default 1500) | series-probe.rs:26-27, read :65,67 | `server/tests/probe.rs:79` only (`1000`); compose's own `timeout: 2s` bounds it | **test** |
| `pack-series --metadata --frames --output` | `tools/pack-series/src/main.rs:12-17` | `ingest/from-dicom/from_dicom.py:60` | product |
| `from_dicom.py BUILD INPUT OUT --jobs` | `ingest/from-dicom/from_dicom.py:35-40` | `README.md:161`, `scripts/stacks_end_to_end.sh:23` | product |
| `from_dicom.py --codec --preset` | from_dicom.py:38-39 | tests, lab | already covered (moving lossless AV1 to the lab removes both) |
| `stack_fixture.py` (subcommands, `--size --channels --modality --cine-rate`) | `ingest/from-dicom/stack_fixture.py:79-89` | not checked who calls each option | not checked |
| `from-parser SERIES OUTPUT --jobs --optimal-quality --group` | `ingest/from-parser/src/main.rs:20-34` | `ingest/from-parser/same.py:75` (harness), `lab/noise-ingest/run.py:24`; no deploy | test/lab — the complexity summary item 1 |
| `pacs-receiver ROOT INCOMING` (positional, no clap) | `ingest/receiver/src/main.rs:7-11` | no deploy, script or systemd unit runs it; tests use the library | product binary with no deployed caller (none in `deploy/`) |
| `carrier --root --tcp --cert --key --allow` | `carrier/src/main.rs:16-26` | `carrier/README.md:27-28` only; no deploy unit | product binary, no deployed caller |
| `carrier --max-size --stall-secs` | carrier/src/main.rs:27-30 | `carrier/README.md:29-30` (documented); tests build `Limits` directly (`carrier/tests/common/mod.rs:74-75`) | product (operator knob, default everywhere) |
| `sender --profile EXAM SERIES…` | `carrier/sender/src/main.rs:28-36` | `carrier/sender/tests/*` | product; profile keys `transport`/`metadata` already covered (removing unused code) |
| `pacs-verify PATHS --json` | `tools/pacs-verify/src/main.rs:16-20` | none outside its crate | product tool, no caller (the complexity summary item 12: waits for a deployed study DB) |
| `check-fastpath TARGET` | `tools/check-fastpath/src/main.rs:11` | `lab/container-bench/Containerfile.dockerread:24` only | lab — the complexity summary item 12; see §6 for the README's claim |

## 2. Environment variables read by product code

| variable | read at | set by | verdict |
| --- | --- | --- | --- |
| `RUST_LOG` | `server/src/main.rs:15`, `carrier/src/main.rs:36` (`EnvFilter::from_default_env`) | operator; `lab/scripts/workstation_run.sh:215` | product |
| `WTPACS_READ_PATH` (`auto`/`pool`) | `server/src/transport/server.rs:185` → `media/read_path.rs:40-46` | `lab/scripts/workstation_run.sh:215` only; **no compose `environment:` passes it** (`deploy/compose.yml:14-20`) | product (documented kill switch, `docs/adr/disk-access.md:51,1299`); in a container it needs a compose edit. S1; the complexity summary item 2 |
| `WTPACS_TELEMETRY`, `_PATH`, `_SUMMARY_MS` | `server/telemetry/src/tap.rs:212,215`, `sink.rs:123` | `lab/scripts/telemetry_e2e_baseline.sh`, `telemetry_kill_test.sh`, `verify_e2e.py` | lab (feature `telemetry`) |
| `WTPACS_PATH_TELEMETRY`, `_MS`, `_PATH` | `server/telemetry/src/path.rs:64,77,142` | `lab/host/compose.stats.yml`, `lab/scripts/deep_queue_cells.sh`, `lab/session-survival/*` | lab |
| `WTPACS_CC_TRACE`, `WTPACS_LOSS_TRACE` | `server/telemetry/src/cc_trace.rs:231` | `lab/av1/delivery/*/run.mjs`, `lab/loss-class/run.py`, `lab/phone/losses.py` | lab |
| `LAB_FRAME_CACHE_BYTES/ADMIT/MUTATE` | `server/src/media/lab_frame_cache.rs:23-29` | `lab/disk-access-bench/frame_cache_ab.py` | lab (S7) |
| `CARGO_TARGET_DIR` | `ingest/from-dicom/from_dicom.py:22`, `ingest/from-parser/same.py:27` | the developer | product (finds `pack-series`) |
| `INGEST_BUILD` (build time) | `ingest/from-parser/build.rs:5` | `scripts/gate.sh`, `scripts/stacks_end_to_end.sh`, `client/native/build.rs` | test/lab (from-parser, item 1) |
| `INGEST_AOMENC` (compile-time `env!`) | `ingest/from-parser/src/optimal.rs:12` | `ingest/from-parser/build.rs` | item 1 |
| `RECEIVER_CRASH_STEP/PACKAGE` | `ingest/receiver/src/test/crash.rs:21-27` | the crash test itself | test |
| deploy start: `SERIES WT_URL RESTART_AFTER CLIENT EVERY_SERIES WS_URL` | `deploy/server-start.sh:6` | `deploy/compose.yml:14-20` (server), `:46-50` (exact: no `EVERY_SERIES`, `WS_URL` → defaults empty) | product (D4, D7, D9, D13) |
| nginx: `SERIES WT_URL EXACT_SERIES EXACT_WT_URL VISIT_REPORTS WS_UPSTREAM` | `deploy/nginx/entrypoint.sh` | `deploy/compose.yml:64-70`, `compose.host.yml` (`WS_UPSTREAM: ""`) | product (D8) |
| deploy agent: `DOMAIN PUBLISH_ADDR DEPLOY_CLONE DEPLOY_RESULTS HOME` | `deploy/agent.py:47-48,117` | `deploy/wt-pacs-deploy.service` (not opened line by line: not checked which it sets) | product, setters not checked |
| PCS script: `CARRIER CERT KEY CACERT STALL_SECS ATTEMPTS BACKOFF_SECS POLL_SECS WAIT_SECS` | `carrier/pcs/send-package.sh:5-94` | `carrier/sender/src/main.rs:14-24` (profile → env, :132); `carrier/tests/pcs.rs:113-119` | product |
| PCS script: `STATE` | `carrier/pcs/send-package.sh:15` | nobody in the repository (`SCRIPT_SETTINGS` has no `state`); documented for the standalone script, `docs/ingest/link.md:974` | product-by-document, set by no one; not a candidate (a PCS operator running the script alone loses the path) |

## 3. Cargo features (workspace members only)

| crate / feature | gated code | enabled by | verdict |
| --- | --- | --- | --- |
| server `uring` (default) | `media/read_path.rs` 29 cfg, `media/mod.rs:6`, `frame_store.rs` 1 | every default build; off: `scripts/gate.sh:367` (`--no-default-features` check) | product — the complexity summary item 2 (S1) |
| server `telemetry` | 27 cfg: `server.rs` 15, `pipeline.rs` 7, `banner.rs` 2, `lib.rs:2`, `main.rs:28`, `tuning.rs:125` | `.github/workflows/image.yml:57` (dev image), `scripts/gate.sh:349`, lab scripts (`deep_queue_cells.sh:35`, `session-survival/*`, `short-transfer-gap/build.sh:12`, `lab/av1/delivery/*/run.mjs`) | lab (S8) |
| server `lab-levers` | 21 cfg: `server.rs` 15, `transport/mod.rs` 2, `lib.rs:6`, `main.rs` 3; `lab_levers.rs` (112 lines) | image.yml:57, `gate.sh:394,396`, `README.md:557`, lab scripts | lab, by design |
| server `lab-classify` | `tuning.rs` 4, `main.rs` 2; dep `lab/cc-classify` (a workspace member) | image.yml:57, `gate.sh:393`, `lab/cc-classify/run.sh:25` | lab (item 6) |
| server `lab-frame-cache` | `media/mod.rs:3`, `pipeline.rs` 4; `media/lab_frame_cache.rs` (59 lines, `#[path]` to `lab/disk-access-bench/src/frame_cache.rs`) | image.yml:57, `gate.sh:392` (check), `lab/disk-access-bench/frame_cache_ab.py` | lab (S7 "keep"; merge-readiness C6 "owner's trade-off") |
| server `cert-compression` | no cfg in `src/`; rustls features only (`server/Cargo.toml`) | `gate.sh:369` (check), `lab/scripts/cert_chain_cells.sh:113` | lab — no product build enables it (S9 "keep") |
| wasm `console_error` (default) | `client/transport/wasm/src/lib.rs:8` | every wasm-pack build | product (client area; not looked at further) |
| native-client `decode`, `paint`, `window` | `client/native` | `gate.sh:276,355`, `client/paint/native.mjs:38`, `client/paint/window.mjs:119` | paused native client: test/lab |
| `common/*`, carrier, sender, receiver, pack-series, pacs-verify, check-fastpath, from-parser, telemetry, cc-classify, noise-ingest | — | no `[features]` table | — |

`lab-fit-zeroed` and `lab-ring-no-coop` (`lab/disk-access-bench/README.md:41`, `ring_coop_ab.py:11`) exist only inside
their `arms/*.patch`; not features of the tree as committed. `lab/` crates outside the workspace (`window-harness`,
`metadata-store`, `disk-access-bench`) have features of their own; out of scope.

## 4. `pub` items

**Method.** A script (`pubscan.sh` beside this file) listed every `pub fn|struct|enum|const|type|trait` above `mod tests`
in `server/src/media/*.rs` and `common/*/src/*.rs` and counted `git grep -w` hits outside its file. Generic method names
(`new`, `read`, `get`, `open`, `parse`, `stats`, …) give no signal that way and were **not checked**. `server/telemetry`,
`server/src/transport/*` (all `pub(crate)` except the re-exports below), `carrier`, `sender` and `pacs_receiver` were
sampled only (the last three: their `pub` serves their own binary and integration tests; sampled `Stop`, `unpackable`,
`kept_or_rebuilt`, `Stored`, `NotBuilt`, `Outcome` — all used, none outside its crate but tests).

**What leaves the server crate** (every `series_server::` path outside `server/src`, `git grep`):

| export | defined | used outside the crate by | verdict |
| --- | --- | --- | --- |
| `run_server`, `ServeConfig` | lib.rs:8 | `server/src/main.rs`; `client/native/src/transport.rs:227,243` (paused); `lab/switch-client` | product |
| `PROBE_ALPN` | lib.rs:8 | `server/src/bin/series-probe.rs:9` | product |
| `Congestion`, `TransportTuning` | lib.rs:8 | `server/src/main.rs` `mod tests` only (:53) | test |
| `LabLevers` | lib.rs:5-6 | `main.rs` tests under `lab-levers` | lab |
| `record` (telemetry re-export) | lib.rs:2-3 | `main.rs:30` under `telemetry` | lab |
| `transport` (pub mod) incl. `transport::AdmissionLimits` (`transport/mod.rs:18`) | lib.rs:4 | nobody outside the crate | none (as an export) |
| `media::frame_store::{FrameStore, FrameSpan}` | frame_store.rs:21,27 | `lab/container-bench`, `lab/disk-access-bench` (5 files) | lab |
| `media::frame_store::nowait_supported_at` | frame_store.rs:218 | `tools/check-fastpath/src/main.rs:7` only | lab (item 12) |
| `media::read_path::{FillReader, TileReader, ReadMode, TILE_SLOTS}` | read_path.rs:26,32,134,324 | the same lab benches | lab |
| `media::uring_reader::UringReader` | uring_reader.rs:23 | `lab/container-bench`, `lab/disk-access-bench/src/bin/ring_scale.rs` | lab |
| `media::series_tree::*` (`SeriesName`, `SeriesRefusal`, `SeriesTree`, `series_path`, `is_the_servers`) | series_tree.rs:19-125 | nobody outside the crate | none (as an export) |
| `media::frame_pool::{hand_off, put_back}` | frame_pool.rs:30,34 | nobody outside the crate | none (as an export) |
| `read_path::FILL_WINDOW`, `ReadStats`, `ring_built`, `ring_probe` | read_path.rs:28,51,238-246,505 | nobody outside the crate (`ring_*` names in `lab/` are other symbols, not checked one by one) | none (as an export) |

**common/** (every `pub` item checked):

| crate | items used by product outside the crate | used outside only by lab / tests / native |
| --- | --- | --- |
| `fod` | `FodMsg`, `encode_fod_msg`, `decode_fod_msg` (wasm `session.rs:8`), `decode_fod_body` (server test, native, `lab/switch-client`) | `check_fod_len` (native `transport.rs:175`, `lab/switch-client/src/wire.rs:5`); `MAX_FOD_LEN` (server test `server.rs:1267` only) |
| `frame-envelope` | `INDEX_LEN`, `FRAME_HEAD_LEN`, `frame_head` (`server/src/transport/link.rs:9`), `envelope_len`, `unwrap` (wasm), `MAX_CODESTREAM_LEN` (series-bundle, pacs-verify) | `MAX_FRAME_LEN` (`lab/window-harness/src/bin/{cold_fill,fill_load}.rs`) |
| `from-disk` | `open_uncached` (receiver, pacs-verify), `drop_cached` (`ingest/receiver/src/study_db.rs:287`) | — |
| `series-bundle` | `read_layout`, `ParsedLayout` (receiver `merge.rs:6`), `write_bundle`, `BundleWriter` (pack-series, receiver) | `HEADER_SIZE`, `INDEX_ENTRY_SIZE`, `MAGIC`, `VERSION` are `pub` in private `mod format`: crate-internal already |
| `study-db` | `FILE_NAME`, `LEVELS` (pacs-verify), `create`, `put`, `hash_text`, `group_hash` | `SCHEMA` (`lib.rs:12`): no user outside the crate (the `SCHEMA` hits elsewhere are other constants) |

## 5. MERGE list

| # | the two | evidence | verdict |
| --- | --- | --- | --- |
| M1 | `TransportTuning.{segmentation_offload, reply_repeated_initial}` `#[arg(skip)]` fields and `LabLevers`' same-named flags | `tuning.rs:81-86` "set by `--…`, a flag of the `lab-levers` build"; `lab_levers.rs:22,30` | already proposed: `docs/paths-inventory.md` S6 ("their product-build fields merge into one") |
| M2 | feature `uring` off and `WTPACS_READ_PATH=pool` | both put every tile on the pool (`read_path.rs:342-343`; `docs/merge-readiness.md:843` U10) | two off switches for one path; the complexity summary item 2 decides both |
| M3 | `--cert`/`--key` (carrier, `carrier/src/main.rs:20-22`) and `--cert-pem`/`--key-pem` (series-server `server.rs:45-48`, series-probe `:24`) | the same concept, a PEM certificate and key, under two flag names in one product | rename carrier's to `--cert-pem`/`--key-pem` (no deployed caller: only `carrier/README.md:27-28`) |
| M4 | `--opening-ask` bare form and its default | `server.rs:58` `num_args 0..=1, default_missing_value "true"` exists so the lab's bare flag still parses (`main.rs:94-99`) | S5 (remove the flag) |
| — | `--force-pool-reads` and `WTPACS_READ_PATH=pool` | look alike, are not: a forced miss vs which reader takes a miss (S1, `lab_levers.rs:11`) | not a merge |

## 6. Defects found while reading (not simplifications; neither run)

1. **`exact` under `compose.yml` alone has no WebSocket, yet publishes TCP 4434.** `deploy/compose.yml:37-60` gives
   `exact` no `command`, so no `--websocket`; `:57` publishes `4434:4433/tcp`, which then reaches nothing. Only
   `compose.host.yml:16` passes `--websocket` to `exact`. `deploy/README.md:276-278` says `exact` "needs the flag as well,
   and keeps its own TCP 4434". Published-mode `?client=ws` on an optimal-quality pair's exact series would then fail
   (inferred; nginx's `/id/` goes to `WS_UPSTREAM: server:4433` only, `compose.yml:70`). Fix: `command: ["--websocket"]`
   on `exact`, or drop `:57` and say so.
2. **`deploy/README.md:801` says `check-fastpath` is "shipped in the server image"**; `deploy/Containerfile:45,52-53`
   builds and copies only `series-server` and `series-probe`. Either the line or the image is wrong (the complexity summary
   item 12 already proposes dropping `check-fastpath`; the README line goes with it).

## 7. CANDIDATES

New here:

| # | item | lines that would go | what a reader loses | fix-row sketch |
| --- | --- | --- | --- | --- |
| C1 | `--initial-rtt-ms` out of the default build | `tuning.rs:76-79,96,118-120,143-145` (~9) move under `lab-levers` (or go, with `controller_cells.sh:126`) | nothing: no deploy passes it, "not changed" (`docs/defaults.md:40`) | "initial-rtt-ms joins the lab levers" |
| C2 | `--send-window-bytes` out of the default build | `tuning.rs:59-62,91,107-109,132-134` (~10) move under `lab-levers` | nothing for a reader; **cost**: the gate's `client/contract/run_wire.sh:34` passes `--send-window-bytes 2000000` to a default build — that line must drop it (reason for it not checked) or the check builds with `lab-levers` | "send window joins the lab levers; run_wire drops it" |
| C3 | `series-probe --timeout-ms` | `series-probe.rs:26-27` → a `const` (~2); `server/tests/probe.rs:79` drops `"--timeout-ms","1000"` | nothing: only the test passes it, compose bounds the probe at 2 s | "probe timeout a constant" |
| C4 | export surface of `series_server` and `common` narrowed | `pub mod transport` → private (`lib.rs:4`); `media::series_tree`, `frame_pool`, `FILL_WINDOW`, `ReadStats` → `pub(crate)`; `study_db::SCHEMA`, `fod::MAX_FOD_LEN` → private; 0 lines, visibility only | nothing; a reader learns from the keyword that no other crate uses it. `media`'s readers stay `pub` while `lab/` benches link them | "pub only what another crate uses" |
| C5 | carrier `--cert`/`--key` → `--cert-pem`/`--key-pem` (M3) | 0 lines; `carrier/src/main.rs:20-22`, `carrier/README.md:27-28` | nothing (no deployed caller) | "one flag name for a PEM" |

Owner-decided, so **not** candidates: `--keep-alive-interval-ms` (ADR proposed, open), `--initial-window-bytes` (owner's
"opt-in" 2026-10-13), `--max-idle-timeout-ms` and `--max-sessions*` (documented operator knobs), carrier
`--max-size`/`--stall-secs` (documented operator knobs), `STATE` (standalone PCS script's knob), `WTPACS_READ_PATH`
(the documented kill switch; at most add it to compose's `environment:` so a container operator can pull it).

## Already covered (named, not proposed again)

* Moving the lab's code out of the product: `--send-window-follows-cwnd`, `--advise-tile-names`, two-frame window (`windowing_two_frames`,
  `read_path.rs:158`), stall bytes.
* Removing unused code: sender profile `transport`/`metadata` keys (`carrier/sender/src/main.rs:56-62`), receiver `update`.
* Moving lossless AV1 to the lab: `from_dicom.py --codec`, `--preset` (`from_dicom.py:38-39`).
* `docs/paths-inventory.md`: S5 `--opening-ask` (remove), S6 `--hold-sessions`, `--reply-repeated-initial`,
  `--fill-resumes-after-asks` (remove), S7 `lab-frame-cache` (keep), S9 `cert-compression` (keep), S4 `--raw-quic`.
* the complexity summary item 1 (from-parser and its flags, `INGEST_BUILD`/`INGEST_AOMENC`), item 2 (`uring`,
  `WTPACS_READ_PATH`), item 6 (`--congestion` variants, `lab-classify`), item 7 (`--reply-repeated-initial`'s patch),
  item 12 (`check-fastpath`, `nowait_supported_at`, `pacs-verify`).
