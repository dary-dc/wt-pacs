# The memory window's size: memory traded for the wait on a step back

The question (the owner, 2026-12-06): the window is memory traded for latency; in numbers, what does each size buy on a step
or a scroll back, where is the sweet spot per device and its memory, and what does a series larger than the budget give up?
The window's rules (rank 2, N-memory) are `docs/design/window.md` on `claude/window-v1`, not on `main`; this page is the
section that page asks for, kept here, the client's evidence, until it merges.

Labels: **source** (quoted), **read in code**, **derived** (arithmetic on the inputs named), **theory**, **measured**.

## 1 · What sets the trade (theory and sources, written 2026-12-07 before any row)

### 1.1 · What the window holds today (read in code, `main` `ab2cc0fb0`)

* `client/view/controller.js` `VIEW_MEMORY = 256 * 2 ** 20` and `memoryWindow`: W = ⌊256 MiB ÷ (width × height × channels ×
  one byte at 8 bits or in colour, else two)⌋ frames. The same on every device: `navigator.deviceMemory` is read only by the
  visit report (`client/viewer/visit-report.js`), never by the window.
* At G = 1 the want is `wantFrom`: the current frame, then `c + d`, `c − d` for d = 1, 2, … until W, so W − 1 frames split
  ⌈(W − 1)/2⌉ ahead and ⌊(W − 1)/2⌋ behind (*derived*), whichever way the reader moves. At G > 1 the store holds whole groups:
  the ⌊W ÷ G⌋ nearest, **at least two** (its own and the neighbour toward the reader's direction), and its budget is
  `max(W, 2G)`, so at G = 16 the floor is 32 frames, 545 MB on `dbts_b1`, over 256 MiB (*derived*).
* A frame let go is read from the device's store (OPFS) and decoded again; at G > 1 a frame k-th in its group (k from 1) needs
  k decodes, one decoder in turn (AV1 inter frames; `docs/client/evidence/revisit-cost.md` §1).

### 1.2 · The wait a step back costs (derived from measured parts)

A step back of d slices from the reader at c:

* **held** (d within the tail behind): the paint alone, 24–25 ms on a 4-vCPU cloud host (*measured*, `revisit-cost.md` §2);
* **not held**: the store's read (7–15 ms there) + k decodes of t each + the paint, k = 1 at G = 1, k = the frame's place in its
  group at G > 1 (mean (G + 1)/2: 4.5 at G = 8, 8.5 at G = 16). t on that host 227–252 ms; on the round's phone 48–173 ms a frame
  (*measured*, `docs/design/delivery.md` §2, one phone, two measures).

At G = 1 the tail behind is 7 frames at W 15 and 3 or 4 at W 8 (*derived*: `wantFrom`'s order with the store's farthest-first
eviction, which drops a frame behind before one ahead at the same distance). So the tail behind, in frames, is the whole trade: **a step back within it costs a paint, past it 1 decode at G = 1 and up to G
decodes at G > 1** (*derived*). At the phone's ~134 ms a decode (*measured*, one phone; `claude/window-v1` `docs/design/window.md` §The experiences, today
and proposed), a step past the tail waits ~0.15 s at
G = 1, ~0.6 s on average at G = 8 and ~1.2 s at G = 16, up to 1.1 s and 2.2 s (*derived*). A scroll back at a pace p stalls where
the decoders' rate falls under p; at G = 1 three decoders decode ~22 a second on that phone (*measured*, the same page), over the 9.4 a second
of a reader (*derived*, the window's rules), so at G = 1 the tail matters for single steps and bursts, not for a steady scroll
(*theory*); at G > 1 every group entered backwards costs its whole decode before its last frame shows.

### 1.3 · The frames a budget buys (derived)

Decoded bytes a frame s_d = width × height × 2 (all these are 10–14-bit). The view is limited to AV1 level 5, 8 912 896 samples
(`scripts/demo-series.sh`), so the largest planes have **no view**: only exact HTJ2K frames.

| series (planes × matrix) | s_d | 256 MiB | 512 MiB | 1 GiB | 2 GiB | whole series |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `dbts_b1` (50 × 2560×3328; Hologic 3Dimensions' standard plane, 66 planes in NHSBSP's table) | 17.0 MB | 15 | 31 | 63 | 126 | 852 MB (66: 1.12 GB) |
| GE Pristina (145 × 2394×2850, 0.5 mm planes) | 13.6 MB | 19 | 39 | 78 | 157 | 1.98 GB |
| Siemens Revelation (61 × 2816×3584; over level 5: exact only) | 20.2 MB | 13 | 26 | 53 | 106 | 1.23 GB |
| Hologic large paddle (3328×4096 at 70 µm; over level 5: exact only; planes not sourced) | 27.3 MB | 9 | 19 | 39 | 78 | 1.9 GB at 70 planes (*assumed* count) |

Matrices and plane counts: PREVIEW-MODEL-GENERAL's sources, quoted in `docs/queue/PREVIEW-MODEL-GENERAL.md` on
`claude/work-ledger` (NHSBSP evaluations, 2014–2019). So at 256 MiB the reader of a 145-plane volume holds 13 % of it; no budget a
phone can grant holds a full-thickness DBT volume whole (*derived*): **a series larger than the budget always exists**.

### 1.4 · What a page can read of the device (sources)

* W3C Device Memory (Discontinued Draft, 20 October 2026), §2: "Let lowerBound be 2 to the power of power." "Let upperBound be 2
  to the power of |power + 1|." "If physicalDeviceMemory − lowerBound ≤ upperBound − physicalDeviceMemory, then deviceMemory's
  value is lowerBound." "Let minimumLowerBound be an implementation-defined minimum bound." "Let maximumUpperBound be an
  implementation-defined maximum bound." §5: "the reported value is rounded to a single significant bit".
  https://www.w3.org/TR/device-memory/
* Chromium, *Intent to Ship: Update Device Memory API limits* (blink-dev, 19 Jan 2026): "Android: 2, 4, 8"; "Others: 2, 4, 8,
  16, 32"; "Replacing the old values of 0.25, 0.5, 1, 2, 4, 8 which have grown outdated."; "the upper bounds are not planned to
  be increased (yet) on Android since >8GB RAM is still rare for mobile devices."; "Shipping on Android 146".
  https://mail-archive.com/blink-dev@chromium.org/msg15601.html
* caniuse (read 2026-12-07): Chrome "✅ 63 - 157: Supported", Chrome for Android "✅ 158: Supported", Samsung Internet "✅ 8.2 - 30:
  Supported"; Firefox "❌ 2 - 160: Not supported"; Safari and Safari on iOS "❌ … 27.2: Not supported".
  https://caniuse.com/mdn-api_navigator_devicememory

So (*derived*, by the spec's rounding as quoted): a 4 GB phone reads 4; **a 6 GB phone reads 4** (6 − 4 ≤ 8 − 6 takes the lower);
8 GB reads 8; **a 12 GB phone reads 8** (Android's cap); a phone whose kernel sees less than its label (the round's S23, sold
as 8 GB, `MemTotal` 7 242 452 kB = 6.9 GiB, *measured*) still reads 8. Firefox and Safari read nothing.

### 1.5 · How much a phone's tab may hold before it is killed (sources and the rounds)

* Android's `lmkd` (https://source.android.com/docs/core/perf/lmkd): "monitors the memory state of a running Android system"
  and kills "the least essential processes"; its swap threshold `ro.lmk.swap_free_low_percentage` defaults to 20 on
  high-performance devices and 10 on low-RAM ones. No fixed per-tab limit is documented: the kill follows the whole phone's
  pressure, so what a page may hold depends on what else runs (*theory*).
* Chromium's `docs/memory/oom.md`: the sandbox "enforces a maximum per-process memory limit" on "some process types (e.g.
  Renderers) and on most platforms", values not given.
* **The rounds (measured, one phone)**: phone round 2 (Galaxy S23, Android 16, Chrome 157, 6.9 GiB RAM and 12 GiB swap) lost the
  renderer twice, at 7 591 and 6 185 MiB of renderer RSS + swap, the phone's swap 9.3 and 7.7 GB used, 771 and 1 256 MiB
  available (`docs/queue/ROUND2-MEMORY-READ.md` item 5). Those loads held a 256 MiB window of shared buffers no collection
  freed; the store's own bytes were a small share (item 3). A load holding the whole 852 MB series sat at ~1.5 GB (item 2).
  No renderer was lost while the store held 852 MB of frames (*measured*, cell 3, 32 pairs).
* **The kills' mechanism** (*derived from code*, the frame count not recorded; ROUND2-MEMORY-READ item 3): "the cine plays the
  series for 10 s idle and 10 s busy, so a window under the series slides and each frame outside it is fetched and decoded into a
  new `SharedArrayBuffer`; V8 counts a shared backing store as 0 external memory [...], so frames the window drops wait for a
  collection nothing triggers." The 1.5 GB above is a load that held the whole series and never slid: **no sliding window has
  been measured without a kill or a pile-up on a phone.**
* **`main` has since changed that mechanism** (*read in code*, `ab2cc0fb0`): `client/decode/frame-buffer.js`, "A decoded frame's
  memory: an `ArrayBuffer` the decoder transfers, or under the lab's `pixels: "shared"` a `SharedArrayBuffer`"; `docs/client/design.md`:
  "*2026-12-03*: on `claude/memory-churn` transferred frames are the default and `pixels: "shared"` the lab's old arm". On a cloud host
  this held (*measured*, `navigation-memory.md` §7.1, headless Chromium, W 15 of `dbts_b1` sliding under a 90 s cine, 3 rounds):
  transferred frames, 884–901 decodes, peaked at 848–1 002 MiB of renderer PSS, against 5 036–9 141 MiB with shared frames.
  **Not measured on a phone**, nor at a window of 512 MiB or 1 GiB.

### 1.6 · The rule to test (theory, provisional)

**Budget = deviceMemory × 128 MiB, at least 256 MiB, at most 1 GiB; 256 MiB where the browser reads nothing**, in whole
groups. That is: 4 and 6 GB phones 512 MiB, 8 and 12 GB phones 1 GiB, desktops
1 GiB, Firefox and Safari 256 MiB. Why these numbers: 1 GiB is under a sixth of the measured phone's RAM and under the 1.5 GB a
whole-series load reached there without a kill; 128 MiB a GB keeps a 4 GB phone at an eighth (*theory*, not measured on a 4 or
6 GB phone). What it gives up on a larger series: §1.2's wait on every step past the tail and never a frame fetched twice (the
store keeps it). That it never gets the tab killed is **theory, not measured for a sliding window**: it rests on transferred
buffers being collected (§1.5), and the only phone kills seen came from a sliding window of shared buffers. A tail behind the
reader of at least one group at G > 1 would be a **second change**, in `nearestGroups`, which after a forward walk keeps the
reader's group and the one ahead (*read in code*, `controller.js` `nearestGroups`, `toward`); it is not part of the rule
measured here. §3 measures the latency side on a cloud host.

## 2 · Protocol, pre-registered 2026-12-07 by the session that runs it, before any row

**Fixtures**: `dbts_b1-q8-g1`, `-g8`, `-g16` (AV1 views of `dbts_b1` at Q 8, 50 frames; G 16 made for this row with
`lab/av1/tools/ingest_coded.py --lossy 8 16`), each with its exact series, served by `series-server` on loopback (no relay:
the cells read the device's store, never the wire). **Host**: one 4-vCPU cloud container, headless Chromium, software AV1
decode in WebCodecs, a software GPU; the browser and servers pinned to three cores.

**The lever**: the served `controller.js` with `VIEW_MEMORY` set to W × 17 039 360 B (W frames of `dbts_b1`), the lab's one
edit beside the stamps revisit-cost already adds. Nothing in the product changes.

**One visit** (a fresh browser, an empty store): open at 0, wait for the fill; walk forward to 35, one step each 150 ms after
its paint; wait 3 s; **cell B**: one step back to 25 (d = 10), timed to its draw; step to 35, wait 3 s; **cell S**: scroll
back 34 → 0, one step each 100 ms after the last paint (10 a second, about the reader's 9.4). A step **stalls** when its frame
was not decoded before the step.

**Arms**: W = 8, 15 (today), 30, 50 frames (136, 256, 511, 852 MB), and W = 15 again as the A/A, interleaved by `lab/order.mjs`'s
Williams square within each G; G nested in the round. 6 rounds.

**Predictions** (*theory*, §1.1–1.2): B held (a paint) at G 1 for W ≥ 21 (30, 50), at G 8 for W ≥ 24 (30, 50: frame 25 is in
group 3, the third nearest), at G 16 only at W = 50 (group 1, the third); not held it costs about 1 decode (G 1), 2 (G 8: 25 is
the 2nd of 24–31), 10 (G 16: the 10th of 16–31). S: G 1 no stalls at any W (the decoders outrun 10 a second); G 8 and 16 stall
once per group entered past the tail, each about a group's decode, fewer as W grows, none at 50.

**Rule**: medians with p10 and p90; two arms differ when their ratio of medians lies outside 1 ± max(0.10, the A/A's |ratio − 1|
in that G). Every row kept; a visit with an error is kept, marked, not counted.

**Scope**: one cloud host, one volume, software decode; the latency curve's shape and the step counts, not a phone's times. The
phone's cell is §4.

## 3 · Results, 2026-12-07, cloud (*measured*)

**Fixtures and where the host saturates.** One 4-vCPU cloud container (Xeon 2.10 GHz, 15 GB): the browser and the series servers
pinned to three cores; headless Chromium, WebCodecs' software AV1 decode, a software GPU; `dbts_b1-q8-g1`, `-g8`, `-g16` (50 ×
2560×3328, 23.2–23.5 MB each), the store (OPFS) local, no link. During a refill three decoders share three cores with the page and
the servers: the host is CPU-bound there, so every decode time is this host's, none a phone's. 6 rounds, 90 rows, none with an
error. Raw rows [`cloud-2026-12-07.jsonl`](../../../lab/window-size/rows/cloud-2026-12-07.jsonl), summary
[`summary-2026-12-07.txt`](../../../lab/window-size/rows/summary-2026-12-07.txt) (`lab/window-size/summary.mjs`).

Median [p10 p90], 6 visits a cell. *Held*: the step's frame was decoded before the step. *Stalls*: steps of the scroll back
(34 → 0, 10 a second) whose frame was not decoded before the step.

| G | W (MB) | step back 10: wait ms | held | its decode ms | scroll back: stalls a pass | time stalled a pass, ms |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 8 (136) | 301 [257 339] | 0/6 | 264 | 0 [0 1] | 0 [0 34] |
| 1 | **15 (256, today)** | 306 [262 337] | 0/6 | 265 | 0 | 0 |
| 1 | 15, A/A | 336 [270 365] | 0/6 | 289 | 0 | 0 |
| 1 | 30 (511) | **29** [26 38] | 6/6 | — | 0 | 0 |
| 1 | 50 (852, the series) | **22** [21 25] | 6/6 | — | 0 | 0 |
| 8 | 8 (136; held 16, the two-group floor) | 499 [400 530] | 0/6 | 376 | 2 [1 3] | 123 [35 313] |
| 8 | **15 (256, today; held 16)** | 451 [430 481] | 0/6 | 334 | 1 [1 3] | 112 [39 344] |
| 8 | 15, A/A | 503 [421 560] | 0/6 | 382 | 0 [0 2] | 0 [0 153] |
| 8 | 30 (511) | **24** [24 26] | 6/6 | — | 0 | 0 |
| 8 | 50 (852) | **27** [24 29] | 6/6 | — | 0 | 0 |
| 16 | 8, 15, 15 A/A, 30, 50 | 24–28 | 6/6 each | — | 0 (one stall of 146 ms in 30 passes) | 0 |

**The A/A**: |ratio − 1| of the step back's medians 0.098 (G 1), 0.115 (G 8), 0.036 (G 16): tolerance ±0.10, ±0.115, ±0.10.
**Comparisons against today's W 15**: W 30 and 50 differ at G 1 (×0.095, ×0.072) and G 8 (×0.053, ×0.060); W 8 does not
(×0.98 at G 1, ×1.11 at G 8, inside ±0.115), **by construction, not as a finding**: at G 1 the step back of 10 lies past both
W 8's tail (3 or 4) and W 15's (7), so both cost one decode; at G 8 the store's two-group floor makes W 8 and W 15 the same
16 frames (§1.1). The cell cannot tell W 8 from W 15. The scroll's stalls at G 8 are too few to compare by the rule (the A/A's own
median is 0 against W 15's 1); what the rows show is that W ≥ 30 had none in 24 passes and W ≤ 15 had 0 to 3 a pass, 0.03 to
0.34 s in all.

**Predictions.** G 1 and G 8 as predicted: held from W 30, a paint (22–29 ms); not held, one decode at G 1 (wait 301–336 ms) and two
at G 8 (451–503 ms, the target's own decode 334–382 ms after its group's first). The G 1 scroll did not stall at any W, as predicted.
**G 16's prediction is refuted**: the step back was held at every W. Why (*read in code*, `controller.js` constructor): at G > 1 the
store's budget is `max(W, 2G)` = 32 frames, and at slice 35 the want is groups 32–47 and 48–49, **18 frames**, since the series' last
group has 2; the store lets go only past its 32, so it kept the 14 nearest frames behind, 18–31, slice 25 among them. So the cell
measured the end of a 50-slice series, not a G 16 window in the middle of a long one; there §1.1 still holds (two whole groups, a
tail of 0 to 15 frames) and is **not measured here**.

## 4 · The phone's cell (written, not run)

The same visit and arms on the owner's phone (Galaxy S23, 8 GB, Chrome; its link the laptop's Wi-Fi, the host the laptop), G 1
and 8, W 8, 15, 30, 50 and 63 (1 GiB, the whole of `dbts_b1` held, to read the renderer's memory) and the A/A, 4 rounds: 48
visits, about 31–34 min of the phone at the 2026-12-07 headless dry run's 39–42 s a visit (*measured*, the 15 s exit wait and the
5 s blank included), more by the phone's slower decode, not known before the run (*derived*; *corrected 2026-12-07*, *was*: "W 15,
30 and 50 and the A/A, 4 rounds (about 40 min of the phone, from the cloud's 21 s a visit [...]); plus W 63", W 8 not named and
neither the exit wait nor W 63 counted). Each visit records
beside the waits the renderer's PSS and RSS by its process id at the end of the scroll and 5 s after `about:blank`, and
`navigator.deviceMemory`. `lab/window-size/run.mjs` drives the phone over DevTools (`CDP=`, `HOST=`, the store cleared each
visit) and, from 2026-12-07, reads that renderer as this paragraph asks: the visit's renderer is the one whose CPU time grew most
over the visit, read as each DevTools renderer's `/proc/<pid>/stat` through `adb shell` (Android mounts `/proc` `hidepid`, so
the browser's own `SystemInfo.getProcessInfo` may read 0 for every renderer, *theory from source*; the shell user reads it), the
row an `error` when no renderer grew or the winner's growth is under twice the runner-up's (`lab/window-size/renderer.mjs`,
tested, mutated; *corrected 2026-12-07*, *was*: DevTools' CPU time, the first renderer winning a tie with no error), its PSS and, where
Android prints it, its RSS are its own lines in `dumpsys meminfo`'s "by process" sections (`lab/window-size/meminfo.mjs`, tested
on both summary formats, AOSP's, not yet an S23's), read after the scroll and 5 s after `about:blank` (a renderer gone by then
reads null); a failed `adb` call makes the row an `error`. After each visit it waits up to 15 s for that renderer to exit and
records how long (`rendererExitMs`, null if it stayed): in the headless dry run one renderer served every visit of a G and
stayed, so a reading there includes what the renderer kept from the visit before, and 5 s after `about:blank` the PSS had not
fallen (`window-size-phone-dry-pid-2026-12-07/`). `lab/window-size/adb-dry.py` stands in for `adb` in a dry run, from
`/proc`. (*Corrected 2026-12-07*, before any phone row. *Was*: "drives a local Chromium only; the phone
needs revisit-cost's CDP path (`CDP=`, `HOST=`, the store cleared each visit), owed by the row that prepares the next phone
round"; the first phone path then read the largest `sandboxed_process` line of the whole `dumpsys meminfo`, once.) What only the phone can say:
the decode's share on its decoder (the 0.15–1.2 s of §1.2), and whether 1 GiB of frames held stays clear of the kills of §1.5.

W 63 holds the whole of `dbts_b1` (852 MB), so nothing slides: a pass says nothing of a window that slides, the case of §1.5's
kills and of the rule on any series larger than its budget. So the cell adds a **sliding arm, pre-registered 2026-12-07 before any
phone row** (WINDOW-SIZE-TRADE-FIX):

* **S-transfer**: G 1, W 30 (511 MB) on `dbts_b1`, the product's default (transferred `ArrayBuffer`s); after the fill, scroll
  0 → 49 → 0 at 10 steps a second, 10 passes (about 100 s), so each one-way pass lets go of and decodes again about 20 frames.
  Renderer PSS and RSS + swap by its pid at the end of every pass and 5 s after `about:blank`; frames decoded after the fill and
  bytes allocated by `frameBuffer` per pass; `navigator.deviceMemory`; logcat kept whole and
  `adb shell dumpsys activity exit-info com.android.chrome` read after the arm. 2 visits, each in a fresh renderer.
* **S-shared**, the positive control: the same with `pixels: "shared"`, 1 visit, last in the cell (it may get the renderer killed).
* **Prediction** (*theory*): S-transfer flat, its last pass's RSS + swap within 10 % of its first pass's and under the 1.5 GB of a
  whole-series load, no renderer lost; S-shared growing pass after pass, as cell M did. **Refuted** if S-transfer grows more than
  10 % from pass 1 to pass 10 or loses its renderer: then the transferred buffers do not free the slide, and the rule's 1 GiB on a
  series larger than it is unsafe until the leak is found. If S-shared does not grow, the cell cannot see the mechanism and says so.
* **Built 2026-12-07** (WINDOW-SLIDING-ARM, `lab/window-size/run.mjs`, `ARMS=S-transfer,S-transfer,S-shared` at `GS=1`): a pass is
  one 0 → 49 → 0 at the scroll's pace, 100 ms after each paint; per pass the renderer's PSS (`dumpsys meminfo`) and VmRSS + VmSwap
  (`/proc/<pid>/status` through `adb`), and the frames decoded and bytes delivered since the pass began, counted where the view
  worker takes each frame (`lab/window-size/served.mjs`, tested against a planted count; one delivery is one `frameBuffer`
  allocation, a mismatch's second decode not counted); each visit in its own DevTools context, so a new renderer, `fresh` recorded.
  Its dry run (headless over DevTools, *measured*, no phone number; `window-size-sliding-dry-2026-12-07/`): 40 decodes a pass, flat
  S-transfer (÷ 0.97, ÷ 0.87), and S-shared up to 2.9 GB at pass 3 then collected, ÷ 0.75 at pass 10. So the cell also reads
  **each arm's peak**: S-shared seen growing means its peak over passes 1–10 above S-transfer's by more than 10 % (*added 2026-12-07*,
  before any phone row; the refutation of S-transfer stands as written). Phone time: about 7–8 min (*measured* 439 s here for the
  three visits, more by the phone's decode, not known); after cell 11, on its ports (8770 reverse; UDP 4433, 4434):

      adb logcat -c
      CDP=http://127.0.0.1:9222 HOST=$HOST TREE=. DIR=$SERIES SET=dbts_b1 GS=1 ARMS=S-transfer,S-transfer,S-shared \
        OUT=$ROWS/window-sliding-$(date -u +%F).jsonl NODE_PATH=$(npm root -g) node lab/window-size/run.mjs
      node lab/window-size/summary.mjs $ROWS/window-sliding-*.jsonl
      adb logcat -d > "$ROWS/window-sliding-logcat.txt"
      adb shell dumpsys activity exit-info com.android.chrome > "$ROWS/window-sliding-exit-info.txt"

* **Not testable here**: the 1 GiB budget itself sliding needs a series over 63 frames of `dbts_b1`'s size; no such fixture is in
  the lab. Owed with the next fixture (a 145-plane volume, §1.3).

## 5 · Verdict and its scope

*Measured on one cloud host, one 50-slice DBT volume, software decode; theory past that.*

* The trade is a step, not a curve: a step back costs a paint while its frame lies in the tail behind the reader and one
  frame's decode chain past it (G 1: one decode, G 8: up to eight). On this host, 300 ms (G 1) and 450–500 ms (G 8, a frame
  second in its group) against 22–29 ms held. Size matters only as the tail it buys: W frames hold about W/2 behind at G 1, and
  whole groups at G > 1.
* Today's 256 MiB (W 15 on `dbts_b1`) holds 7 behind; doubling it (W 30, 511 MB) held every step back of 10 and every scroll at
  10 a second with no stall at G 1 and G 8; the cell **could not tell W 8 from W 15**: the step back of 10 lies past both tails at G 1, and at G 8 the floor of two
  groups makes them one store of 16. By §1.2 (*derived*, not measured), a step back of 4 to 7 slices at G 1 is a paint at W 15
  (~25 ms) and a decode at W 8 (~300 ms on this host, ~0.15 s at the phone's 134 ms): halving the window is not free.
  (*Corrected 2026-12-07*, WINDOW-SIZE-TRADE-FIX, B1. *Was*: "halving it (W 8) changed nothing measurable at G 1 or G 8 (G 8's
  floor of two groups holds 16 anyway).")
* **The rule, provisional until the phone's cell**: budget = `navigator.deviceMemory` × 128 MiB, at least 256 MiB, at most 1 GiB;
  256 MiB where it reads nothing (Firefox, Safari). On `dbts_b1`: 4 and 6 GB phones 512 MiB (31 frames, a tail of 15, what W 30
  measured), 8 and 12 GB phones and desktops 1 GiB (63 frames: the whole 50). On a 145-plane GE volume 1 GiB holds 78 planes, a
  tail of ~38; what it gives up past the tail is §1.2's wait per step and never a second download (the store keeps every frame). "Never
  a kill" is *theory, not measured for a sliding window*: round 2's kills came from a sliding window of shared buffers, `main`
  now transfers `ArrayBuffer`s (§1.5), and §4's sliding arm tests it before the rule ships. Nothing built: a product change would
  be `memoryWindow` reading `deviceMemory`, a one-line rule, with its interleaved timing against its parent and the phone's memory
  cell before it ships; a tail of at least one group at G > 1 would be a second change, in `nearestGroups`. (*Corrected
  2026-12-07*, B2 and N2. *Was*: "never a second download (the store keeps every frame) and, by theory, never a kill. Nothing built:
  a product change would be `memoryWindow` reading `deviceMemory`, a one-line rule [...]".)

## In plain words

The viewer keeps a number of decoded slices in memory around the one you are looking at; today it is 256 MB on every device,
15 slices of the test volume, about 7 behind you and 7 ahead. Going back to a slice still in memory takes about 25 ms, just
the drawing. Going back to one that was let go means reading it from the phone's storage and decoding it again: about 0.3 s on
the test machine when every slice is its own picture, and about half a second when slices are coded in groups of 8, because
the decoder has to rebuild the slices before it in the group. So more memory buys exactly one thing, a longer stretch behind you
where going back is instant; on the test volume doubling the memory to about 500 MB removed every wait we measured. Halving it looked free, but
only because the test stepped back 10 slices, farther than either size reaches; by the arithmetic, stepping back 4 to 7 slices
would be instant with today's memory and cost a decode (about 0.3 s here, 0.15 s on the phone) with half of it. The browser tells a page roughly how much memory the phone has (Chrome only, rounded to 2, 4 or 8 GB on
phones), so the proposal is to give 128 MB per GB it reports, between 256 MB and 1 GB: 512 MB on small phones, 1 GB on 8 GB phones
and desktops, which holds this whole volume. Bigger volumes will always exist (a 145-slice one needs about 2 GB); for them the
cost of a small window is a wait when you step back further than it reaches, never a slice downloaded twice. Whether 1 GB is safe
from the phone killing the tab is still a prediction: the two kills we saw came from a window sliding along the series with an
older kind of memory buffer that the browser was slow to free; the product now uses the other kind, which should be freed, and the
phone test gets a sliding case (with the old buffers as a control) to check it before anything changes. (*Corrected 2026-12-07*:
this paragraph said halving the memory "changed nothing" and was silent on the kills.) One prediction
failed: with groups of 16 the test position sat near the end of the volume, where the last group is short, so everything was
still in memory; the middle of a long volume was not measured. All numbers are from one cloud machine without a GPU; the phone's
version of the test is written for the next phone round.
