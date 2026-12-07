# qg-modality

The view's quantizer and group length by modality, measured as `docs/queue/QG-MODALITY-SURVEY.md` §5 registered them
(on `claude/work-ledger`, with its §Coordinator review's three changes). Nothing in the product changes here. The
results and the rule applied are [`rows/summary.md`](rows/summary.md); the row's verdict is its status file,
`docs/queue/QG-MODALITY-MEASURE.md` on `claude/work-ledger`.

```bash
BUILD=lab/.av1-build lab/av1/tools/tools.sh dav1d               # libaom 3.15.1, dav1d 1.5.4, OpenJPH; needs meson, ninja
(cd lab/av1 && python3 fetch_data.py data.json ../.av1-work/data dbts_a1 dbts_b1 dbts_c1 uscine_crc1 uscine_crc2 uscine_crc3 ustrus_1)
git worktree add ../us-element origin/claude/us-element          # its ingest codes the 4:2:0 form (--grey8 420)
D=lab/.av1-work/data
python3 lab/av1/qg-modality/coded.py lab/.av1-build ../us-element lab/.av1-work/qg coded-us.jsonl \
  $D/uscine_crc1 $D/uscine_crc2 $D/uscine_crc3 $D/ustrus_1 --cells 8:8,12:8,16:8,24:8,12:16 --layouts 400,420
python3 lab/av1/qg-modality/coded.py lab/.av1-build ../us-element lab/.av1-work/qg coded-dbt.jsonl \
  $D/dbts_a1 $D/dbts_c1 $D/dbts_b1 --cells 8:1,10:1,12:1,12:8,16:8,24:16
python3 lab/av1/qg-modality/streams.py lab/.av1-build lab/.av1-work/qg lab/.av1-work/qg/streams coded-*.jsonl
NODE_PATH=$(npm root -g) node lab/av1/qg-modality/decode.mjs --out decode.jsonl --rounds 8
NODE_PATH=$(npm root -g) node lab/av1/qg-modality/element.mjs --out element.jsonl --rounds 8
cargo build --release -p series-server -p pack-series && (cd lab && cargo build --release -p window-harness)
python3 lab/av1/qg-modality/network.py lab/.av1-work/qg network.jsonl coded-*.jsonl --rounds 8
python3 lab/av1/qg-modality/summary.py lab/av1/qg-modality/rows > lab/av1/qg-modality/rows/summary.md
```

## Coded

`coded.py` codes each (set, Q, G, layout) with `lab/av1/tools/ingest_coded.py --lossy Q G` — the product's ingest:
libaom at `cpu-used` 6, one quantizer, lag 0, 12-bit sources as their 10-bit depth cut — joins the units into one
stream and decodes it with native dav1d. Each frame is measured against its source at the stored depth (a cut frame's
code c stands for c · 4):

* `mse`, `ssim` over the frame; `mse_tissue`, `ssim_tissue` over the samples not 0 as stored;
* `err_noise_band`, the error's RMS in σ's own band (`lab/av1/metrics/quality.py`'s `noise_band`) over the samples the
  first header window shows inside 0 … 255, which `series` rows' `sigma` (the same estimator, same samples) divides;
* `display_max`, `display_ge1`: the largest move of a displayed level at that window, and the share of samples moved.

A `series` row also holds `rho_finest`, the correlation of neighbouring frames' finest diagonal Haar band
(`lab/av1/profiles/noise.py`) over blocks inside the window: rule 2's gate. An `exact` row is the HTJ2K series' bytes.
`delta` is the AC quantizer step in source units, from libaom 3.15.1's tables.

## Timed

One cloud host, 4 cores, headless Chromium (Playwright's), software decode, nothing else running.

* `decode.mjs`: each stream in a fresh worker, a decoder opened off the clock, every unit in order with one in flight
  (ms from handed in to the frame copied out), then on a fresh decoder the jump: the middle group's key frame to its
  middle frame. dav1d-WASM (the product's build) and WebCodecs (`prefer-software`). Every frame is hashed against native
  dav1d's; `--mutate hash` must fail one frame a stream.
* `element.mjs`: element-step's cell S (`claude/us-element:docs/video-containers/evidence/element-step.md` §1) on the
  4:2:0 streams as 32 frames/s fragmented MP4, every frame forward, back and 64 at random, both seek rules. A real
  clip carries no number, so the frame shown is the callback's `mediaTime`.

Each round: a fresh browser, the sets in a Williams row, a set's cells with its base a second time (the A/A).

## Network

`network.py`: each 4:0:0 cell packed as its own series and filled cold by `cold_fill` (the native WebTransport client,
every frame byte-checked against the bundle), from the dial to the last frame; a fresh `series-server` a visit, behind
`lab/scripts/link_impair.py` at `lab/links/forms.json`'s `lte` form (`claude/cell-profiles` at `5004e821a`), or
unshaped (loopback). Server on core 0, relay on core 3, client on 1–2. A visit whose relay reports `VOID` is dropped.
