# The review's own sweep (before reading §Product and lab)

At `f88d52c96` (PR 598's base: `claude/release-v0` aa8e4958e + `claude/paths-inventory`), 2026-12-21 22:55-23:05 UTC.
Searches: `grep 'lab/'` outside `lab/` and `docs/` (code, scripts, deploy, workflows, ignore files); `[features]` and
`cfg(feature` in `server/`; Cargo `path =` from `lab/` into the product; JS/Python imports from `lab/` into the product.
Written before PR 598's section was opened. (Its status file's 15-line Result was read at the due check, so this is
not blind to its list of B-numbers' headlines.)

## Product to lab

| # | crossing | reaches the shipped image? (how read) |
| --- | --- | --- |
| S1 | `server` optional dep `server-telemetry` (lab/server-telemetry), feature `telemetry`; a root workspace member | no in prod (`SERVER_FEATURES=` empty in Containerfile); yes in the dev image (`image.yml:57`) |
| S2 | `server` optional dep `cc-classify` (lab/cc-classify), feature `lab-classify`; `Congestion::CubicClassify` behind cfg | as S1 |
| S3 | `server/src/media/lab_frame_cache.rs` `#[path = "../../../lab/disk-access-bench/src/frame_cache.rs"]`, feature `lab-frame-cache` | as S1; the build stage copies the file (Containerfile:34) |
| S4 | `lab/noise-ingest` a root workspace member no product crate names; copied into the build stage only so cargo resolves | no (non-default member) |
| S5 | the three lab crates' manifests and sources copied into the Containerfile's `workspace` stage and allow-listed in `.containerignore` / `Containerfile.dockerignore` | build stage only; `check_lab_absent.sh` reads the shipped stages only |
| S6 | `TransportTuning.reply_repeated_initial`, `segmentation_offload` (lab-only, `#[arg(skip)]`) and the quinn-proto patch `reply-repeated-initial` compiled into every build | yes: fields and patched code in the default binary (to be confirmed by `strings`) |
| S7 | `client/viewer/head.js` dynamic `import("/lab/viewer/levers.js")`; dev web set adds seven lab modules (`web-files.sh:28`); nginx `location /lab/` | prod: no (web-files_test.sh, check_lab_absent.sh); dev: yes |
| S8 | product checks importing lab modules: `client/paint/check.mjs` and `scripts/perf_nightly.mjs` (lab/order.mjs), `client/paint/settle-check.mjs` (lab/opfs-cache/browser.mjs), `client/view/presets.test.mjs` (lab/view-dk/trace.mjs), `client/viewer/demo-check.mjs` (lab/scripts/link_impair.py) | no (checks) |
| S9 | product build/data scripts running lab tools: `scripts/demo-series.sh` (lab/av1/fetch_data.sh, lab/av1/tools/ingest_coded.py, lab/av1/.venv), `ingest/coded-frames/lossy_test.py` (ingest_coded.py), `ingest/from-parser/same.py` (sys.path lab/av1), `client/decode/wasm/dav1d/*.sh` (lab/.av1-build, lab/scripts/gen_frame_pnm.py), `client/paint/cells.mjs`, `scripts/pgo_build.sh` (lab/fixtures, lab/scripts/gen_*), `client/native/src/view.rs` test (lab/fixtures/window_grey16) | demo data: yes, the shipped demo series is made through a lab tool; the rest no |
| S10 | `server/dev-server.py` serves `/lab/harness/` | no (dev server) |
| S11 | the gate runs ~30 lab tests and builds (lab/host, lab/phone, lab/devices, lab/client-telemetry, lab/net-client, lab workspace, Go clients) and `git apply --check` the disk-access arms patches | no |
| S12 | the lab host's deploy (`lab/host/deploy.sh`) pulls the release's images; `image.yml` builds the dev image for it | dev image only |

## Lab to product

| # | crossing | what breaks it |
| --- | --- | --- |
| S13 | lab Cargo crates on product crates by path: container-bench and disk-access-bench on `series-server`; window-harness on `native-client`, `fod`, `frame-envelope`, `series-bundle` | a product API change; the gate's lab workspace step catches a compile break |
| S14 | ~157 lab JS/TS/HTML files import `client/` modules; ~30 lab py/sh name product paths | caught only where the gate runs the file |
| S15 | lab tools reading the server's start-up banner (`server/src/transport/banner.rs`) and its flags (`main.rs` test `every_transport_flag_the_lab_passes_parses`) | a flag rename; the test holds the flags, nothing holds the banner's keys |

## Candidates in lab/ (the owner's rule of 12-10)

S2 (`cubic-classify`, a congestion-controller candidate), S3 (a process-wide frame cache, a disk-access candidate) are
product candidates compiled by the server from `lab/`. S1 is a lab instrument, not a candidate, but is product-compiled.
