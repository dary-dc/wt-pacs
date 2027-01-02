#!/usr/bin/env bash
# Before pushing, fail-fast. What it needs: README.md §Prerequisites.
#   scripts/gate.sh [--quick] [--no-browser] [--parts LIST] [--brief [--log PATH]]   --quick skips the decoders' rebuild and the absence checks; no docker daemon skips the rebuild by name, except under CI=true
#   --parts runs only the listed parts of product, lab and native, comma-separated; all three by default
#   --brief writes the full output to PATH (default a new temporary file) and prints only the closing lines, or on failure the whole log and its path
# CARGO_TARGET_DIR is respected; the server absence check builds a default-feature release.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
usage() { echo "usage: scripts/gate.sh [--quick] [--no-browser] [--parts product,lab,native] [--brief [--log PATH]]" >&2; exit 2; }
quick=0
browser=1
brief=0
brief_log=
parts=product,lab,native
while [[ $# -gt 0 ]]; do
  case "$1" in
    --quick) quick=1 ;;
    --no-browser) browser=0 ;;
    --parts) [[ $# -ge 2 && "$2" =~ ^(product|lab|native)(,(product|lab|native))*$ ]] || usage; parts=$2; shift ;;
    --brief) brief=1 ;;
    --log) [[ $# -ge 2 ]] || usage; brief_log=$(realpath -m -- "$2"); shift ;;
    *) usage ;;
  esac
  shift
done
[[ -z "$brief_log" || $brief -eq 1 ]] || usage
cd "$ROOT"

LOG="$(mktemp -d)"
finish() {
  local status=$?
  rm -rf "$LOG"
  if [[ $brief -eq 1 ]]; then
    if [[ $status -eq 0 ]]; then
      sed -n '/^GATE OK in /,$p' "$brief_log" >&3
    else
      cat "$brief_log" >&3
      printf 'gate log: %s\n' "$brief_log" >&3
    fi
  fi
}
trap finish EXIT
if [[ $brief -eq 1 ]]; then
  brief_log="${brief_log:-$(mktemp -t gate-log.XXXXXX)}"
  exec 3>&1 >"$brief_log" 2>&1
fi
t0=$SECONDS
step() { printf '\n== %s\n' "$*"; }
# run N CMD...: the last N lines on success, every line on failure; SKIPPED lines kept for the recap.
run() {
  local n=$1; shift
  local t=$SECONDS out="$LOG/step"
  if "$@" >"$out" 2>&1; then
    tail -n "$n" "$out"
    grep -h 'SKIPPED' "$out" >>"$LOG/skipped" || true
    printf '   (%d s)\n' $((SECONDS - t))
  else
    cat "$out"
    printf '\nGATE FAILED: %s\n' "$*" >&2
    exit 1
  fi
}
skip() { echo "SKIPPED: $*" | tee -a "$LOG/skipped"; }
part() { [[ ",$parts," == *",$1,"* ]]; }
PYTHON="${PYTHON:-python3}"
numpy=0
"$PYTHON" -c "import numpy" 2>/dev/null && numpy=1
export INGEST_BUILD="${INGEST_BUILD:-$ROOT/ingest/.build}"

if part product; then
  step "prerequisites: the committed builds are their pins; the WASM client newer than its sources; playwright, Chromium and the decoder vendor"
  source client/contract/browser_env.sh
  require_transport_wasm
  built=client/decode/wasm/built
  # The committed builds are the deploy (deploy/README.md §Run it): their bytes, every file and no other, are the pins'.
  (cd "$built" && sha256sum -c --quiet ../build/manifest.sha256 \
    && diff <(cut -d' ' -f3- ../build/manifest.sha256) <(find . -type f ! -path './.work/*' | sed 's#^\./##' | LC_ALL=C sort)) \
    || { echo "$built is not what client/decode/wasm/build/manifest.sha256 pins" >&2; exit 2; }
  (cd client/transport/ts && sha256sum -c --quiet manifest.sha256) \
    || { echo "client/transport/ts/dist/session.js is not what client/transport/ts/manifest.sha256 pins" >&2; exit 2; }
  if [[ $quick -eq 0 ]]; then
    for tool in nm strings; do
      command -v "$tool" >/dev/null || { echo "missing $tool (binutils): the absence checks read the built artifacts" >&2; exit 2; }
    done
  fi
  if [[ $browser -eq 1 ]]; then
    require_browser
    require_vendor
  fi

  step "repo: comment budget"
  run 1 scripts/comment_budget.sh

  step "repo: every server flag and client option is set by the product or the deploy, or owned by a live row (docs/what-the-product-runs.md §Guard)"
  run 1 scripts/unset_settings.sh

  step "repo: every line doc in docs/lines/ is at most 12 288 bytes (docs/lines/README.md)"
  run 1 bash -c 'over=0; for f in docs/lines/*.md; do n=$(wc -c <"$f"); if (( n > 12288 )); then echo "$f is $n bytes, over 12 288"; over=1; fi; done; (( over == 0 )) && echo "line docs within 12 288 bytes"'

  step "repo: every doc link, anchor, backticked path and cited archive tag resolves, the docs/ pages' links included"
  run 1 python3 scripts/check_links.py
  run 1 python3 scripts/check_links_test.py

  step "lab: the visit reports' pause count on synthetic lines (docs/native/evidence/reconnect-only-cases.md §5)"
  run 1 python3 lab/visit-report/pauses_test.py
  run 1 python3 lab/visit-report/jumps_test.py

  step "repo: no personal path in a tracked file"
  run 1 scripts/check_personal_paths.sh

  step "quinn: the GSO patch of the default build still applies to crates.io quinn, and a diff --git patch under target/"
  run 1 scripts/patch_crate.sh quinn --check
  run 1 bash scripts/patch_crate_test.sh

  step "quinn-proto: the patched bandwidth sample's own test, in the crates.io crate (docs/transport/evidence/bbr-bandwidth-sample.md)"
  run 1 bash -c 'd="$(mktemp -d)"; trap "rm -rf \"$d\"" EXIT; scripts/patch_crate.sh quinn-proto "$d" &&
    cd "$d/quinn-proto-0.11.19" && cargo test --locked --quiet --no-default-features --lib bw_estimation'

  step "deploy: the server's seccomp profile is Docker's pinned default plus io_uring, nothing else"
  run 1 bash deploy/seccomp-uring.sh --check

  step "deploy: the server's THIRD_PARTY_NOTICES, written again from Cargo.lock, is the one committed"
  run 1 "$PYTHON" deploy/server_notices.py --check

  step "deploy: no known vulnerability in a shipped dependency, the patched crates audited as their crates.io originals; the lab's and the build tools' reported; lab/Cargo.lock names no crate at a version Cargo.lock lacks"
  if cargo audit --version >/dev/null 2>&1; then
    run 40 "$PYTHON" scripts/dep_audit.py
  else
    skip "the dependency audit (cargo install cargo-audit --locked)"
  fi

  step "deploy: every module the web image's files name is in it"
  run 1 sh deploy/web-files_test.sh

  step "deploy: the web host listens on 443 of TLS_ADDR when set, of every address when not; WS_URL's origin joins connect-src; anything else refused"
  run 1 sh deploy/entrypoint_test.sh

  step "deploy: the one server serves the WebSocket under compose.yml, alone and with compose.host.yml; only it keeps reports; it takes its reader from nginx only where nginx alone reaches it; web on the host's network"
  if docker compose version >/dev/null 2>&1; then
    run 1 "$PYTHON" deploy/compose_test.py
  else
    skip "the compose files' resolved check (docker compose)"
  fi

  step "deploy: the kept visit reports counted by system and engine, each visit once, team visits left out"
  run 1 "$PYTHON" deploy/visit_devices_test.py

  step "scripts: README §Demo's pair starter serves the pair whole and stops with it"
  run 1 bash scripts/demo-pair_test.sh

  step "scripts: the worker start fires each ready row once, at most two running, and only from the ledger's own push"
  run 1 bash scripts/start-worker_test.sh
  run 1 "$PYTHON" scripts/start-worker-ready_test.py
  if "$PYTHON" -c "import yaml" 2>/dev/null; then
    run 1 "$PYTHON" scripts/start-worker_guard_test.py
  else
    skip "the start guard's test reads the workflow with PyYAML"
  fi

  step "scripts: CI runs the gate's lab and native parts exactly when a path they use changed"
  run 1 bash scripts/gate-parts_test.sh

  step "scripts: the demo's series, planned: the row's sets, each exact, level and Q 8 views, refusals by name"
  if "$PYTHON" -c "import numpy, xxhash" 2>/dev/null; then
    run 1 env PYTHON="$PYTHON" bash scripts/demo-series_test.sh
  else
    skip "the demo's series plan reads its sets through the ingest (PYTHON=... with ingest/requirements.txt)"
  fi

  step "client: build bundles + unit tests"
  run 1 bash client/transport/ts/build.sh
  run 1 bash -c 'cd client/transport/ts && sha256sum -c --quiet manifest.sha256 && echo "session.js rebuilt to its pin" \
    || { echo "the rebuilt dist/session.js is not its pin: commit it and sha256sum dist/session.js >manifest.sha256"; exit 1; }'
  run 1 node client/transport/ts/test/run.mjs
  run 1 bash client/transport/ts/product_test.sh
  run 1 bash client/telemetry/build.sh
  run 1 node client/telemetry/test/run.mjs
  run 1 node client/telemetry/test/session.mjs
  run 1 node client/decode/htj2k.test.mjs
  run 1 node client/decode/decoder.test.mjs
  run 1 node client/decode/wasm-glue.test.mjs
  run 1 node client/decode/xxh3.test.mjs
  run 1 node client/transport/downloader.test.mjs
  run 1 node client/transport/ask-order.test.mjs
  run 1 node client/transport/consumer.test.mjs
  run 1 node client/transport/cache.test.mjs
  run 2 node client/decode/av1.test.mjs
  run 1 python3 server/dev-server.test.py
  run 1 bash server/scripts/gen_dev_cert_test.sh
  run 1 node client/paint/voi.test.mjs
  run 1 node client/paint/paint-worker.test.mjs
  run 1 node client/view/controller.test.mjs
  run 1 node client/view/window.test.mjs
  run 1 node client/viewer/list.test.mjs
  run 1 node client/viewer/dial-link.test.mjs
  run 1 node client/viewer/pair.test.mjs
  run 1 node client/viewer/pair-source.test.mjs
  run 1 node client/viewer/fullscreen.test.mjs
  run 1 node scripts/pair-check.test.mjs
  run 1 node client/viewer/screen.test.mjs
  run 1 node client/viewer/strip.test.mjs
  run 1 node client/viewer/slider.test.mjs
  run 1 node client/viewer/touch.test.mjs
  run 1 node client/viewer/telemetry.test.mjs
  run 1 node client/viewer/viewer-names.test.mjs
  run 1 node client/viewer/one-port.test.mjs
  run 1 node client/view/depth-cut.test.mjs
  run 1 node client/view/view.test.mjs
  run 1 node client/view/view-worker.test.mjs
  run 1 node client/view/presets.test.mjs
  run 1 node client/view/clock.test.mjs
  run 1 node lab/frame-clock/measure.test.mjs
  run 1 node lab/viewer/start-summary.test.mjs

  step "client: worker-safe (no artifact reaches for window)"
  run 1 bash client/scripts/check_worker_safe.sh

  step "client: the page's HTML preloads the TS client, ahead of the transport file (docs/CLIENTS.md §Choosing the client)"
  run 1 grep -F '<link rel="preload" href="/client/transport/ts/dist/session.js" as="script" crossorigin>' client/viewer/index.html

  step "client: transport contract (every implementation)"
  run 2 node client/contract/run.mjs

  if [[ $browser -eq 1 ]]; then
    step "client: the downloader in headless Chromium, over each client — the clauses through it, and its dispatch order and per-decoder bound"
    run 12 bash client/contract/run_browser.sh
    step "client: the viewer's page check — a complete, exact, drawn page, and the downloader's cache across tabs, both views (headless Chromium)"
    run 20 bash client/viewer/run_check.sh
    step "client: a depth cut's 10-bit codes decode through WebCodecs, a group from its keyframe on, as dav1d's; a 12-bit stored form, lossless AV1, refused by name before either decoder (headless Chromium)"
    run 1 node client/decode/depth-cut.browser.mjs
    step "scripts: a view over AV1 level 5 is checked through WebCodecs: the check passes a group, fails a short frame, a wrong size, a 12-bit stored form (headless Chromium)"
    run 1 bash scripts/av1-webcodecs-check_test.sh
    step "client: a crafted link to the viewer refused where lab/ is not served (headless Chromium)"
    run 1 node client/viewer/crafted.mjs
    step "client: a dialling link whose port went stale refused by name once the transport file lands (headless Chromium)"
    run 2 node lab/page-open/stale-port.mjs
    step "client: the paint's fence settle waits for a heavy draw, the read as reference (SwiftShader)"
    run 6 node lab/paint-settle/check.mjs
    step "client: the painter at 1:1 against its CPU reference (SwiftShader, ~3 s)"
    if [[ $numpy -eq 1 ]]; then
      run 1 env PYTHON="$PYTHON" node client/paint/check.mjs --zoom1
    else
      skip "the painter check makes its frames with numpy (PYTHON=... with numpy, README.md §Prerequisites)"
    fi
  fi

  step "client: type-check (product, the lab's recorder and its tests, contract and transport-ts tests)"
  run 1 bash -c "cd client/transport/ts && npx tsc -p tsconfig.check.json && npx tsc -p ../../../client/telemetry/tsconfig.json && npx tsc -p ../../../client/telemetry/test/tsconfig.json && npx tsc -p ../../contract/tsconfig.json && echo typed"

  step "lab: lossless AV1's split and its merge, every depth, sign and k; the product's ingest refuses lossless AV1 by name"
  if [[ $numpy -eq 1 ]]; then
    run 1 "$PYTHON" lab/av1/tools/merge_test.py
    run 1 "$PYTHON" ingest/coded-frames/lossless_refused_test.py
  else
    skip "the split's merge test and the ingest's refusal need numpy (PYTHON=... with numpy, README.md §Prerequisites)"
  fi

  step "ingest: the DICOM reader — order, planes, sign, functional groups, refusals"
  if "$PYTHON" -c "import pydicom, numpy" 2>/dev/null; then
    run 1 "$PYTHON" ingest/from-dicom/from_dicom_test.py
  else
    skip "the DICOM reader's tests need pydicom and numpy (PYTHON=... with ingest/requirements.txt)"
  fi

  step "ingest: the Rust ingest against the Python one — every layout byte-identical at --jobs 1, 2 and 4"
  if [[ -f "$INGEST_BUILD/payload/libdecode.so" && -d "$INGEST_BUILD/openjph" ]] \
    && "$PYTHON" -c "import numpy, xxhash, blake3" 2>/dev/null; then
    run 1 cargo build --release --quiet -p from-parser -p pack-series
    run 2 cargo test -p from-parser --quiet
    run 1 "$PYTHON" ingest/from-parser/same_test.py
  else
    skip "the two ingests compared need ingest/tools.sh's build (INGEST_BUILD=...) and PYTHON=... with ingest/requirements.txt"
  fi

  step "ingest: a synthetic DICOM series to .sbnd, every frame out of the bundle as written"
  if [[ -f "$INGEST_BUILD/payload/libdecode.so" && -x "$INGEST_BUILD/aom-3.15.1/bin/aomenc" && -d "$INGEST_BUILD/openjph" ]] \
    && "$PYTHON" -c "import numpy, pydicom, xxhash" 2>/dev/null; then
    run 1 cargo build --release --quiet -p pack-series
    run 1 "$PYTHON" ingest/from-dicom/end_to_end_test.py "$INGEST_BUILD"
  else
    skip "DICOM to .sbnd needs ingest/tools.sh's build (INGEST_BUILD=...) and PYTHON=... with ingest/requirements.txt"
  fi

  step "ingest to page: a breast ultrasound clip, its colour form and a DBT volume through the DICOM ingest, served, every frame exact in the page and the view worker (headless Chromium)"
  data="${DATA:-$ROOT/lab/av1/data}"
  if [[ $browser -eq 1 && -f "$INGEST_BUILD/payload/libdecode.so" && -d "$INGEST_BUILD/openjph" ]] \
    && [[ -d "$data/usb_cine" && -d "$data/usb_cine_rgb" && -d "$data/dbts_a1" ]] && "$PYTHON" -c "import numpy, pydicom, xxhash" 2>/dev/null; then
    run 1 env DATA="$data" PYTHON="$PYTHON" bash scripts/stacks_end_to_end.sh
  else
    skip "the stacks end to end need the fetched usb_cine, usb_cine_rgb and dbts_a1 (OUT=\$DATA lab/av1/fetch_data.sh, docs/FIXTURES.md §Stacks end to end), ingest/tools.sh's build and the browser"
  fi

  step "ingest: optimal quality — its metadata and pairing, every frame from its keyframe, close and not exact, at G 1, 8 and 16; the product's value matrix and pair, known gaps named"
  if [[ -f "$INGEST_BUILD/payload/libdecode.so" && -x "$INGEST_BUILD/aom-3.15.1/bin/aomenc" ]] \
    && "$PYTHON" -c "import numpy, xxhash" 2>/dev/null; then
    run 1 "$PYTHON" ingest/coded-frames/lossy_test.py "$INGEST_BUILD"
    run 1 "$PYTHON" ingest/coded-frames/pair_contract_test.py "$INGEST_BUILD"
  else
    skip "optimal quality's test needs ingest/tools.sh's build (INGEST_BUILD=...) and PYTHON=... with ingest/requirements.txt"
  fi

  step "guard: no line the net check prints names the lab host; the lab host's runner and the deploy agent push nothing that does"
  run 1 python3 lab/net-client/scrub_test.py
  run 1 python3 lab/host/runner_test.py
  run 1 python3 deploy/agent_test.py

  step "deploy: the server's start, the renewal hook, the deploy command, main's images named and the host's setup; the prebuilt recipe's server stage is the Containerfile's"
  run 1 sh deploy/server_start_test.sh
  run 1 sh deploy/renew_test.sh
  run 1 sh deploy/push-image_test.sh
  run 1 sh deploy/name-main-images_test.sh
  run 1 sh deploy/deploy_test.sh
  run 1 sh deploy/host-setup_test.sh

  step "server: tests, default features"
  run 1 cargo test -p series-server --quiet -- --nocapture
  step "server: tests, telemetry feature"
  run 1 cargo test -p series-server --features telemetry --quiet -- --nocapture
  step "server: compiles without io_uring (the pool path alone)"
  run 1 cargo check -p series-server --no-default-features --all-targets --quiet
  step "carrier: the resumable upload, mutual TLS, refusals, and the PCS's script through a proxy that cuts and stalls"
  run 1 cargo test -p carrier --quiet
  step "sender: the package build from an exam tree, and the sender through the carrier and the PCS's script"
  run 1 cargo test -p sender --quiet
  step "common, ingest and tools: wire, envelope, reads from disk, series bundle, study DB, pack-series, check-fastpath and pacs-verify"
  run 1 cargo test -p fod -p frame-envelope -p from-disk -p series-bundle -p study-db -p pack-series -p check-fastpath -p pacs-verify --quiet
  step "ingest: the PACS receiver — every step, refusal and crash point (docs/adr/pacs-receiver.md)"
  run 1 cargo test -p pacs-receiver --quiet -- --nocapture
  step "tools: pack-series packs the smoke bundle again to the same bytes"
  run 1 bash -c 'd="$(mktemp -d)" && trap "rm -rf $d" EXIT && cargo run --quiet -p pack-series -- --metadata fixtures/us_cine_smoke/metadata.json \
    --frames fixtures/us_cine_smoke/frames --output "$d/x.sbnd" >/dev/null && cmp "$d/x.sbnd" fixtures/us_cine_smoke/us_cine_smoke.sbnd && echo "same bytes"'

  step "perf: counts, not clocks — the client's asks, the server's disk reads and the bytes, against scripts/perf_counts.baseline"
  if command -v strace >/dev/null; then
    run 1 node scripts/perf_counts.mjs
  else
    skip "the performance counts read the server's disk reads through strace — no strace"
  fi

  if [[ $browser -eq 1 ]]; then
    step "client: against the real server, over QUIC and the WebSocket — refusals, an ask during a fill (headless Chromium)"
    run 10 bash client/contract/run_wire.sh
  fi

  step "deploy: the web host's nginx answers as dev-server.py, and serves the page's files alone"
  if ! command -v nginx >/dev/null; then
    skip "the web host's check (deploy/check_equivalence.sh --local) — no nginx"
  else
    run 1 bash deploy/check_equivalence.sh --local
  fi

  if [[ $quick -eq 0 ]]; then
    step "client: the decoders rebuilt from their pins are the committed bytes (docker, ~3 min)"
    if [[ "${CI:-}" != true ]] && ! docker info >/dev/null 2>&1; then
      skip "the decoders' rebuild — no docker daemon answers: the committed builds were checked against their manifests alone"
    else
      run 1 bash -c 'out=client/decode/wasm/build/.rebuilt && rm -rf "$out" && OUT="$PWD/$out" bash client/decode/wasm/build/build.sh \
        && diff -r --exclude=.work "$out" '"$built"' && rm -rf "$out" && echo "rebuilt to the committed bytes"'
    fi
    step "client: absence check (default bundle carries no telemetry)"
    run 1 bash client/scripts/check_telemetry_absent.sh
    step "server: absence check (default release binary carries no Tap and no lab lever)"
    run 1 bash server/scripts/check_telemetry_absent.sh
    step "absence check (the images and the default build carry no lab code)"
    run 1 bash scripts/check_lab_absent.sh
  else
    skip "the decoders' rebuild and the three absence checks (--quick): the committed builds were checked against their manifests alone"
  fi
  [[ $browser -eq 1 ]] || skip "every browser step (--no-browser)"
fi

if part lab; then
  step "lab: the variant order and its predecessor split"
  run 1 node lab/order.test.mjs
  step "lab: the downloader-cost row counts each resume, a result without them refused"
  run 1 node lab/downloader-cost/row.test.mjs

  step "perf: each arm of the nightly's campaign, and the value a round it judges"
  run 1 node scripts/perf_campaign.test.mjs

  step "lab: the viewer's levers — a fill's time and reads, steps on demand, the sawtooth trace, Experiment 2's rule over rows, an emulated switch's wait from a frame's first ask"
  run 1 node lab/viewer/levers.test.mjs
  run 1 node lab/phone/beacon.test.mjs
  run 1 sh lab/phone/read-path_test.sh
  run 1 "$PYTHON" lab/phone/link_test.py
  run 1 "$PYTHON" lab/phone/fill_test.py
  run 1 "$PYTHON" lab/phone/viewer_cells_test.py
  run 1 "$PYTHON" lab/phone/controllers_test.py
  run 1 "$PYTHON" lab/phone/link_facts_test.py
  run 1 python3 lab/switch-client/emulated_rows_test.py
  run 1 node lab/viewer/trace.test.mjs

  step "lab: DevTools reached only as the browser named, and the decoders' bench read by its page's table"
  run 1 python3 lab/phone/devtools_test.py
  run 1 python3 lab/session-survival/switches_test.py
  run 1 python3 lab/viewer-shell/android/bench_read_test.py

  step "lab: the net check's arms by their slots, and the HTTP/3 comparison's void rules, readings and verdict"
  run 1 python3 lab/net-client/assign_test.py
  run 1 node lab/net-client/h3.test.mjs
  run 1 node lab/net-client/h3-ask.test.mjs
  run 1 python3 lab/net-client/h3_read_test.py
  step "lab: the handover cell's outcome a switch, W's from path rows and S's from nginx's logs; the fetch arm's ranged retry"
  run 1 python3 lab/session-survival/handover_test.py
  step "lab: the native gain cell's reading, one rule for the page and the Rust arms"
  run 1 python3 lab/native-gain/native_gain_test.py
  run 1 node lab/session-survival/fetch-range.test.mjs
  step "lab: the lab host's arms, its ceiling test and its HTTP/3 job"
  run 1 python3 lab/host/arms_test.py
  run 1 python3 lab/host/ceiling_test.py
  run 1 python3 lab/host/h3_test.py
  run 1 python3 lab/host/probe_page_test.py
  step "lab: the fast link's floors meet the 20 Mbit/s rows they are checked against"
  run 1 python3 lab/fast-link/floors_test.py

  step "lab: the lab host's link profile shapes the product's ports alone, and is removed by clear, its deadline and the job's end or SIGTERM"
  as=()
  [[ $(id -u) == 0 ]] || as=(sudo -n)
  if "${as[@]}" bash lab/host/egress-profile_test.sh --can-run 2>/dev/null; then
    run 1 "${as[@]}" bash lab/host/egress-profile_test.sh
  else
    skip "the link profile's namespace test (root or sudo -n, and the kernel's netem, prio and u32)"
  fi

  step "lab: the device kit's plan, bundle reader, collector, the phone's network log and its callback times"
  run 1 node lab/devices/plan.test.mjs
  run 1 python3 lab/devices/collector_test.py
  run 1 python3 lab/devices/phone_net_test.py
  run 1 python3 lab/devices/callback_times_test.py

  step "lab: the rigs' Firefox driver reads Marionette's framing; with FIREFOX_PATH, a worker starts 300 workers under it"
  run 1 env NODE_PATH="$(npm root -g)" node lab/opfs-cache/browser.test.mjs

  step "lab: the AV1 fetch refuses a lossy source its set does not mark"
  run 1 python3 lab/av1/provenance_test.py

  step "lab: the AV1 fetch writes the frame rate its source states"
  if "$PYTHON" -c "import pydicom, numpy" 2>/dev/null && command -v ffmpeg >/dev/null; then
    run 1 "$PYTHON" lab/av1/fetch_data_test.py
  else
    skip "the fetch's rate test needs pydicom, numpy (PYTHON=... with lab/av1/requirements.txt) and FFmpeg"
  fi

  step "lab: row 258's verdict rule"
  run 1 python3 lab/scripts/exec_gap_summary_test.py

  step "lab: the lab crates' tests, the server's telemetry crate and lab/'s workspace (their variants are part of the API)"
  run 1 cargo test -p server-telemetry --quiet
  run 1 bash -c 'cd lab && cargo test --locked -p window-harness -p disk-access-bench -p telemetry-bench -p container-bench -p metadata-store -p cc-classify -p noise-ingest -p http3-get --quiet'
  step "lab: the Go and h3 clients compile"
  if command -v go >/dev/null; then
    run 1 bash -c "(cd lab/other-clients/go && go build -o /dev/null .) && (cd lab/page-open/h3-host && go build -o /dev/null .)"
  else
    skip "the lab's Go clients (lab/other-clients/go, lab/page-open/h3-host) — no go"
  fi
  run 1 cargo check --locked --quiet --manifest-path lab/other-clients/h3/Cargo.toml
  step "lab: the server's lab features — the frame cache compiles, the lab levers' tests pass"
  run 1 cargo check -p series-server --features lab-frame-cache --all-targets --quiet
  run 1 cargo test -p series-server --features lab-levers --quiet
  # The image workflow's lab tag, its features read from image.yml: lab/host/arms.sh's flags parse on that server.
  run 1 cargo test -p series-server --features "$(sed -n 's/.*SERVER_FEATURES="\([^"]*\)".*/\1/p' .github/workflows/image.yml)" --quiet -- lab_lever

fi

if part native; then
  step "client: the native core's decode — every committed frame digest of the product's forms, through ingest/tools.sh's dav1d and OpenJPH, lossless AV1 refused by name — and its view module's want, store, credits and hand-over"
  if [[ -f "$INGEST_BUILD/payload/libdecode.so" ]]; then
    run 1 cargo test -p native-client --features decode --quiet -- decode:: view::
  else
    skip "the native decode needs ingest/tools.sh's build (INGEST_BUILD=...)"
  fi

  step "client: the native core over raw QUIC, against the server and a WebTransport client"
  run 1 cargo test -p native-client --quiet
  step "client: the native painter's tests, and its 1:1 cells against the browser suite's CPU reference (wgpu on Mesa lavapipe)"
  lvp="$(ls /usr/share/vulkan/icd.d/lvp_icd*.json 2>/dev/null | head -1 || true)"
  if [[ $numpy -eq 1 && -n "$lvp" ]]; then
    run 1 env VK_ICD_FILENAMES="$lvp" cargo test -p native-client --features paint --lib --quiet paint::
    run 1 env PYTHON="$PYTHON" VK_ICD_FILENAMES="$lvp" node client/paint/native.mjs --zoom1
  else
    skip "the native painter check needs numpy (PYTHON=...) and Mesa lavapipe (mesa-vulkan-drivers)"
  fi
  step "client: the native window under Xvfb with every paint thread, each paint read back from its surface against the CPU reference"
  if [[ -n "$lvp" && -f "$INGEST_BUILD/payload/libdecode.so" ]] && command -v Xvfb >/dev/null && command -v xdotool >/dev/null; then
    run 1 env VK_ICD_FILENAMES="$lvp" node client/paint/window.mjs
  else
    skip "the native window check needs Mesa lavapipe, ingest/tools.sh's build, Xvfb and xdotool"
  fi
fi

printf '\nGATE OK in %d s, parts %s' $((SECONDS - t0)) "$parts"
if [[ -s "$LOG/skipped" ]]; then
  printf '; skipped:\n'
  sed 's/^.*SKIPPED/SKIPPED/' "$LOG/skipped" | sort -u | sed 's/^/  /'
else
  printf '; nothing skipped\n'
fi
