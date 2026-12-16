# The element candidates against the worker decoders: the bench

US-ELEMENT-BENCH (2026-12-12). Three ways the product's page can play an ultrasound clip, on the same cells, in headless
Chromium, then the same cells written for the phone. The arms are built (`us-element-play.md` §6 to §8); this page measures
them. Labels: **source**, **theory**, **derived**, **measured**.

| arm | link | frames from | decoded by | paused moves |
| --- | --- | --- | --- | --- |
| O, the baseline | `/` | our downloader, WebTransport | WebCodecs in the view worker (`prefer-software`, as the product runs) | our window: a held frame painted |
| E | `/?play=element` | our downloader, WebTransport, appended to a `MediaSource` | the video element | a seek of the paused video, copied onto the canvas |
| U | `/?play=element-url` | the browser, the series' MP4 by URL over HTTP/3 (nginx, byte ranges) | the video element | as E |

## 1. Theory first, and the differences it makes firm

What each cell should show, before any row (**theory**, from the arms' code and the sources cited in `us-element-play.md`):

1. **First frame.** All three dial the pair; O decodes frame 0 in the worker and paints it; E opens a `MediaSource`, appends
   the init segment and frame 0's fragment, waits for the video's decode, then copies it onto the canvas; U fetches the MP4's
   head (moov first, `us-element-play.md` §8) and the first sample's range, then the same decode and copy. On loopback all
   three are CPU-bound and within tens of milliseconds; the element arms pay the video's pipeline start. Shaped, U pays one
   request and response more than E before the first sample (the moov, then the sample; Chromium may merge them in one range).
2. **Playback.** Once the clip is in, the element plays on the browser's media clock and O on ours; with software decode of
   small grey frames neither should drop frames headless on four cores. Headless Chromium reports no `requestVideoFrameCallback`
   for some presented frames (the protocol review's M1): the element's on-time share is a band, low and high.
3. **Stepping forward and back, paused.** O paints a held frame: one rendering step, P. The element arms seek the paused video:
   the seek, a decode from the group's key frame (up to G − 1 = 7 frames more on a step back), the frame callback and the canvas
   copy: two P or more (protocol C's dry run measured 33–34 ms against 17, `lab/element/paths/README.md` §The demo).
4. **Scroll search** (the drilling trace, 0 → ⌊n/3⌋ → 0 three times at 25 slices/s, `lab/viewer/trace.js`). O keeps up: each
   step is a held frame. An element seek near or past 40 ms cannot finish before the next wheel step; the page settles on the last
   asked slice (E6), so the element arms skip slices and land late.
5. **Far seek during the load** (the last frame asked the moment frame 0 is shown, on a shaped link). O's downloader is asked
   for that frame ahead of the fill; E waits for the frame's group to reach the `MediaSource`, which the same downloader feeds;
   U asks nginx for the sample's range directly (the moov names its offset), so its wait is one request plus the group's bytes
   at the link's rate, not the fill.
6. **CPU and memory, every process.** Decoding moves from the renderer's worker (O) to the renderer's media pipeline (E, U;
   software AV1 headless either way). U's bytes come through the network service over HTTP/3, E's and O's over WebTransport in
   the same service. E holds the clip twice (the `MediaSource` buffer and our window); U only in the video's buffer.

**Checked by intervention before a cell counts** (the owner's rule, `claude/work-ledger:docs/lines/coordination.md` §How the coordinator works):

* **T1** U's clip requests are HTTP/3: every `clip.mp4` line of nginx's log for the run reads `HTTP/3.0`.
* **T2** the shaping is on the wire: a shaped fixture's fill takes at least its bytes over the rate (O and E: the view's bytes;
  U: the MP4's); a row that fills faster is void.
* **T3** U's far seek is a range: during a shaped U fixture nginx logs at least two requests for the clip (the head and the
  sought range) before the fill ends. *Read as two `206` responses since the long clip's run: a `304` revalidation had passed it.*
* **T4** each arm runs twice a round, mirrored: the two runs' difference is that arm's A/A spread on the cell.

## 2. The rule, fixed before the first row

Per set and cell, each arm's median over its runs. **The baseline is O.** An element arm **ties** O on a time cell when the
medians differ by at most the larger of one P (16.7 ms here) and the largest A/A spread of the two arms; **better** or **worse**
beyond it. On a share (on time, scroll steps seen) the margin is 5 points or the A/A spread, the larger. On CPU (the sum over
every process of the cell's CPU seconds) and memory (the sum of every process's PSS at the cell's end) the margin is 10 % of
O's or the A/A spread, the larger. The exact frame: the lossless press on the paused slice must end with the product's own
checksum of the exact frame matching (`progress().seen.exact` up by one and the slice shown `lossless`), every arm, every run;
one failure blocks the arm. *Added after the smoke run (one round on uscine_crc1, 16:20 UTC), before the measured
rows, ~~the rule's only change~~ (not the only one: *Changed after data* below):* a count (stalls; far seeks never shown in 20 s) is **worse** on any higher median, no margin;
T3 gates the far-seek cell alone. A cell where the host saturates (every process's CPU over the cell's wall time above 3.5 of the 4
cores) claims nothing. A cell whose intervention (T1 to T3) fails claims nothing. Nothing here is about a phone.

*Changed after data* (the review's M1), each with what it moved:

* The shaped rate, 20 → 2 Mbit/s, in the count rule's commit (`5e9242fbe`), after the smoke run, before the measured rows. It
  decides U's shaped first frame on `ustrus_1`: about 4.9 MB first is ~2 s at 20 Mbit/s and ~19.6 s at 2 (**derived**).
* T3 read as two `206` responses (`20cab33f2`), after the 36 rows (declared in §1): U claims less.
* T2 passes a row with no fill (the clip never whole in 90 s) (`c0488bba6`), after the 36 rows, undeclared until the review:
  before it U's four `ustrus_1` rows failed T2 and claimed nothing shaped; after it their shaped first frame (19.6 s) and far
  seek (never shown) count, both worse.
* Every first frame timed from navigation start (`performance.timeOrigin`, every arm's one origin), after the review's B1:
  the first runs started E's and U's clock at the page's `issuedAt`, set after the metadata and the element module's import,
  and O's before them (§4.4).

## 3. Setup

`lab/element/paths/bench.mjs` runs the cells; `lab/element/paths/bench-read.mjs` reads them by §2. All three arms load the same
page from the dev image's nginx (`lab/element/paths/web.mjs`, the product's template and entrypoint, as `url.mjs`) over
HTTP/3, the pair from `series-server` on 4433 and 4434; so only the query differs between arms. Each run is a fresh browser and
one arm; each set a fresh tab, twice: unshaped (first frame, playback, steps, scroll, the exact frame) and shaped (first frame,
far seek). The shaping is a token bucket on the loopback interface (`tc qdisc … tbf`), every byte the page and the pair move
included; the container has no `netem`, so no delay and no loss: a rate, nothing else, 2 Mbit/s, so that the smallest clip (uscine_crc1's 290 kB) takes over a
second (**derived**: 290 kB × 8 / 2 Mbit/s = 1.16 s).

```bash
ingest/tools.sh && cargo build --release -p series-server -p pack-series && client/transport/wasm/build.sh
client/decode/wasm/fetch_openjph.sh && client/decode/wasm/fetch_xxh3.sh
lab/element/paths/series.sh "$SERIES" uscine_crc1 uscine_crc2 ustrus_1 usb_cine_long
for v in "$SERIES"/*-e8.sbnd; do node ingest/coded-frames/mp4.mjs "$v" "${v%.sbnd}.metadata.json" "${v%.sbnd}.mp4"; done
NODE_PATH=$(npm root -g) node lab/element/paths/bench.mjs "$SERIES" ROWS.jsonl --rounds 2 --rate 2mbit     # root: tc on lo
node lab/element/paths/bench-read.mjs ROWS.jsonl
```

## 5. The phone: the same cells, written, not run

The owner's sitting, local; the rule of §2 and the arms unchanged, three rounds. What differs from the headless run, and what
the harness still lacks before the sitting can run (**owed**, not built here):

* **The page and the pair from the laptop** over the Wi-Fi: `web.mjs`'s stage (nginx on 443, TCP and UDP; the pair on 4433 and
  4434), the transport files naming the laptop's address in place of `127.0.0.1` (`DIAL`, as `scripts/demo-pair.sh`), the
  firewall's 443 and 4433–4434 open. The phone's Chrome must trust the dev certificate and use HTTP/3 to it: its command-line file
  (`/data/local/tmp/chrome-command-line`, read when `chrome://flags` *Enable command line on non-rooted devices* is on) carrying
  `--ignore-certificate-errors-spki-list=<web.mjs spki()> --origin-to-force-quic-on=<laptop>:443` (**theory**: Chrome's debug
  switch, not checked on a phone). T1 then reads nginx's log as here.
* **A fresh Chrome a run, a tab a fixture**: `race.mjs`'s `RESTART` and `newTab()` over DevTools (`adb forward tcp:9222
  localabstract:chrome_devtools_remote`), the device log streamed a run and the battery's °C a fixture; a page ever hidden voids
  its row (`lab/element/paths/README.md` §The phone).
* **Every process, the codec service included.** On Android the video element decodes through the platform's codecs, in the
  codec service (`media.swcodec`, or `media.hwcodec` for the hardware AV1 decoder), outside Chrome's processes (**theory**; the
  pattern `media\.(?:sw|hw)?codec` of `claude/element-codec-cpu:lab/devices/hwclip.py`, fixed by ELEMENT-CODEC-CPU). So the
  phone's E and U decode cost is not in DevTools' process list: CPU per thread from `/proc/<pid>/task/*/stat` and PSS from
  `dumpsys meminfo <pid>` over `adb`, Chrome's processes and the codec service's, as `hwclip.py`'s device readers do. Nothing
  measured here says what the element costs on a phone.
* **The shaping** on the laptop's Wi-Fi interface, `tbf` at 2 Mbit/s as here: both the page's bytes and the pair's leave
  through it. The phone's own radio adds what loopback lacks (delay, loss); the cell claims the arms' order under it, not a link.
* **The decoder each arm got**, named from the device log (`read.mjs`'s `decoderOf`): O as the product runs it (WebCodecs,
  `prefer-software`), E and U whichever codec the platform picked; a row whose decoder is not named is reported, not read past.

```bash
# Owed first: bench.mjs --phone (race.mjs's fresh() and newTab() over CDP, hwclip.py's readers in place of SystemInfo and /proc,
# the stage's address from DIAL, the shaping on IFACE). Then, the phone on USB, Chrome closed, charging, Do Not Disturb:
adb forward tcp:9222 localabstract:chrome_devtools_remote
export CDP=http://127.0.0.1:9222 DIAL=$HOST IFACE=wlan0 REGISTRY=docker.io/library NODE_PATH=$(npm root -g)
sudo -E node lab/element/paths/bench.mjs "$SERIES" "$ROWS/bench-phone.jsonl" --phone --rounds 3 --rate 2mbit
node lab/element/paths/bench-read.mjs "$ROWS/bench-phone.jsonl" > "$ROWS/bench-phone-read.tsv"
adb forward --remove tcp:9222
```

## 4. Measured (2026-12-12, headless)

**Fixtures and limits.** Four public clips (`lab/av1/data.json`), each its view at Q 8 G 8, 8-bit 4:2:0, and its exact HTJ2K
series: `uscine_crc1` (21 frames, 552 × 421, 32.9 fps, 290 kB), `uscine_crc2` (25 frames, 346 kB), `ustrus_1` (280 frames,
10 fps, 5.6 MB), `usb_cine_long` (§4.3). One cloud container, 4 vCPU, 15 GB; Chromium 158 headless shell, software decode
everywhere, SwiftShader for GL, P 16.7 ms; the page, nginx (1.29-alpine at the image's digest) and the pair on loopback; the
shaped tab behind a 2 Mbit/s token bucket with no delay and no loss. Two rounds, each arm twice a round mirrored: four runs an
arm a set, 36 fixtures, no run lost. Rows `lab/element/paths/rows/bench-2026-12-12.jsonl`, read by `bench-read.mjs`. Nothing
here is about a phone, a hardware decoder, a real link's delay or loss, or another browser.

**The interventions** (§1). T1 held on every U row (every clip request `HTTP/3.0`). T2 held on every row (no fill faster than
its bytes at 2 Mbit/s). T3 failed on U for the two small clips: the browser fetched each whole in one 206 response, and frame 0
was shown only once all of it was buffered, so no far seek happened *during* a load; the far-seek cell claims nothing for U
there. On `ustrus_1` T3 held (two or three ranges). **The exact frame** ended `lossless` (the product's digest check) on 36 of 36
rows. **The host** never saturated: the busiest cell used 2.7 of 4 cores (O's load of `ustrus_1`).

### 4.1 The cells (medians of four runs; the call by §2 against O)

The first-frame cells are struck and re-timed from navigation start in a second run (§4.4); every other cell is the first run's.

| set | cell | O | E | U |
| --- | --- | --- | --- | --- |
| uscine_crc1 | first frame, loopback | ~~228 ms~~ 374 ms | ~~158 ms, better~~ 326 ms, ties | ~~153 ms, better~~ 350 ms, ties |
| | first frame, 2 Mbit/s | ~~1579 ms~~ 2079 ms | ~~897 ms, better~~ 2694 ms, worse | ~~1434 ms, better~~ 3183 ms, worse |
| | far seek during the load | 2535 ms | **never shown** (4 of 4), worse | – (T3) |
| | step forward / back, median | 16 / 16 ms | 34 / 33 ms, worse / ties | 33 / 33 ms, ties / ties |
| | step forward / back, p90 | 17 / 25 ms | 50 / 50 ms, worse | 49 / 50 ms, worse |
| | scroll: steps seen, settle | 100 %, 6 ms | 100 %, 21 ms, ties | 100 %, 19 ms, ties |
| | on time, loops 2+ (low–high) | 100 % | 88–100 %, worse low / ties high | 85–100 %, worse low / ties high |
| | CPU s: load, play, steps, scroll | 0.94, 1.66, 0.78, 1.08 | 0.65, 1.03, 2.38, 3.09 | 0.60, 1.06, 2.55, 3.35 |
| | PSS at play's end | 324 MB | 280 MB, better | 283 MB, better |
| uscine_crc2 | first frame, loopback / 2 Mbit/s | ~~268 / 1624 ms~~ 387 / 2111 ms | ~~161 / 813 ms~~ 309 / 2434 ms, ties / worse | ~~145 / 1678 ms~~ 341 / 3427 ms, ties / worse |
| | far seek during the load | 457 ms | **never shown** (4 of 4) | – (T3) |
| | step forward / back, median | 16 / 16 ms | 34 / 33 ms | 33 / 33 ms |
| | CPU s: play, steps, scroll | 1.83, 0.86, 1.18 | 1.21, 2.71, 3.54 | 1.26, 3.30, 3.90 |
| ustrus_1 | first frame, loopback | ~~246 ms~~ 360 ms | ~~142 ms, ties~~ 339 ms, ties | ~~158 ms, ties~~ 363 ms, ties |
| | first frame, 2 Mbit/s | ~~1422 ms~~ 2002 ms | ~~362 ms, better~~ 2140 ms, ties | ~~19 578 ms~~ **21 381 ms**, worse |
| | far seek during the load | 12 292 ms | **never shown** (4 of 4) | **never shown** (4 of 4) |
| | fill, 2 Mbit/s | 38.5 s | 27.0 s | not whole in 90 s (4 of 4) |
| | step forward / back, median | 16 / 16 ms | 50 / 24 ms, worse / ties | 33 / 32 ms, worse / ties |
| | scroll: steps seen | 100 % | 94 %, worse | 98 %, ties |
| | stalls, loops 2+ | 0 | 0.5, worse | 0 |
| | CPU s: load, play, steps, scroll | 2.52, 21, 2.20, 12 | 0.81, 14, 7.79, 41 | 2.10, 14, 9.08, 52 |
| | PSS at load's end | 477 MB | 308 MB, better | 316 MB, better |
| | bytes on the shaped link | 9.4 MB | 6.6 MB | 13.0 MB |

Every cell and margin: `node lab/element/paths/bench-read.mjs lab/element/paths/rows/bench-2026-12-12.jsonl` (the first-frame
cells of that file read "no data" since the one origin: §4.4 has them). The on-time low edge counts as late the frames headless
Chromium never reports (§1 item 2), so a call on it is an upper bound on lateness, not a finding: `uscine_crc2`'s too (0.88 both
arms, worse low, ties high). The load cell loses the blank tab's renderer for the page's on every row; the reader drops the
leaving process's CPU, about 0.02 s a row (0.24–0.31 s summed an arm over 16 rows, **measured** by the review): under every
margin, no call moves.

### 4.2 What the numbers say

* **A far seek during the load never lands under E** (12 of 12 rows, three clips). Probed on `uscine_crc1` at 2 Mbit/s
  (**measured**): asked for frame 20 with 10 of 21 frames appended, the video's `currentTime` stopped at 0.243 s, the end of what
  was buffered; when the rest arrived (buffered to 0.638 s) the video never sought again, and the canvas kept frame 0 while the
  slice number said 21. The seek clamps: "If the new playback position is later than the end of the media resource, then let it
  be the end of the media resource instead" (**source**, the HTML Standard, *Seeking*); a `MediaSource` whose duration is never
  set ends where its last append ends (**theory**: Media Source Extensions' duration change on append). A product defect of
  `?play=element` (dev images only), not of the bench: the fix is the `MediaSource`'s duration set to the clip's length at
  `sourceopen`, or the seek repeated once its frame is appended (**theory**, not built here).
* **U waits for most of a large clip before its first frame on a slow link**: 18.5–19.6 s (from the page's `issuedAt`; 21.4 s median from navigation, §4.4) for `ustrus_1`'s 5.6 MB at 2 Mbit/s,
  about 4.7–4.9 MB moved first (**derived**), with 165–185 of 280 frames buffered when frame 0 was shown; its far seek never
  landed in 20 s and the clip was never buffered whole in 90 s. nginx logged, beside the ~5.4 MB range, a 79 869 B one, and the
  shaped tab moved 13.0 MB against the clip's 5.6. Cause **not determined**; the reading (**theory**) is a second range the
  player asks (near the file's end) queued behind the first range's bytes on the one link. On the two small clips U's whole file
  came in one response first, so its first frame there is the clip's transfer time (1.4–1.7 s); on `usb_cine_long` (3.95 MB) the
  same, 17.7 s (§4.3). Every clip fits one reading (**theory**, not checked inside Chromium): the player's demuxer reads up to a
  probe size before its first frame, FFmpeg's default for which is "Set probing size in bytes, i.e. the size of the data to analyze
  to get stream information. [...] It is 5000000 by default" (**source**, FFmpeg's formats documentation, `probesize`): the three
  clips under 5 MB are read whole first, `ustrus_1` about 4.9 MB of its 5.6 (**derived** from 19.6 s at 2 Mbit/s). If it holds,
  U's first picture on a slow link is the transfer of min(clip, ~5 MB), whatever the moov's place.
* **Paused moves cost the element one to three periods more**: a step is a seek, a decode from the group's key frame and a canvas
  copy, 33–50 ms median against O's 16 ms (one period), p90 33–66 ms against 17–25. The medians do not resolve the call: two
  periods against one is a difference of one P, the margin is one P (16.7 ms), so E's "worse" (34) and U's "ties" (33) on the
  same mechanism turn on under a millisecond; the p90 rows carry the claim. Scroll search at 25 slices/s still keeps up
  on the small clips; on `ustrus_1` E misses 6 % of the steps.
* **CPU moves, it does not shrink**: the element arms spend less while loading and playing (O decodes every frame once during the
  fill and paints each frame through GL; the video composites), 31–38 % less playing and 17–68 % less loading; but three to four times more on paused steps and
  scroll search, all of it in the renderer and GPU processes (each seek decodes from a key frame: 5.8–7.1 renderer CPU s against
  1.1 on `ustrus_1`'s steps). Their memory is lower after loading and playing, 40–180 MB less PSS, every process counted (§4.3 included);
  after scrolling the small clips it is level or up to 25 MB higher.
* ~~**E is the fastest first frame on a slow link** (medians 0.36–0.90 s against O's 1.4–1.6 s)~~ Withdrawn (§4.4): timed from one
  origin E ties O on loopback and at 2 Mbit/s is worse on the two small clips and ties on the two large ones. O's shaped tab also
  moved more bytes than E's on the same view (9.4 MB against 6.6 on `ustrus_1`), not decomposed here.

### 4.3 usb_cine_long (515 frames, 25 fps, view 3.97 MB, MP4 3.95 MB), its own two rounds

Rows `lab/element/paths/rows/bench-2026-12-12-long.jsonl`, 12 fixtures, same rule, no run lost, 12 of 12 exact frames `lossless`,
busiest cell 2.6 cores. U fetched the clip in one `206` (T3 fails: its far seek claims nothing).

| cell | O | E | U |
| --- | --- | --- | --- |
| first frame, loopback / 2 Mbit/s | ~~266 / 1490 ms~~ 405 / 2011 ms | ~~155 / 394 ms, better / better~~ 389 / 2144 ms, ties / ties | ~~171 / **17 726** ms, better / worse~~ 373 / **19 514** ms, ties / worse |
| far seek during the load | 2543 ms | **never shown** (4 of 4), worse | – (T3) |
| step forward / back, median; p90 | 16 / 16; 17 / 17 ms | 33 / 33; 34 / 34 ms, worse | 33 / 33; 33 / 33 ms, ties / worse at p90 back |
| scroll: steps seen | 100 % | 98 %, ties | 99 %, ties |
| on time, loops 2+; stalls | 100 %; 0 | 100 %; 0 | 100 %; 0 |
| CPU s: load, play, steps, scroll | 3.25, 23, 2.13, 22 | 0.90, 12, 6.12, 61, better / worse | 2.29, 13, 7.58, 73, better / worse |
| PSS at play's end | 482 MB | 303 MB, better | 325 MB, better |

**By §2's rule neither element arm replaces the baseline**: each is better on load and playback cost and memory~~, E on the first
frame over a slow link~~ (withdrawn, §4.4: no element arm is better on any first frame); each is worse on paused steps (p90 everywhere), on the CPU of stepping and scrolling, and on the far seek
during the load (E never lands it; U never on the large clip). The baseline stays the product's path; E's far seek is a defect to
fix whatever is decided.

### 4.4 The first frame from one origin (the review's B1)

The first runs timed O's first frame from the page's `issuedAt`, which `client/viewer/viewer.js` sets for O when it dials, before
the metadata is awaited, and for E and U when the view connects, after the metadata, the deliveries and the element module's
import: the element arms' clock started later. The second run times every arm from navigation start (the rendering step's
own timestamp, relative to `performance.timeOrigin`, as `lab/viewer/levers.js`'s `origin === "navigation"`), and keeps the
old one beside it in each row (`first.firstRafMs`). Every other cell is the first run's.

**Checked by a reading and a mutant.** The gap between the two origins, medians of four runs (**measured**, same rows):

| set | O, loopback / 2 Mbit/s | E | U |
| --- | --- | --- | --- |
| uscine_crc1 | 106 / 491 ms | 152 / 1731 ms | 169 / 1738 ms |
| uscine_crc2 | 95 / 477 ms | 153 / 1730 ms | 166 / 1742 ms |
| ustrus_1 | 107 / 477 ms | 163 / 1746 ms | 156 / 1759 ms |
| usb_cine_long | 102 / 479 ms | 172 / 1754 ms | 168 / 1756 ms |

O's gap is the page's own load before it dials; E's and U's is that plus the metadata and the element module, about 50–70 ms
more on loopback and about 1.25 s more at 2 Mbit/s: that is B1's bias, now sized. The mutant (`bench-read.mjs` reading
`firstRafMs` again) moves E's and U's medians more than O's and gives back the first run's calls (E better at 2 Mbit/s on every
clip, 390–972 ms against O's 1521–1631), so the reader's origin, not the run, made them.

**The cells, from navigation** (medians of four runs; §2's call against O; T1 held on every U row; T2 on every row; 48 of 48
exact frames `lossless`; busiest cell 2.65 of 4 cores, `ustrus_1`'s load):

| set | O, loopback / 2 Mbit/s | E | U |
| --- | --- | --- | --- |
| uscine_crc1 | 374 / 2079 ms | 326 / 2694 ms, ties / worse | 350 / 3183 ms, ties / worse |
| uscine_crc2 | 387 / 2111 ms | 309 / 2434 ms, ties / worse | 341 / 3427 ms, ties / worse |
| ustrus_1 | 360 / 2002 ms | 339 / 2140 ms, ties / ties | 363 / 21 381 ms, ties / worse |
| usb_cine_long | 405 / 2011 ms | 389 / 2144 ms, ties / ties | 373 / 19 514 ms, ties / worse |

No element arm is better than O on a first frame. Why E is worse at 2 Mbit/s on the small clips is **not determined**; the
reading (**theory**, from the code's order) is that O's dial overlaps the metadata while E waits for the metadata and then the
element module before it connects, all of it on the one slow link. The loopback margins are wide (A/A spread up to 335 ms on
`uscine_crc1`): a tie there is not a measured equality.

```bash
NODE_PATH=$(npm root -g) node lab/element/paths/bench.mjs "$SERIES" lab/element/paths/rows/bench-2026-12-12-origin.jsonl --rounds 2 --sets uscine_crc1,uscine_crc2,ustrus_1
NODE_PATH=$(npm root -g) node lab/element/paths/bench.mjs "$SERIES" lab/element/paths/rows/bench-2026-12-12-origin-long.jsonl --rounds 2 --sets usb_cine_long
node lab/element/paths/bench-read.mjs lab/element/paths/rows/bench-2026-12-12-origin.jsonl    # and -long.jsonl
```

Fixtures and limits as §4 (the four clips, Q 8 G 8; headless Chromium 158.0.8127.88, software decode, one 4-vCPU container,
loopback, a 2 Mbit/s token bucket without delay or loss); nginx at the image's digest pulled through a public Docker Hub mirror
(`REGISTRY=mirror.gcr.io/library`), the same digest. The second run's other cells are in its rows, not read here.
