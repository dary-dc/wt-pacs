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
| `hwclip.sh`, `hwclip.py`, `hwclip.html`, `hwclip.js`, `hwclip-worker.js` | the clip probe (below): a whole clip under each acceleration, exactness, the paced run, the device log |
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

**On the phone over adb** (the clip probe, `lab/element/phone.sh`, `gpu_depth.sh`): every step of those scripts reads
`/dev/null`, so an Enter typed or piped for a prompt reaches the prompt (`adb shell` reads its stdin); the host closes only the
tabs on its own origin; after each `am start` it brings the page it opened to the front and closes any other tab of its own,
such as a killed run's page Chrome restores after a force-stop (`prompts_test.sh`, `hwclip_test.py`).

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

## The clip probe

Protocol A of `docs/design/us-element.md` §5 (on `claude/us-element`): does `prefer-hardware` decode a whole ultrasound clip,
exact, at its rate. Each clip comes in two forms, **L** (lossless) and **V** (Q 8 G 8), both 8-bit 4:2:0 with mid-grey chroma at
full range (`ingest_coded.py --grey8 420`, with `--lossy 8 8` for V).

```bash
BUILD=ingest/.build DATA=target/data lab/devices/hwclip.sh dry                  # headless Chromium, software only: about 5 min
BUILD=ingest/.build DATA=target/data lab/devices/hwclip.sh phone uscine_crc1 uscine_crc2 uscine_crc3
```

It needs ingest/tools.sh's tools (cmake, ninja, meson, nasm, a C++ compiler), Python with `numpy`, `pydicom` and `xxhash`
(`ingest/requirements.txt`), and Node. `hwclip.sh` builds the coders if `BUILD` has none, fetches the clips (`lab/av1/fetch_data.py`), writes the forms, then runs
`hwclip.py`: it serves the page on `127.0.0.1:8791` (on the phone through `adb reverse`, opened in Chrome by `am start`), keeps
`adb logcat -v epoch` for the whole run, reads the battery's temperature at each round's start, and writes every row the page posts
to `OUT/<step>/rows.jsonl`; `hwclip.py read` gives the verdict by §5's rules (`summary.json`).

**A round** is four runs, `prefer-hardware`, `prefer-software`, `prefer-software`, `prefer-hardware`, each in a fresh worker
with fresh decoders: the exactness pass (every frame decoded in order and waited for; its `format`, the ms from `decode()` to its
output, its luma, R where the engine gave RGB, and its chroma's largest step from 128), then the paced run (the clip three
times, frame *k* fed at *k*/32 s from a timer; each feed and output in ms after its slot). **L** judges each frame against
the source's samples; **V** judges a frame against the same frame of the round's first software run, only where that run's
chroma is all 128.

**Before the rounds count**, two controls on the first clip. `?readback=rgba` reads every frame as RGBA, the path a phone's hardware
frames are predicted to take: every software L frame must read exact, so a hardware RGB frame is judged only through a conversion
shown to read R = Y. The forms write BT.709 beside full range for this (`docs/av1/payload-format.md` §8-bit grey as 4:2:0). Then
`?mutate=plane` (one sample of every judged frame flipped: frames judged on both arms, every one not exact). Each frame records
the format it was read back in. A frame off by the limited-range expansion everywhere, R within 0.6 of (Y − 16) × 255 / 219 clamped (Chromium 158 rounds a
few x.5 values down), is counted apart and
read as *read as limited range*, not *not exact*; a frame missing or not read back, on either arm of a counted round, makes the
verdict *incomplete*. The dry run also checks `?mutate=chroma` (every chroma read one off: no V frame judged, V unresolved), a run with `no-preference`
standing in for the hardware arm (every frame of both forms judged and exact, V's chroma neutral in every frame, V's reference a
software run, no frame missing or fed late, the paced runs' key marks as the exactness pass's), and one run as the phone's (the hardware arm recorded, whatever it gave).

**Cell C** (`hwclip.sh copies CLIP...`, `docs/design/us-element.md` §5.1): the neighbour drawn two ways in a worker's WebGL2 canvas,
`copy` (`copyTo`, the luma packed, `texSubImage2D` into `R8`: our painter's path) and `frame` (`texImage2D` of the `VideoFrame`). A
check pass on L reads every drawn frame back (`readPixels`, R against the source); then 90 s cines on V, order copy, frame, frame,
copy, 3 rounds, no readback, each run a page in a fresh browser (the host closes its own tabs, never the owner's, and stops Chrome between runs, so no run
starts on memory another left; `seq` on every row is its place in the order): each frame's late flag, the draw call's ms on the worker's thread and the bytes copied in JS. The host
reads each Chrome thread's CPU ticks (`/proc/<pid>/task/*/stat`) from a run's start to its end, its worker still alive, the Chrome
processes' PSS each second (`dumpsys meminfo` on the phone, `smaps_rollup` headless), and the PSS again after the worker is gone and a
collection is forced (`collect.mjs`, the DevTools protocol, `adb forward` on the phone); `hwclip.py copies OUT` gives `copies.json`.
Its controls: `?mutate=plane` and `?mutate=draw` (nothing uploaded) must read every check frame not exact on both draws.

**What the page cannot see**, the host reads: the decoder's name from the device log, attributed to a run by its wall-clock
span (the page's `Date.now()` and logcat read one clock on the phone; a run that names none is not hardware); the battery's
temperature. `hwclip_test.py`, in the gate, holds the reading to the protocol on made-up rows.

**Tested** 2026-12-06 in headless Chromium 158 (Playwright's build in the container, 4 cores), software only, no device, on
`uscine_crc1`–`3` (552 × 421, 21, 25 and 28 frames): `hwclip.sh dry` green, its rows in
[`rows/hwclip-dry-2026-12-06/`](rows/hwclip-dry-2026-12-06/). `prefer-hardware` gave `OperationError` ("Unsupported configuration")
in every run, as the hardware probe read on 11-14; with `no-preference` in its place every frame of both forms was exact (296 L and
296 V frames judged on that arm), V's chroma 128 in every software frame (none left out), `fullRange` true, no frame late in the
paced runs. Each claim failed once with the code it checks broken: five page mutants, eight of the reading's (`hwclip_test.py`).
Not tested: a phone, a hardware decoder, the device log's lines (made-up in the test), `adb`, an RGB frame's luma (software gives
`I420`).
*Rerun 2026-12-06 after the review's fixes* (the same container and clips): `hwclip.sh dry` green with the two controls, rows in
[`rows/hwclip-dry-2026-12-06-fix/`](rows/hwclip-dry-2026-12-06-fix/). The `readback=rgba` control read 42 of 42 software L frames
exact as RGBA (an RGB frame's luma, forced on software frames); the same forms coded without the colour description read 0 of 42,
all 42 off by the range expansion (`no-description/`). Mutants: `mutants.txt` there, every one killed.

