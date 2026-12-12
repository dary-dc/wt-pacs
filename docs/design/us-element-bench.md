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

**Checked by intervention before a cell counts** (the owner's rule, `docs/lines/coordination.md` §How the coordinator works):

* **T1** U's clip requests are HTTP/3: every `clip.mp4` line of nginx's log for the run reads `HTTP/3.0`.
* **T2** the shaping is on the wire: a shaped fixture's fill takes at least its bytes over the rate (O and E: the view's bytes;
  U: the MP4's); a row that fills faster is void.
* **T3** U's far seek is a range: during a shaped U fixture nginx logs at least two requests for the clip (the head and the
  sought range) before the fill ends.
* **T4** each arm runs twice a round, mirrored: the two runs' difference is that arm's A/A spread on the cell.

## 2. The rule, fixed before the first row

Per set and cell, each arm's median over its runs. **The baseline is O.** An element arm **ties** O on a time cell when the
medians differ by at most the larger of one P (16.7 ms here) and the largest A/A spread of the two arms; **better** or **worse**
beyond it. On a share (on time, scroll steps seen) the margin is 5 points or the A/A spread, the larger. On CPU (the sum over
every process of the cell's CPU seconds) and memory (the sum of every process's PSS at the cell's end) the margin is 10 % of
O's or the A/A spread, the larger. The exact frame: the lossless press on the paused slice must end with the product's own
checksum of the exact frame matching (`progress().seen.exact` up by one and the slice shown `lossless`), every arm, every run;
one failure blocks the arm. *Added after the smoke run (one round on uscine_crc1, 16:20 UTC), before the measured
rows, the rule's only change:* a count (stalls; far seeks never shown in 20 s) is **worse** on any higher median, no margin;
T3 gates the far-seek cell alone. A cell where the host saturates (every process's CPU over the cell's wall time above 3.5 of the 4
cores) claims nothing. A cell whose intervention (T1 to T3) fails claims nothing. Nothing here is about a phone.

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
  pattern `media\.(?:sw|hw)?codec` of `lab/devices/hwclip.py` on `claude/element-codec-cpu`, fixed by ELEMENT-CODEC-CPU). So the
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
