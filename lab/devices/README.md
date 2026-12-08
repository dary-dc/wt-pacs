# The device kit (row DEVICEKIT)

What a device evening needs, so it is setup-free: [`../../docs/devices.md`](../../docs/devices.md) is the plan and
owns every reading; [`evening.md`](evening.md) is the owner's checklist, taps in order.

```text
local machine ──deploy.sh up──▶ Oracle machine
                                 ├─ collector.py, TCP $COLLECT_PORT (8443), the certificate of PUBLIC_NAME
                                 │    /?t=TOKEN → the runner page · /kit.json · /bundles/*.sbnd · POST /collect
                                 └─ wt-pacs-server ×4, D2's arms (arms.json), UDP 4435 4436 4438 4439
phone ── https://PUBLIC_NAME:8443/?t=TOKEN ── the runner page, D0 → D1 → D2, rows in IndexedDB, posted each round
```

| file | what |
| --- | --- |
| `index.html`, `runner.js` | the runner page: link class and mode taps, D0–D2, every row kept in IndexedDB as it lands, posted after every round, a save button |
| `plan.mjs` | the arms, the Williams schedule (`../order.mjs`), quick and full mode, the paired reading shown on the phone |
| `caps.js` | D0: WebTransport and a dial to each arm, isolation, SIMD128, nested module workers, the client's WebCodecs probe per layout, `measureUserAgentSpecificMemory`, the device line, the clock's step |
| `hwdecode.js`, `hwdecode-worker.js`, `hw-units.json` | D0's hardware-decode probe (below): each AV1 form under each `hardwareAcceleration`, every outcome recorded, each cell in a worker |
| `make_hw_units.py` | the probe's units, from ingest's encoder, checked by native dav1d |
| `decode-worker.js` | D1: one arm decodes a set's frames already in memory, each frame timed and checked against the store's XXH3-64 |
| `visit.js` | D2: a fill with an ask for its last frame at half (row 180's shape), then a fresh ask-only session (row 181's), decoding off |
| `sbnd.js` | a bundle read whole in the page |
| `collector.py` | the host: the page and the client's code, the bundles, each arm's transport file and printed settings, the rows; all behind `DEVICES_TOKEN` |
| `arms.json` | D2's four arms: name, UDP port, the server's flags |
| `deploy.sh` | `up`, `fetch DIR`, `down` on the Oracle machine, from the local machine |
| `make_bundles.sh` | each set as `SET.htj2k.sbnd` and `SET.av1.sbnd` through `lab/av1/tools/ingest_coded.py` |
| `dry_run.mjs` | the page through a deployed kit in headless Chromium, quick mode: exits 0 when every visit is exact |

**Quick and full.** Quick is 3 rounds of D1 on `dbt10_ea1141` alone (the largest frames, all three decoders) and
D2's `shared`, `asksfirst` and `iw38400`; the reading prints on the phone as soon as each run ends, marked
provisional. Full is 10 rounds, D1's three sets and D2's four arms (`iw12000` is today's default again: an A/A pair
for the spread). A reading is the median of in-round ratios against the reference arm with their range and n; a pair
either of whose visits is not exact, or failed, is void and dropped (*strict*); the rows keep everything for the
round-paired reading ([`../../docs/av1/queue.md`](../../docs/av1/queue.md) §Protocol).

**Exactness.** D1 checks every decoded frame against the bundle's digests, which ingest took from the encoder's
input. D2 decodes nothing while timed: before its rounds it decodes the whole bundle as fetched and stops unless
every frame is exact, then compares every frame a visit receives with the bundle's bytes. `?mutate` flips a sample
in every D1 frame, so every D1 visit must read not exact.

**Certificates.** The page needs a certificate the phone trusts: `TLS_DIR`'s, for `PUBLIC_NAME`. The arms mint
their own and pin it by hash, unless `SUPPLY_CERT=1` hands them the same certificate; then `deploy.sh` writes the
arm's transport file with no hash, as the server writes none beside a supplied certificate (*corrected 2026-10-19*:
the server wrote it until then), and the client dials unpinned (`client/transport/ts/session.ts`). D0 says which a browser needs.
The WASM session (`client/transport/wasm`) always pins; the kit uses the default TypeScript one.

**Nothing identifying is committed** ([`../../docs/devices.md`](../../docs/devices.md) §4): the host, the name, the
token and the certificate come from the environment; `deploy.sh fetch` replaces the host's names in the rows and
fails if one is left.

**The token's cookie** is named by the collector's port (a browser keys cookies by host alone, and the phone reaches every
cell's collector as `127.0.0.1`), `SameSite=Lax` (a page opened by `am start` is a cross-site navigation, which `Strict` refuses)
and lasts a day (a force-stop drops a session cookie). A post from another site still carries no cookie, so rows still need the
token. `collector_cookie.test.mjs` shows all four in Chromium; on the phone's Chrome it is *theory* until a sitting runs it. Chromium
writes its cookies to disk on a delay (*theory*; the delay not read here): let a minute pass after the runner page before the
first force-stop.

**Tested in the container** (row DEVICEKIT): `plan.test.mjs`, `collector_test.py` and `deploy/server_start_test.sh` in
the gate, each failing under its mutations; the whole loop — `deploy.sh up` over SSH to the container itself, the
image, the four arms, the collector over TLS, `dry_run.mjs` in quick mode, `fetch`, `down` — as
[`../../docs/devices.md`](../../docs/devices.md) §6 records. Not tested: a phone, the Oracle machine, its security
list, WebKit, Firefox.

## The hardware-decode probe

D0 runs it after the client's own WebCodecs probe; [`../../docs/decode/hardware.md`](../../docs/decode/hardware.md) §17
is its plan. Exploratory: it decides nothing on its own.

**Units** (`hw-units.json`, from `make_hw_units.py`): one lossless temporal unit per form, libaom as the ingest codes
it, decoded back by native dav1d before it is written, with its planes' XXH3-64 taken from the encoder's input.
`g8` and `g10` are 4:0:0, as the product codes grey; `g8f` and `g10f` 4:2:0 with mid-grey chroma at full range, the
form hardware takes; each at 16 × 16 and 256 × 256, since a device codec has a minimum size. `ramp10` is 256 × 256,
4:2:0, every 10-bit level in raster order, 64 samples each.

**Cells**: each unit under `no-preference`, `prefer-hardware` and `prefer-software`, configured with the client's
codec string for it (`codecString`, `client/decode/av1-payload.js`). Per cell: `isConfigSupported`'s answer;
`configure`'s outcome; four key decodes, each a frame and its ms, or the error's name and message, or a timeout;
the decoder's state after; the first frame's `format`, coded size and `colorSpace`; `copyTo` with no format and
with each of the 23 formats the spec lists, each its layout and, per plane, the samples' XXH3-64 (the frame check's
own, `client/decode/xxh3.js`) against the source's, the count of samples that differ and the largest step, or the
exception; then the two paint paths, WebGL2 `texImage2D(VideoFrame)` into `RGBA16F` and `RGBA32F` read back as
floats, and WebGPU `importExternalTexture` read by a compute pass into an `f32` buffer: the distinct red values
(more than 256 means more than 8 bits reached the shader) and how many equal the source's luma in its own steps.
Media Capabilities' `powerEfficient` per codec string sits beside them, the engine's own hint of a hardware path.

**Nothing blocks the run.** Each cell runs in a worker of its own; a task that does not answer in 10 s ends the
worker, is recorded as `hung`, and a fresh worker decodes again for the next task. Headless Chromium 141 needs it:
`copyTo({format: "I420P10"})` of a 10-bit software frame never returns and holds the thread that called it.

**On the phone**, D0 is one press (`?run=D0` presses it). The page cannot see which decoder ran: read it by hand
from `chrome://media-internals` (the player's `kVideoDecoderName`) and `chrome://gpu` (*Video Acceleration
Information*), and keep both beside the report.

**The test** drives D0 through `collector.py` in headless Chromium, software paths only (`CHROME_PATH` the binary,
`WAIT_S` the wait for each run's D0 row, 600 for the whole set; `BASE_ONLY=1` the unmutated run alone):

```bash
CHROME_PATH=/path/to/chrome WAIT_S=600 node lab/devices/hwdecode.test.mjs --out target/hw-probe-headless.json
```

It checks every cell's outcome is recorded and each `?mutate=` turns its check: `plane` (a byte of each copy
flipped: every judged copy inexact), `expected` (wrong digests: the source check fails), `codec` (an invalid
string: no frame, each cell says why), `unit` (half the unit overwritten: no frame exact), `hang` (`copyTo` to
`I420P10` spins forever: recorded as `hung`, a fresh worker decodes again, the later formats keep their outcomes),
`paint` (read back at 8 bits: a path that kept more than 256 levels keeps 256 or fewer; SKIP where none did).

**Tested** 2026-11-14 in headless Chromium 153 (Chrome for Testing 153.0.8010.12; 141 was not in the container),
SwiftShader for WebGL2 and WebGPU, software paths only, no device: every claim PASS, `paint` SKIP, in 3.5 min on
the container's CPUs; each claim also failed once with the code it checks broken. What the run read:

* `no-preference` and `prefer-software`: supported, four frames per cell, `I420` or `I420P10`; the frame's own
  copy exact in every judged plane (luma of all 18 cells, chroma of the 4:2:0 ones); 4:0:0 decodes to a 4:2:0
  format with its chroma not judged.
* `prefer-hardware`: `isConfigSupported` false for every unit, `configure` accepted, then `OperationError`
  ("Unsupported configuration") and the decoder closed.
* `copyTo` with a format: every YUV and `NV12` target refused (`NotSupportedError`; `I420P10` "doesn't support
  explicit copy to non-RGB format", not a hang as in 141; the `…AP12` names a `TypeError`, not in this enum);
  `RGBA`, `RGBX`, `BGRA`, `BGRX` given, none equal to the source's luma.
* Paint: WebGL2 into `RGBA16F` and `RGBA32F` at most 256 levels, `ramp10` 256 of 1024; WebGPU's
  `importExternalTexture` on SwiftShader's fallback adapter "Instance dropped in popErrorScope" in every cell.
* Media Capabilities: supported and smooth, `powerEfficient` false, for every unit.

Not tested: any phone, any hardware decoder, Chromium 141 itself, Firefox, WebKit.

Remake the units only when the encoder changes (`ingest/tools.sh`'s build and its Python):

```bash
python3 lab/devices/make_hw_units.py ingest/.build
```


### Asks from HW10-ROUTES, for the device session (not built)

From `claude/hw10-routes:docs/decode/hardware-10bit.md` §9, the cells its top routes need; the code is the device
session's to change, or not:

* **The phone's codec list** (route 1, native MediaCodec): every AV1 decoder `MediaCodecList` reports, with
  `isHardwareAccelerated()`, its AV1 profile levels and its `colorFormats`, and whether `COLOR_FormatYUVP010` is
  among them. A page cannot read it; the device session picks the means (a small app or a shell).
* **`g10f` under `prefer-hardware`** on the phone and on a desktop GPU: predicted `format` null and `copyTo()`
  "Operation is not supported when format is null." on desktop, `BGRX` on the phone; the decoder's name from
  `chrome://media-internals` beside it.
* **`ramp10` on both paint paths**: predicted at most 256 levels on WebGL2 too, now from source (§6 there), not
  unknown.
* **Chromium 141's `copyTo({format: "I420P10"})`**: by 141's source the call throws, falls through into the RGB
  converter and reaches a fatal `NOTREACHED()`, which crashes the renderer (§3 there; not reproduced: 141 is not in
  the container). If so it is not a hang, a worker cannot contain it, and the harness should record a page crash
  as that cell's outcome and run it last.

## The hardware cost probe

[`../../docs/decode/hardware.md`](../../docs/decode/hardware.md) §22 is its protocol, pre-registered; this is the tool. It
asks what one frame through the phone's hardware decoder costs, split into what is paid once a frame and what grows with its
pixels, against software on the same phone, interleaved.

| file | what |
| --- | --- |
| `make_cost_units.py` | the units: the DBT view's 10-bit 4:2:0 form at six sizes (256 × 256 to 2560 × 3328), two key frames each, with dav1d's luma digests; writes `hw-cost-units.json`, not committed |
| `hwcost.html`, `hwcost.js` | the page: each run a fresh decoder, one frame in flight, `output` timed apart from the one use that follows it (`native` copy, `RGBA` copy or WebGL2 draw into one texture a size, made and drawn once before any timed decode); rows posted to the kit's host after every round |
| `hwcost.mjs` | the order (A B B A a size, the arm going first alternating by round), the line a + b × megapixels and its range over rounds, the pairing within a round, each arm's frame formats |
| `hwcost.test.mjs` | the order and the fit on known inputs; the page in headless Chromium through `collector.py`, software only, and four mutants, each an arm (`prefer-software~fixed`, `~pixels`, `~use`, `~plane`) interleaved with the arm it mutates |

The page runs at `/lab/devices/hwcost.html?rounds=8` once `/?t=TOKEN` has set the host's cookie; on a phone over USB,
`adb reverse` makes it `http://localhost:PORT`, a secure context with no certificate. The commands are §22.3's.

## The DBT view through the hardware decoder

[`../../docs/decode/hardware.md`](../../docs/decode/hardware.md) §23 is its protocol, pre-registered; this is the tool. It
asks whether `dbts_b1`'s view, coded as a phone's AV1 hardware takes it, decodes there, how fast a slice alone and how many
slices a second, and how many levels our window keeps from a half-float draw, against software on the same phone, interleaved.

| file | what |
| --- | --- |
| `make_dbt_units.py` | the units: `dbts_b1`'s view as 10-bit 4:2:0 with neutral chroma (Q 8, G 1), whole (2560 × 3328) and as a centre 1920 × 1080, each slice with dav1d's luma digest, and one depth slice's exact samples and view luma; writes `hw-dbt-units.json` and `.bin`, not committed |
| `hwdbt.html`, `hwdbt.js` | the page: latency runs (one slice in flight, `output` then a WebGL2 `texImage2D` into `RGBA16F` timed, the depth slice read back through the painter's window table), fill runs (all slices queued on one or three decoders); rows posted after every round |
| `hwdbt.mjs` | the order (every size and kind a round, A B B A, the arm going first alternating), the summary, the pairing within a round, the |Δ| bins |
| `hwdbt_log.py` | the device log's AV1 decoder names, attributed to runs by the phone's own clock |
| `hwdbt.test.mjs` | the order and arithmetic on known inputs; the page in headless Chromium through `collector.py`, software only, and two mutants as interleaved arms (`prefer-software~fixed`, `~grey`) |
