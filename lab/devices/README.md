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

**Tested in the container** (row DEVICEKIT): `plan.test.mjs`, `collector_test.py` and `deploy/server_start_test.sh` in
the gate, each failing under its mutations; the whole loop — `deploy.sh up` over SSH to the container itself, the
image, the four arms, the collector over TLS, `dry_run.mjs` in quick mode, `fetch`, `down` — as
[`../../docs/devices.md`](../../docs/devices.md) §6 records. Not tested: a phone, the Oracle machine, its security
list, WebKit, Firefox.

## The release round

The release's view on a phone over `adb` and on this laptop's Chrome, one command each
([`docs/phone-rows/round-3-release.md`](../../docs/phone-rows/round-3-release.md) has the cells and how they are read).
`mobile HOST` is the same round with the phone on its mobile network and the sessions on a host on the internet
([`docs/phone-rows/round-3-mobile.md`](../../docs/phone-rows/round-3-mobile.md)); `telephony_registry.txt` is the
network report its tests and `fake_adb.sh` read, with a made-up operator.

| file | what |
| --- | --- |
| `release_round.sh` | `phone`, `desktop`, `mobile HOST`, `read`, and `dry phone`, `dry desktop` or `dry mobile`: one pair (mobile: one block) of each cell in headless Chromium |
| `release_round.py` | the order, the servers, the pages (`server/dev-server.py`'s host with two POSTs), the browser opened and closed around each open, `rows.jsonl` |
| `release-page.js`, `release-view.js` | the hook the viewer's lab gate loads for `?round=` (`lab/viewer/levers.js`): its page half steps and posts, its view-worker half times paints |
| `wipe.html` | empties the page's OPFS storage between opens |
| `release_read.py` | per cell: medians, paired differences, ratios, intervals, the rule's verdict |
| `fake_adb.sh`, `headless_chrome.sh` | the dry run's phone and browser |

A WebSocket cannot pin the development certificate. On the laptop Chrome is told its key; on the phone the round opens
`https://` on the server once and answers the warning over Chrome's DevTools port, as *Advanced → Proceed* would, and
Chrome remembers it for that host. Where that fails the round says so and leaves the WebSocket's cell out.

## The tour

One command makes the phone's Chrome walk the viewer by itself, over the same Wi-Fi, for the phone's own screen recorder: a tool to
run, never merged into the product. It shows only what the viewer does: no step sped up, no number drawn; every time on the screen is the
one its open measured.

```text
lab/devices/tour.sh phone [--parts 1,2]   prints the firewall line, then: start the recorder, Enter; ten seconds; the walk
lab/devices/tour.sh desktop               the same in this host's Chrome, to rehearse
lab/devices/tour.sh dry                   headless Chromium at 412 × 915 CSS px; a screenshot a card and a part in target/tour-dry/shots
```

It needs `demo-series/` with `dbts_b1` (exact, level, Q 8 G 1) and `uscine_crc1-q8-g8`, from `scripts/demo-series.sh demo-series dbts_b1
uscine_crc1`, and `dbts_b1-q24-g16`, from `lab/devices/feel/series.sh` (which also runs the first); a missing one is refused by name
before anything starts. One `series-server --root` serves every series (`scripts/series-root.sh`), one page host the walk and the viewer
on one origin. A host without podman gives the dry run its own browser: `CHROME=path/to/a-headless-chrome-wrapper`.

| part | its name on the screen | series | what the walk does |
| --- | --- | --- | --- |
| 1 | light view | `dbts_b1-q24-g16` | from the first picture, to the last slice and back at 9.4 a second |
| 2 | fine view | `dbts_b1-q8-g1` | the same to the end, back to the middle slice, *Lossless* pressed, two seconds, a step away and back: the slice stays *Lossless* |
| 3 | preview first | `dbts_b1-q8-g1`, `?delivery=level` | 20 slices at 9.4 a second |
| 4 | lossless only | `dbts_b1-q8-g1`, `?delivery=exact` | the same |
| 5 | ultrasound clip | `uscine_crc1-q8-g8` | cine, three loops |

The name is the same on the line, the card and the last table; the card's words name no codec setting, which stands once, small, under them.

No scroll at 25 a second: a warm phone freezes there ([`../../docs/phone-rows/view-feel.md`](../../docs/phone-rows/view-feel.md) §5).

| file | what |
| --- | --- |
| `tour.sh` | builds, serves, checks the phone, prints what the reader does, then `tour.py` |
| `tour.py` | the parts and their cards' words, the series' sizes, the servers, the browser opened once, each part's result printed |
| `tour.html`, `tour.js` | the walk, in one tab: a card for 2.5 s while the site's storage is emptied, then the viewer in a frame under one thin line |
| `tour-page.js` | the hook the viewer's lab gate loads for `?tour=` (`lab/viewer/levers.js`): the part's moves, and what its open measured |
| `tour_film.sh` | `tour.sh phone` with no Enter to press: the walk starts when `dumpsys media_projection` shows the recorder (`RECORDER`, Samsung's by default), Chrome closes when it stops; a timeline with the battery's temperature |
| `film_sheets.sh` | a recording as one frame every 2 s and contact sheets of 2 × 10 (GStreamer, Pillow), to check a film without watching it |
| `strip_cache_check.sh` | the strip on the phone by injected swipes, then Chrome closed and the page opened again: six screenshots and their sheet (a 1080 × 2340 screen's pixels) |
| `narrow_mockup.sh` | a page at 360 CSS px as served and with a CSS change, side by side, in Playwright's container |

```text
lab/devices/tour_film.sh [--parts 1,2]          then start the recorder; the walk's log and timeline in the temporary directory it prints
lab/devices/film_sheets.sh VIDEO OUTDIR [RATE]  RATE in frames a second, 1/2 by default
lab/devices/strip_cache_check.sh OUTDIR [URL]   the viewer at URL over adb reverse; unlock the phone and leave it be for a minute
lab/devices/narrow_mockup.sh URL CSS OUTDIR     a.png as served, b.png with CSS, ab.png side by side
```

None of the four is in the gate. `tour_film.sh` and `strip_cache_check.sh` ran on the phone on 2026-12-04 in a first form that took
its paths from the session, the check's two swipes then in the other order (the first, upward, left the page at slice 1); `film_sheets.sh` and `narrow_mockup.sh` ran here on 2026-12-05 as committed, on that day's film and on a local
page. That day's runs: [`../../docs/phone-rows/raw/tour-2026-12-04/`](../../docs/phone-rows/raw/tour-2026-12-04/README.md).

**A cable pulled during a run** (2026-12-04, the viewer served to the phone over `adb reverse`, not a tour): asked whether the phone
recovered, the owner answered "3. no recover, but maybe it was me."; the session that ran it found "The cable wasn't the problem. After you
plugged it back in, the demo found the phone again by itself. It was then started with one of my older commands and stopped 10 seconds
later, so the phone had nothing to connect to." With adb's server stopped on purpose (`adb kill-server`) the host found the phone again by
itself; the real cable was not pulled again.

**What the line says.** *First picture*: frame 0's paint as drawn, ms from that open's navigation (`release-view.js`, as the release
round reads it). Nothing on the screen says how long the whole series took or how much has arrived: the viewer downloads by where the reader
is, so both follow the walk's moves. The terminal and `results.json` keep them: the time every entry of the delivered series was received
over the wire (a level series sends each frame as two), polled every 50 ms, or the bytes received by the part's end, 3 s after its last move.
The cards' sizes are the series' files.

**Not the product's page as served.** The walk frames the viewer, which the product's policy forbids (`frame-ancestors 'none'`); the
tour's host alone allows its own origin. Full screen is asked over Chrome's DevTools port as a tap would ask it, of the
walk's own tab, again for up to ten tries: on a Galaxy S23 the port opened after the page's hello and the one ask was lost. Chrome's own notice
then covers the foot of the screen for about 9 s. A phone that still refuses leaves Chrome's bar on screen and the walk goes on. The tour's branch carries `claude/release-next`, so a slice asked lossless stays so.

**What the dry run cannot see on a phone**: the touch screen's page (its Chromium has a fine pointer, so it draws the desktop's bar); the recorder's own bar and countdown, the screen's sleep (the walk holds a wake lock and the kit
sets *stay awake* while charging), a notification over the line (Do Not Disturb), and the phone's heat. No certificate warning: the sessions are WebTransport, pinned by the development certificate's hash.

## The finger check

Real touches on the phone's viewer, then the owner's hand, each gesture recorded: a tool to run, never merged into the product. It opens
`dbts_b1-q8-g1` (`scripts/demo-series.sh demo-series dbts_b1`) at `?finger=`, whose hook (`finger-page.js`) keeps every slice asked and
painted in the view worker (`release-view.js`, the release round's) and, each refresh, the status line's slice beside the one painted.

```text
lab/devices/finger.sh phone            the firewall line, then Enter; the first half alone; then one instruction at a time for your hand
lab/devices/finger.sh phone --no-hand  the first half only
lab/devices/finger.sh dry              the first half in headless Chromium at 412 × 915 CSS px, touch on; SERIES=dir --id ID for another series
```

**The first half** sends real touch events over the phone's DevTools port (`Input.dispatchTouchEvent`), each with its outcome written
before it runs: a slow drag, a quick one, past the last and the first slice, a zigzag, a pinch, a second finger landing during a drag, the
window/level button, a *Lossless* slice left and come back to. **The second half** prints one instruction at a time; Enter, do it, Enter.
Before each instruction the script sets the slice it starts from (`finger.go`, a step to it), and says which, so every instruction can be
done as written. Then the questions only a hand can answer, typed into the terminal.

**A gesture's record** (`target/finger-<device>/rows.jsonl`, a row a gesture): the touches and their times; every ask and every paint,
ms from the gesture's start on the view worker's clock (`asks` as `[slice, at]`, `paints` as `[slice, begun, drawn]`), so a later read can
judge again; the slices asked, in order, and any the gesture itself passed over; the slices asked and never painted (a decoder behind the
hand: today's design, counted, not judged). **An ask is shown** when a paint of its slice begins while it is still the newest ask; one
overtaken first was passed, not waiting, and a paint of that slice on a later pass is not its wait. Per gesture: how many asks were shown
of how many, the median and longest wait from a shown ask to its paint, and the longest the picture stood still while the screen was behind
the hand (the newest ask not yet painted, and no paint landing; a finger resting with nothing asked is not counted). Then the refreshes where the line named another slice than the one painted, and the
two at rest; the slice the hand reached (touch.js's rule, 8 CSS px a slice) against the one shown; page errors; the page's JavaScript heap at
its start and end. `summary.json`: the phone's battery temperature and **the viewer's own renderer** at the start and the end: its process
id, from the browser's trace of the tab's frames (`TracingStartedInBrowser`), and that one process's PSS and RSS from `dumpsys meminfo PID`,
read once. Each line ends *as designed*, *not as designed* (with why) or, for the hand, *only you can say*. Rows are stripped of any
address before they are kept.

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
