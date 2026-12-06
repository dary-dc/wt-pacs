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
| `round_plan.mjs` | the round's plan for `round.py`: `roundOrder()`'s loads on their pages, the four series' servers; `--dial` required; `--quick` for the dry run |
| `raw_rows.py` | the round's raw files for the public repository: only what a cell reads, the laptop and the phone stripped, refused if a MAC or an SSID is left (`docs/devices.md` §4) |
| `devtools.mjs` | before load 1, over Chrome's DevTools port: the browser cache cleared, the round's tabs closed, the first round page's scripts checked against the tree (below) |
| `resources.sh` | one phone snapshot over `adb` at the start and after each load (memory, PSI, swap and fault counters, thermal, each Chrome process's RSS and swap, the top 8 by RSS), beside `round.py`: `resources.sh OUT/round.jsonl OUT/resources.jsonl` |
| `round-view.js` | the view's own thread timed on that thread, either view: each paint's `ms` and the gaps of 50 ms or more between a 16 ms timer's ticks, read per phase (`?thread=1`) |
| `desktop_adb.sh` | `adb` for cell D: `round.py`'s start, stop and pid calls served by the laptop's own Chrome, a fresh profile at each start (`ADB=lab/devices/desktop_adb.sh`) |
| `round_read.py`, `round_size.py` | round 2's read, each measure's interval against its smallest difference that matters and the view by the rule written before the run; its pairs sized from round 1's spread (`docs/phone-rows/round-2.md`) |
| `round.py`, `round.mjs`, `round-page.js`, `beacon.js` | the phone round of `claude/phone-protocol:docs/phone-rows/next-round.md` (below): one press, the laptop's plan behind `GET /next`, each load recorded by the viewer's lab gate |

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

## The round

The phone round of `claude/phone-protocol:docs/phone-rows/next-round.md` (§3 and §10 items 1–5), grown from this
kit and the 11-11 runner (`claude/phone-rows` `1354e67f`, `lab/phone/`): the owner unlocks the phone, opens the
laptop's page and presses **Start** once.

```text
round.py (laptop) ── GET / ─▶ Start ─▶ GET /next ─302─▶ viewer ?round=…&at=k ── its fill, then cell 3's sequence
     ▲  adb between loads, servers per block, the gap                         │ records to the dev server's --beacon
     └──────────────────────────── GET /next?after=k ◀────────────────────────┘
```

* **`round.py PLAN OUT --host http://<laptop>:8780`** refuses to start unless the served tree's `HEAD`, and each
  server's image `org.opencontainers.image.revision` where the plan names an `image`, are the plan's `commit`. Before
  the press it starts one `adb` server, reads `stay_on_while_plugged_in`, sets it to 7, reads it back, and reads
  `logcat` once; after the round (or on SIGTERM) it puts the setting back and stops the servers. Between loads, never
  during one: each Chrome process's `/proc/<pid>/stat` before and after, `logcat` after (then cleared), kept under
  `OUT/adb/`. A block's servers start when its first load is next, each ready by `ready` (a URL that answers) or
  `readyLine` (a line it prints); a block with `rebootAfter` ends with `adb reboot`. A block whose servers do not
  start (not answering, or not printing its line, within `readyS`, 60 s by default; or exited) is recorded `host failed`, each of its loads `load failed` with
  why, and the round goes on to the next block. A page that asks `/next` again for the same load gets the same
  answer, nothing read, waited or rebooted twice. Every step is a line of `OUT/round.jsonl`.
* **Resources** (on by default; `--no-resources` off): one `adb shell` read before the press and after each load's
  reads, a line of `OUT/resources.jsonl` labelled `start` or `after-k`: `MemTotal`, `MemFree`, `MemAvailable`,
  `Cached` and swap used in MiB, `/proc/pressure/memory`, `pswpin`, `pswpout`, `pgmajfault`, the thermal status and
  the SKIN, AP and BAT temperatures, each Chrome process's `VmRSS` and `VmSwap`, and the top 8 processes by RSS
  (about 0.46 s of the gap on the 2026-11-22 phone).
* **`--fresh-chrome --beacon FILE`** (the dev servers' `--beacon` file, one per round): a fresh Chrome before every
  load after the first. After load k's reads, once a `verdict` record of `step` k is in FILE and FILE has not grown
  for 2 s, all within 8 s of the load's end, Chrome is sent to `about:blank`, force-stopped and opened on
  `HOST/next?after=k`, which gets the answer already made; each VIEW intent carries
  `com.android.browser.application_id`, so Chrome keeps one tab. A `relaunch` line records the verdict's and the
  quiet's delays and the new pid; with no verdict, or a FILE still growing, no relaunch, a `relaunch skipped` line
  with why. The relaunch counts in the gap: the gap's sleep is what is left of `gapS` after it.
* **Round 2's cells** (`docs/phone-rows/round-2.md` §Round 2 on 2026-12-01): `round_plan.mjs --cells 3,W,M` for the
  phone, `--cells D` for the laptop's Chrome (cell 3's loads on another device, `round.py` with
  `ADB=lab/devices/desktop_adb.sh`); 32 pairs and 16 drag pairs unless `--pairs` and `--drag-pairs` say otherwise. Each
  load of a named cell records `thread` per phase (`round-view.js`, imported by the page in the page view and as the
  view worker's `lab.check` in the worker view); a cell W load (`seq=drag`) records `drag`, each move's `at` and its
  time to the first paint after it, and fails if a move has none in 2 s. `memory` carries `renderer` (`gpu` or
  `software`) and `timerQuery`. `round_headless.sh --round2` and `--desktop` are their dry runs.
* **Each load's code** (`round_plan.mjs` runs every dev server with `--revalidate --served RUN/served.jsonl`): every
  response is `no-cache`, so the browser asks the server before it reuses any script, and each script and WASM answered,
  sent whole (200) or revalidated (304), is a line of `served.jsonl` with its file and the SHA-256 of its bytes on disk
  then. `round_read.py` gives each load what was answered between its latest `load opened` and its `load ended` in
  `out*/round.jsonl`, names any file whose bytes are not the plan's commit's (a dirty tree, or a checkout during the
  round) and any load that asked for no code (it ran what the browser held unasked). Its limits: it records what was
  answered, not what ran, so a script the browser used without asking would be missing from its load, not named; and a
  304 is the server's `Last-Modified` to the second, so a file rewritten within the second its cached copy was sent
  would be revalidated though the browser holds the old bytes.
* **`devtools.mjs TREE [--port 9222] [--wait-s 600]`**, started before the press with the phone's DevTools forwarded
  (`adb forward tcp:9222 localabstract:chrome_devtools_remote`): clears Chrome's HTTP cache (every site's, as
  `Network.clearBrowserCache` does), closes the round's own tabs (any on `http://127.0.0.1:`; a restored tab at
  `/next?after=k` would end a load of the new round), then waits for the first round page (a URL with `round=` and
  `at=`) and checks each same-origin script and WASM it fetched, as the HTTP cache holds it, against `TREE` by
  SHA-256. One JSON line per step; exit 0 when every script matches, 1 naming those that differ, 2 with no round
  page. It reads only tabs on `http://127.0.0.1`; no other tab is printed or recorded. Its limits: a module worker's
  scripts are not in the page's resource list, and a script the cache did not keep is fetched again, so it reads as
  served.
* **Node in a container**, where the laptop has none on its PATH: the worktree mounted at its own path (the plan
  holds absolute paths, `round_plan.mjs` runs `git`) and the data folder too, since `demo-series` is a symlink out
  of the worktree; in a `git worktree`, its common directory as well (`git rev-parse --path-format=absolute
  --git-common-dir`, read-only), or `round_plan.mjs`'s `git` finds no repository; the host's network for
  `devtools.mjs`. The form that ran on 2026-12-01:

  ```bash
  GIT=$(git rev-parse --path-format=absolute --git-common-dir); DATA=$(readlink -f demo-series)
  NODE() { podman run --rm -i --network host --security-opt label=disable -v "$PWD:$PWD" -v "$GIT:$GIT:ro" \
             -v "$DATA:$DATA" -w "$PWD" docker.io/library/node:22 node "$@"; }
  ```
* **A laptop without the round's tools** (Fedora, 2026-12-01; round-2.md's commands ran unchanged around these):
  `adb` from Google's platform-tools, put on `PATH`; `openssl` from the same image, `OPENSSL="podman run --rm -i
  --network none -v $PWD/server/dev-cert:$PWD/server/dev-cert:z docker.io/library/node:22 openssl"` for
  `gen_dev_cert.sh`; Chrome as the Flatpak `com.google.Chrome`: `CHROME` a script outside the tree holding `exec
  flatpak run com.google.Chrome "$@"`, and `DESKTOP_PROFILE` under `~/Downloads` (the sandbox sees the download
  folder, and its `/tmp` is its own); `desktop_adb.sh`'s start, `pidof` and force-stop worked through it, the GPU
  painting (`renderer` `gpu`, `timerQuery` true). The firewall line's `sudo -n` skips without a word where sudo wants
  a password: run its `firewall-cmd` by hand. `devtools.mjs` needs the phone's Chrome open (else `fetch failed`)
  and closes the Start page with the round's tabs: start it, then open the Start page after its `waiting` line. A
  `pkill -f PATTERN` from a non-interactive shell whose own command holds PATTERN kills that shell: an agent
  restarts from a script file.
* **The stopping rule** (next-round.md §3): `budgetsS` maps a cell to its budget in seconds of its counted loads'
  own time, each load timed from `load opened` to its page's `/next?after=k`; once a cell's sum passes its budget,
  each of its loads not yet started is recorded `not started` (`why: budget`). A started load always runs to its
  end; the gap, waits for a server and a failed block count toward nothing.
* **The plan** is JSON: `commit`, `gapS`, `fillS`, `afterS?`, `budgetsS?`, and `blocks`, each `{ name, servers: [{
  cmd, ready | readyLine, readyS?, image? }], loads: [{ url, cell, arm, counted?, press?, seq?, steps?, cineS?,
  fault?, decoders?, bench?, exactFill? }], rebootAfter? }`; `url` is the
  viewer with its `view` and `beacon=<controller>`. `roundOrder()` (`round.mjs`) gives next-round.md's order: cell
  1's three repetitions, each a Williams row of its eight arms (HTJ2K and the view × 1–4 decoders, 50 frames), four
  warm-ups, cell 2's 16 Williams rounds over A, B, C1, C2 with the series alternating (C1 with `press: "lossless"`, C2 with `exactFill`), cell 3's
  24 ABBA pairs, and last cell 1's 1- and 3-decoder arms again (`drift`); the phone session maps each to its URL and
  servers.
* **Each load** (`round-page.js`, loaded only through the viewer's lab gate): the screen wake lock asked at load,
  on each return to visible and after each release, every acquire, release and refusal recorded; a ticker every
  250 ms, whose largest gap over 2 s makes the load **VOID: stopped** (the load's own work included: stricter than
  §3's bar, which counts gaps outside it); the fill's record (`beacon.js`), and the load's last batch POSTed and
  awaited before it leaves (5 s); its `drain` record names the path and counts the batch (`records`). A failed post
  falls back to `sendBeacon`: the `drain` record first, then the batch in beacons of at most 16 KiB, newest first
  (the verdict with them), until one is refused, since Chrome refuses a keepalive body once 64 KiB would be in flight (the Fetch standard's "greater than
  64 kibibytes"; Chromium's `kKeepaliveInflightBytesQuota = 64 * 1024`, `resource_fetcher.h`); a read counts what
  arrived against `records`. A post that timed out after the server took it arrives twice: the beacon's copies are
  the post's records field for field, so a read keeps one record of each (load, kind, at); with
  `press=lossless` one exact frame and back; with `seq=view` cell 3's sequence: `steps` frame changes (20) as
  dispatched key presses due at a random 0–250 ms phase, timed from when each was due to its frame's paint, then
  `cineS` (10) of cine painted against due, then one exact frame, each first idle and then with the busy lever (100
  ms of work every 250 ms on the viewer's own thread). A failed load is recorded with why, and the next is taken:
  whatever follows the fill that throws, or has not ended `afterS` (300) after it, fails the load. `fault=throw|hang`
  injects either after the fill, for the headless test; `seq=view` refuses a series under `2 × steps + 1` frames.
* **The round's levers** (`bench.js`; each refused outside a round but `decoders`, each refused where `lab/` is not
  served): `decoders=N` (1–8) sets the fill's decoder count, recorded on every record of the load with
  `navigator.hardwareConcurrency` (`cores`), absent the downloader's default; `exactFill=1` is arm C2: once the
  view has filled, a second downloader fills the whole exact series (OpenJPH, the load's decoder count), every frame
  checked by its XXH3, its `exactFill` record each frame's arrival, check, route, KB and decode ms and the span
  from its issue to its last frame; `bench=<frames>` (with `decoders`) is cell 1: before the viewer dials, which it
  then never does, the series' first frames are received whole with no decoder (`decode: false`) and held, then
  handed by whole groups, two outstanding each, to N workers of the product's `client/decode/decoder.js`, each frame
  timed there as the product times it (`decodeEnd − decodeStart`, the digest check included), its `bench` record the
  frames (each with its `start` and `end`), `t0` (the first hand-over), `spanMs` from the first hand-over to the last frame and `effectiveMs` (the span ÷ frames). As the product,
  a frame without a digest is `unchecked` (today's view: no reconstruction digests on this branch) and a mismatch
  fails the load. The beacon's frames carry `decodedAt`.
* **Not built here** (a product seam, or another row): `getStats()` at the fill's end and the configure's `hardwareAcceleration` (both inside workers the page cannot
  read); the commit as the page reads it (no such file in the served tree); cell 5's arms; the report cells' ending
  levers. `claude/phone-rows:lab/phone/` (the runner, its start page, its beacon) is superseded by this; its `rows.py`, `losses.py`
  and `read-path.sh` read the 11-11 run and stay on `claude/phone-rows`.

**The plan** of the evening is `round_plan.mjs DIR RUN --dial LAPTOP_IP [--quick]` (DIR as `scripts/demo-series.sh`
wrote it): cells 1–3, 144 loads, the views `dbts_b1-q8-g8` and `dbts_a1-q8-g8-cut` on UDP 4433 and 4435, their exact
series on 4434 and 4436, each pair's page on 8765–8766 and each exact series' alone on 8767–8768 (arm B, cell 1's
HTJ2K), all on loopback for `adb reverse`; `--quick` is one repetition of cell 1, two rounds of cell 2, two pairs of
cell 3 (28 loads). `--rounds N`, `--pairs N` and `--bench-reps N` set cell 2's rounds, cell 3's pairs and cell 1's
repetitions (over `--quick`'s too; `round.test.mjs` checks they reach `roundOrder()`). `round_headless.sh --plan` runs the quick plan whole in headless Chromium on the synthetic pair.

**Tested** in the container: `round.test.mjs`, `beacon.test.mjs` and `round_test.py` (a fake `adb` on PATH; `raw_rows.py`) in the
gate, and `round_headless.sh`: headless Chromium against the real viewer, `series-server` and dev servers, on a
synthetic 10-bit pair (64 × 48, 20 frames), nineteen loads — a run-commit mismatch stops before load 1, one press runs
the plan, a load made to fail is recorded and the next taken, a throw and a hang after the fill each fail their load
and the next is taken, a stall marks its load VOID, each wake lock outcome
recorded (headless Chromium refuses it: `NotAllowedError`), cell 3's steps, cine and exact frames in both views, the
busy lever on the viewer's thread, `adb` only between loads; and four loads of the round's levers: the bench on each
codec on 2 decoders, the viewer never filling; C2's exact fill after the view's, every frame exact; a fill on
`decoders=1`, no two of its frames decoding at once; the bench's frame times its decoder's own start to end, one
frame at a time on each decoder, its span from `t0`; and against the exact series' metadata with one digest changed,
a bench load and a C2 load each failing by name; every load's last batch posted, none left to the beacon; cell 3
with the round's 10 s cine (9 steps, the most 20 frames allow), its end batch over 64 KiB arriving whole. `--round2` also
holds each load to its code: every load asks for its scripts and WASM and each is the commit's (failed once with a
product module changed and not committed). Not
tested: a phone, `adb` itself, `podman` images, Wi-Fi, a page hidden or a screen turned off. `round_test.py` also
holds the resource snapshot (parsed from a canned read, at the start and after each load, none with
`--no-resources`) and `--fresh-chrome` (relaunched after a load with its verdict, skipped after one without, none
after the last, refused without `--beacon`); `devtools.test.mjs` runs `devtools.mjs` against headless Chromium's
DevTools port (the round's tab closed and another kept unprinted, a differing script named, the cache cleared so a
script changed since it was cached runs as served). Each check failed once with its code broken. Not tested on a
phone: the real `dumpsys` and `/proc` formats, Chrome's VIEW intent, DevTools over `adb forward`.

## Cell 1 from static HTTPS

The middle-band phone's run (`docs/phone-rows/round-2.md` §Middle-band phone): a device cloud cannot dial the laptop, so
cell 1 runs from any HTTPS host that sends `Cross-Origin-Opener-Policy: same-origin` and
`Cross-Origin-Embedder-Policy: require-corp` (the decoders write into `SharedArrayBuffer`s; the page stops and says so
when it is not cross-origin isolated).

```bash
lab/devices/make_static_bench.sh OUT demo-series/dbts_b1.sbnd demo-series/dbts_b1-q8-g8.sbnd
# put OUT behind the host; on the phone open
#   https://HOST/lab/devices/static-bench.html          and press Start, or add ?run=1
```

* **What runs** (`static-bench-plan.mjs`): both bundles fetched whole before any clock (their bytes and fetch time
  recorded, never compared), then `?reps=` (3) Williams rows of ten arms, cell 1's eight (`round.mjs` `BENCH`: HTJ2K
  and the view, 1–4 decoders, 50 frames) and `route-policy.md` §6's two (the view at 3 decoders with HTJ2K at 1 or
  2, both sets' decoders started before either clock), then the drift arms (1 and 3 decoders, each codec). Each set is
  decoded from memory by the product's decoder workers exactly as the round's bench (`held.js`, shared with
  `bench.js`): whole groups, two outstanding a decoder, each frame timed in its worker and checked by its digest.
  One page, no reload between arms: the round's fresh load per arm is not reproduced.
* **What is recorded**: the model (never a serial), Chrome's versions, the OS version, `hardwareConcurrency`,
  `deviceMemory`, and per arm and set the effective time, the span and every frame's decoder, time, route and check.
  Before the first timed arm each codec decodes once at one decoder (`warmup`, kept out of the rows and the reading),
  so no repetition's first arm carries the page's own warm-up. The thermal state is not readable by a page: read it
  from the device cloud's own record, where it keeps one. Rows print to the console (`static-bench {…}` a line) and
  in the page; **Save results** is live from the first row and downloads what has run, with the reading at the end.
* **The reading**: per codec, the median effective time at each count and the saturation point (cell 1's rule:
  the smallest count within 10 % of the next); thermal drift when an end arm is more than 15 % slower than the first
  repetition's, beside `firstRep`, the first repetition against the later ones (above 1: warm-up the page still
  carried); per split arm, in frames a second counted over the window both sets decode in (the later start to the
  earlier set's last frame, so no time a set decodes alone counts as together), *dead* (together under the view
  alone), *better* (the view and HTJ2K each within 10 % of alone), *adds* (the sum within 10 % of both alone), else
  *partial*, with `fewest`, each set's fewest frames counted in one window (one frame of 25 is 4 % of a rate
  judged on a 10 % band). A row counts only when every set has a frame in the window: a row whose sets share no
  window counts in neither together rate nor in `fewest`; an arm left with no rate names both (`missing`) in place of
  a verdict. The 10 % is cell 1's band carried over. The live line prints a split's
  sets over the same window.

**Tested** in the container (`round_headless.sh --static`, in the gate): the synthetic 10-bit pair (64 × 48, 20
frames, Q 8 G 8) through `make_static_bench.sh`, served with the two headers by `static_bench_dry.mjs`, the page in
headless Chromium with one repetition: the warm-up first and apart, 14 arms, every set decoded and timed, every HTJ2K frame exact and every view
frame unchecked (the synthetic view carries no digests, as in the product), each set spread over its decoders,
each split arm's sets decoding at once, the device line nothing but its six fields, a reading with every count and
each split a verdict or the together rates its rows lack (a synthetic set decodes in milliseconds, so one can end
before the other's first frame, and the dry run reaches the verdict's path only when they overlap: the plan's test
owns the arithmetic); with
`?mutate=1` (a byte flipped in each coded frame) every HTJ2K set fails. `static-bench-plan.test.mjs` holds the arms
and the reading. Mutated, each failing its claim: no flip under `?mutate=1`, the split's sets run one after the other, a
field added to the device line, every group handed to one decoder, and each of the reading's rules turned. Not tested: a phone, a device cloud, an HTTPS host,
WebKit, Firefox.
