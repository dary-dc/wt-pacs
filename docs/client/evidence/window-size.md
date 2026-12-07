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

So the tail behind, in frames, is the whole trade: **a step back within it costs a paint, past it 1 decode at G = 1 and up to G
decodes at G > 1** (*derived*). At the phone's ~134 ms a decode (*measured*, one phone), a step past the tail waits ~0.15 s at
G = 1, ~0.6 s on average at G = 8 and ~1.2 s at G = 16, up to 1.1 s and 2.2 s (*derived*). A scroll back at a pace p stalls where
the decoders' rate falls under p; at G = 1 three decoders decode ~22 a second on that phone (*measured*), over the 9.4 a second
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

### 1.6 · The rule to test (theory, provisional)

**Budget = deviceMemory × 128 MiB, at least 256 MiB, at most 1 GiB; 256 MiB where the browser reads nothing**, in whole
groups, the tail behind the reader at least one group. That is: 4 and 6 GB phones 512 MiB, 8 and 12 GB phones 1 GiB, desktops
1 GiB, Firefox and Safari 256 MiB. Why these numbers: 1 GiB is under a sixth of the measured phone's RAM and under the 1.5 GB a
whole-series load reached there without a kill; 128 MiB a GB keeps a 4 GB phone at an eighth (*theory*, not measured on a 4 or
6 GB phone). What it gives up on a larger series: §1.2's wait on every step past the tail, never a frame fetched twice (the
store keeps it) and never a kill (*theory*). §3 measures the latency side on a cloud host.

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
