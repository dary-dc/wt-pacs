# Protocol C's harness: the element against our path, in the product's page

The protocol is `claude/us-element:docs/design/us-element.md` §7.4 at `130618eaf` (pre-registered 2026-12-08, reviewed). This directory runs
its cells P2 (measures 1 and 2) and S2 (measure 3) in the product's own page, both paths behind one switch (`?play=element`,
`docs/design/us-element-play.md`), on any Chromium Playwright drives: headless in the cloud (the dry run), and the phone's Chrome
through the device kit later.

```bash
ingest/tools.sh                                           # the ingest's coders, once
cargo build --release -p series-server -p pack-series
lab/element/paths/series.sh OUT                           # each set's exact series and its views SET-e8, SET-e16 (4:2:0, Q 8)
NODE_PATH=$(npm root -g) node lab/element/paths/race.mjs OUT ROWS.jsonl [--rounds N] [--sets a,b] [--arms E,O-hw,O-sw8,O-sw16]
node lab/element/paths/read.mjs ROWS.jsonl                # a line per run and fixture
node lab/element/paths/read.test.mjs                      # the reader's claims, in the gate
NODE_PATH=$(npm root -g) node lab/element/paths/url.mjs    # ?play=element-url through the web image's nginx over HTTP/3, in the gate (docker)
NODE_PATH=$(npm root -g) node lab/element/paths/bench.mjs OUT ROWS.jsonl --rounds 2   # US-ELEMENT-BENCH: O, E, U from web.mjs's nginx; root (tc on lo)
node lab/element/paths/bench-read.mjs ROWS.jsonl          # its cells by docs/design/us-element-bench.md §2's rule
```

**Arms.** E: `?play=element`. O-hw: our path, WebCodecs asked `prefer-hardware` (`?opts={"acceleration":…}`; the dry run asks
`no-preference`, `HW=` names another). O-sw8: our path as the product runs it (`prefer-software`). O-sw16: the same on the G 16
view. Each fixture opens a fresh view served by `scripts/demo-pair.sh`; each run is a fresh browser; each arm runs twice a
round, mirrored (`lab/order.mjs`), its two runs its A/A spread.

**One definition a measure.** The page is driven through `?paths=1` (`lab/viewer/hooks.js`), the same calls for every arm.

1. *First picture*: the page's first rendering step once frame 0 is shown, from the view's connect (`issuedAt`). Both arms end
   on the view's `shown` event: ours when the view worker painted it, the element's when the canvas over the paused video was
   painted from the video's own frame 0 (`client/view-element/element-page.js`). The protocol's start, just before the first byte is
   handed over, is the connect here: the same point for both arms, E's `MediaSource`, its `sourceopen` and init segment made
   after it as our decoder is (the build's review, 2026-12-08). The element's modules load before it, with the page: not timed.
2. *On time*: per loop, frames 1 … n−1; presentation is ours the first rendering step at or after the paint's end, the
   element's the callback's `expectedDisplayTime`; on time by the loop's anchor plus i/fps plus P, the anchor the median of
   presentation minus i/fps over the loop (the protocol review's M3). Two of our paints before one step: the earlier is not
   shown (M2). The element's frames with no callback are counted late in the low bound and on time in the high (M1).
3. *Steps*: paused, from frame 0, every frame forward, every frame back, then seeded jumps (at most 63, 63 and 64); each from
   the call to the first rendering step after the view's `shown` for that frame; median, 90th percentile, n, the share over
   1.3 P, and moves never seen in 3 s.

**Not here.** Measure 4 (CPU and PSS) and 5 (energy) read the phone (`docs/decode/hardware.md` §24 on `claude/hardware-table`,
§5.1's readers); cell T needs the phone's screen recorder; the protocol's mutants (a 40 ms wait in every fourth paint of ours,
E without frame 7's fragment, our window at 2 frames, frame 37 numbered 38) are each owed before its cell counts. The headless
dry run claims nothing about a phone: software decoders, SwiftShader, no display but Chromium's own rendering steps.

## The phone

Added 2026-12-09. Cells P2 and S2 (measures 1 to 3) on the phone's Chrome through DevTools, as the run card's cells 7 to 12
reach it: the page and its metadata over `adb reverse`, the series over the Wi-Fi to this machine's address (`DIAL`, the
firewall's 4433–4444/udp open), the phone on USB. Each run is a fresh Chrome (`am force-stop`, then started again: `RESTART`);
each fixture a new tab with the origin's storage and Chrome's HTTP cache cleared first. `--phone` streams the device log a run
(`ROWS.jsonl.r<round>k<run>.logcat.txt`) and records the battery's °C each fixture; the reader names the AV1 decoder each row got
from the log (hardware only if no software decoder was named in its span) and marks a row whose page was ever hidden void.

**Planted faults, before the cell counts** (protocol C's P2 mutants), served by the harness's request routing in place of the
product's module, never in the product: `--plant slow`, a 40 ms wait before every fourth paint of ours (`client/view/clock.js`),
must cost our loops 2–3 at least 15 points of frames on time against the cell's clean rows of the same arm and set; `--plant drop7`,
the element without frame 7's fragment (`client/view-element/element.js`; at G 8 the last of its group), must show frame 7 in no loop.
`read.mjs --planted` exits 1 unless every planted row reads its fault; a plant never served voids its row. Not built: S2's mutant
(our window at 2 frames: the run waits for the clip held, which it never is) and cell T's (the screen's own record); measures 4
(CPU, PSS) and 5 (energy) are read by the device kit, not here.

```bash
# The laptop, in a worktree of this branch, once (§ the top of this page): the coders, the servers, the series, the client's WASM.
ingest/tools.sh && cargo build --release -p series-server -p pack-series && client/transport/wasm/build.sh
client/decode/wasm/fetch_openjph.sh && client/decode/wasm/fetch_xxh3.sh
lab/element/paths/series.sh "$SERIES"                           # PYTHON a venv of ingest/requirements.txt
# The sitting: Chrome closed, charging, Do Not Disturb, stay awake, power saving off.
adb forward tcp:9222 localabstract:chrome_devtools_remote && adb reverse tcp:8765 tcp:8765
export CDP=http://127.0.0.1:9222 DIAL=$HOST HW=prefer-hardware NODE_PATH=$(npm root -g)
node lab/element/paths/race.mjs "$SERIES" "$ROWS/paths-slow.jsonl" --phone --plant slow --arms O-sw8 --sets uscine_crc1
node lab/element/paths/race.mjs "$SERIES" "$ROWS/paths-drop7.jsonl" --phone --plant drop7 --arms E --sets uscine_crc1
node lab/element/paths/read.mjs "$ROWS/paths-drop7.jsonl" --planted drop7        # must print "caught on every row"
node lab/element/paths/race.mjs "$SERIES" "$ROWS/paths.jsonl" --phone --rounds 3   # P2 and S2: 24 runs
node lab/element/paths/read.mjs "$ROWS/paths-slow.jsonl" --planted slow --against "$ROWS/paths.jsonl"   # must print "caught"
node lab/element/paths/read.mjs "$ROWS/paths.jsonl" > "$ROWS/paths-read.tsv"
adb forward --remove tcp:9222; adb reverse --remove tcp:8765
```

A plant missed, a hidden row or an O-hw row whose decoder is not hardware is reported as such, not read past. The dry run of this
mode (`rows/phone-dry-2026-12-09/`, `read.txt`) ran it against a local headless Chromium through `local-chrome.sh` and `adb`
replaced by `stub-adb`: it checks the harness's code, never a phone.

## The demo: three arms on one clip

Added 2026-12-09, for showing the difference, not for measuring it. One clip's view (`SET-e8`) opened three ways, each named
first on the status line (the incumbent has no name there: its routes read `webcodecs`):

| arm | link | what plays | what steps, scrolls and jumps | while playing, the label |
| --- | --- | --- | --- | --- |
| ours (the incumbent) | `/` | our decoder (WebCodecs, software), our clock, our painter | the same, from the frames held | *AV1 view* |
| the element plays | `/?play=element` | the browser's video element, on its own clock | seeks of the paused video, the picture copied onto our canvas | *AV1 video · not checked* |
| the element for everything | `/?play=element-seek` | the paused video, sought a frame a period by our clock (`us-element-exact.md` §4, D) | as `?play=element` | *AV1 video · not checked* |

Paused, the two element arms are alike: the canvas over the video holds the paused frame, window and level apply, *lossless*
fetches the exact frame. Playing, the element arms show the video as coded (no window, no check); a slice shown exact is
never sought, and under `element-seek` it is drawn exact on the canvas when the clock reaches it.

```bash
# Once, in a worktree of this branch (§ the top of this page): coders, servers, the client's WASM, the clip's series.
ingest/tools.sh && cargo build --release -p series-server -p pack-series && client/transport/wasm/build.sh
client/decode/wasm/fetch_openjph.sh && client/decode/wasm/fetch_xxh3.sh
lab/element/paths/series.sh "$SERIES" uscine_crc1                  # PYTHON a venv of ingest/requirements.txt
# The laptop: open the three links on http://127.0.0.1:8765 in Chrome.
scripts/demo-pair.sh "$SERIES" uscine_crc1-e8
# The phone on USB, Chrome on it: the page over adb, the series over the Wi-Fi to this machine (4433-4434/udp open).
adb reverse tcp:8765 tcp:8765 && DIAL=$HOST scripts/demo-pair.sh "$SERIES" uscine_crc1-e8   # HOST: this machine's Wi-Fi address
```

**Not on the lab host yet.** Its deploy (`lab/host/deploy.sh`) runs the image workflow's images of a commit, and that workflow
builds `claude/release-v0`'s pushes only (a manual run needs the workflow on `main`, which has none); and the deploy's page policy
(`deploy/nginx/wt-pacs.conf.template`) has no `media-src blob:`, which the video needs (§6 of the design page), so both element
arms would be refused there. Either change is the owner's: the host is held by one measuring row at a time this week.

**The dry run of the three** (2026-12-09, `rows/demo-2026-12-09.jsonl`, read in `demo-2026-12-09-read.tsv`; arm D is
`element-seek`): protocol C's harness, one round, each arm twice mirrored, on `uscine_crc1`–`3`, `ustrus_1` and `usb_cine_long`;
headless Chromium on a 4-core cloud host, software decoders and SwiftShader, P 16.7 ms; every run completed, no move unseen, no
page hidden. Function checks only (**measured**, this host; nothing about a phone): first picture O-sw8 174–292 ms, E 89–154, D
90–138; on time, loops 2–3, O-sw8 100 %, E 85–100 % (M1's bounds; callbacks missing headless), D 91–100 % with frames dropped
while a seek was in flight (`ustrus_1` 93–94 %, its 452² frames at G 8); paused steps forward, medians, O-sw8 17 ms (one P), E
and D 33–34 ms (a seek, its callback, the canvas's copy). D's paused moves are E's by construction: only its play differs.
