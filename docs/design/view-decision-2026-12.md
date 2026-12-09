# The view's decision, December 2026: ultrasound and DBT

Written 2026-12-08 from 20:30 UTC by row VIEW-DECISION-PAGE while sitting 2 ran, updated at each of its pushes; final at its end (21:27 UTC).
**Updated 2026-12-09 about 02:00 UTC** by row VIEW-DECISION-UPDATE: cell 5 repeated on `uscine_crc2` and `uscine_crc3` (sitting 3), and
VIEW-DECISION-PAGE-REVIEW's corrections F1 to F4 and its round-by-round G 8 reading folded in, each where it lands.
**Corrected 2026-12-09 about 18:40 UTC: the hardware arms' CPU is undercounted.** The kit's reader (`lab/devices/hwclip.py`, and
`lab/element/phone_play.py`, which imports it) matched the codec service with `media\.(?:sw)?codec|media\.c2|codec2`, which misses
`media.hwcodec`, the S23's process hosting the hardware AV1 decoder (named by the owner's local run of 2026-12-09; in these rows' logcat the
Codec2 registry that serves `c2.qti.av1.decoder` answers from a process no CPU row names). So every arm that decodes in hardware (cell 5's
copy and frame, cell M's E and W) left out the decoder's own CPU, and its "codec service 0" is the reader's gap, not the phone's
(*derived*). The software arms decode inside Chrome and are read whole. Known: each hardware total below is a lower bound; every gap
where software is cheaper (S against W, software against copy and frame) can only widen, so those orders and the verdict against W
stand; E against W, and E against S (+1.2 ms a frame), are not known, since the E arm's lower bound is what made it look cheapest.
Not known: the size of the missing share; no 12-08 row holds it. The one reading with the service counted is the owner's local run of
2026-12-09 on the product pages (another harness; rows kept locally): CPU per second of play, ours 705 against the element's 782 ms
(*measured*, `uscine_crc1`, 6 runs an arm), the order the other way round from cell M's E against S. The pattern is fixed on
`claude/element-codec-cpu` (`7365d4546`, with a test that fails on the old pattern); cells 5 and M need a re-run to give the share.
The lines below that this touches are marked *(undercounted)*; their numbers are kept as read.
Labels: **measured** (a phone row or a headless row), **derived** (computed here or by a reader from measured rows), **theory**,
**source**. A verdict is given only where a pre-registered rule decides it; everything else is named open. Every number is
re-read from the rows named beside it.

**Fixtures and their limits, for every phone number here.** One Galaxy S23 (SM-S911B, Android 16, Chrome 158.0.8127.107), one
laptop serving the pages over `adb reverse` (no cell timed the network), the home Wi-Fi carrying only adb in cells 1–3. Screen
brightness manual at 1 throughout (cooler than real use; both arms share it). Cells 1–2 on battery; 4, 5, 6, P, F on the
laptop's USB charge, DND, power saving off. Battery 30.8–38.6 °C over the cells (F reached 38.6 °C; heat voided M's first start).
DBT: one volume, `dbts_b1` (50 slices, Q 8). Ultrasound: three clips `uscine_crc1`–`3` (552 × 421, 21–28 frames), cell 5 on all three
(`uscine_crc2` and `-3` in sitting 3, on charger, 31.1–33.2 °C; the laptop's load 3.79 during `uscine_crc3`, which times nothing on the
laptop), cells P, F and M on `uscine_crc1` alone; cell 6 on synthetic 552 × 420 clips. No breast cine, no second phone, no Apple device, no energy reading.
Rows: `docs/phone-rows/raw/2026-12-08/` on this branch; conditions in `docs/queue/PHONE-ROUND-SITTING-1.md`, `-2.md` and `-3.md`.

## 1. The ultrasound view

### The candidates

| | the path | the exact frame's rules (Amendment 13) |
| --- | --- | --- |
| **incumbent** | WebCodecs `prefer-software` (dav1d) → planes → our painter; full-depth window and level; a digest check a frame | whole, today |
| **W** | WebCodecs `prefer-hardware` → an `RGBA` frame → our painter, by `copy` (copyTo, pack, `texSubImage2D`) or `frame` (`texImage2D` of the `VideoFrame`) | whole; the grey check reads R = G = B = Y; a probe unit and a software fallback (`us-element-exact.md` §5.4, theory) |
| **A** | the `<video>` element plays an fMP4; our canvas covers it only while paused; rules E1–E7 and a colour condition | only while paused: **accepted by the owner 2026-12-07** (`docs/lines/codecs.md` §Decisions) |
| ~~C~~ | A until the first exact ask, then our path for good | discarded by the owner 2026-12-07 (it carries both implementations) |
| **D** | the element never plays; our clock seeks it a frame at a time | whole; smooth only if a seek lands inside a period |

Docs: `claude/us-element:docs/design/us-element.md` (protocols A §5, C §5.1, B §6, C-harness §7) and `us-element-exact.md` §5.

### What decides between them (pre-registered, quoted)

`us-element-exact.md` §5.5's recommendation (theory and derived, "provisional until protocols A and B have run"): "**W first, A as
the element's form if W fails on the phone.**" Its switch, verbatim: "Protocol A finds `prefer-hardware` not exact (V's R ≠ Y on
neutral chroma) or over 1 % late on the phone while protocol B finds the player in hardware without dropped frames: then A. Cell C
finds W's copies costing the phone clearly more CPU or memory than the player (cell M), beyond the A/A spread: then A, with the
owner's word on Amendment 13." And for D: "if cell S puts D's step inside the period, D keeps Amendment 13 whole on the element at
the price of A's player."

### What came before today (each cited)

* S23 at 256 × 256 (measured, `claude/hardware-table:docs/decode/hardware.md` §19.1): `c2.qti.av1.decoder`; neutral grey `RGBA`
  exact 65 536 of 65 536; 4:0:0 refused at flush; 96 × 96 the smallest unit; 5.5–8.3 ms a decode, the first 36–46 ms.
* Drawn paths, headless, software frames (measured, BROWSER-DRAWN): 8-bit 256 of 256 greys on every drawn path; 10-bit 256 of 1 024.
* Steps on the element, headless Chromium 158 and Firefox 155 (measured, `element-step.md` §2): 0 wrong of 6 876 moves; about 15 ms
  to the callback. Every move decodes from its key frame (§3): 9.3 decodes a forward step at G 8 in Chromium, 13.4 at G 16.
* Colour, headless (measured, `element-colour-match.md` §4–§6): limited range right in both engines; full range right in Chromium only
  with a colour description; 8-bit limited merges 36 levels; 10-bit limited +3.3 % bytes and does not favour option (d).
* Dry runs of P, F, M and C (measured, headless, software, `run-card-2026-12.md` §Checked here): no phone number.

### Today's cells

| cell | asks | result (measured unless marked) | the rule now |
| --- | --- | --- | --- |
| **4**, protocol A (`cell-4-hwclip/`) | is W exact and on time on whole clips? | controls PASS (`readback=rgba`, `mutate=plane`); 24 of 24 rounds hardware; L: 1 184 of 1 184 judged frames exact, 1 of 3 504 late; V: 1 184 of 1 184 exact with neutral chroma, 0 of 3 504 late; decode median hardware 6.9 ms (L), 5.5 (V), software 11.9, 3.8; first decode hardware 64–65 ms, software 9–14 | **yes for L and V**: W's first condition for A does not fire |
| **5**, cell C with the software arm, `uscine_crc1` (`sitting-2/cell-5-copies-uscine_crc1/copies/copies.json`) | what each draw costs the phone a frame | `mutate=draw` PASS; 3 rounds, 17 274 paced frames an arm; check frames exact 21 of 21 every arm; late copy 6, frame 1, software 0. CPU paired within rounds, ms a frame (A/A spread): copy − software renderer +7.22 (0.35), GPU process +5.76 (0.24), total +12.98 (0.57); frame − software +0.70 (0.31), +6.38 (0.62), +7.15 (0.88); frame − copy renderer −6.53 (0.35), total −5.88 (0.88). Totals (derived, median of 6 runs): copy 18.1, frame 12.2, software 5.0 ms a frame. PSS peak growth copy 51.7, frame 58.0, software 50.6 MiB. The codec service reads about 0.01 ms a frame on every arm (its PSS about 23 MB) *(undercounted: the hardware service not matched; copy and frame are lower bounds)* | *frame is fit*: yes; *frame saves the page's work*: yes (−6.5 ms). **The incumbent costs less CPU than either hardware draw, beyond the spread**: §5.1's theory (hardware cheaper) refuted on this clip |
| **5** repeated, `uscine_crc2` and `uscine_crc3` (`sitting-3/cell-5-copies-uscine_crc2/copies/copies.json`, `-crc3/`) | does cell 5's order hold beyond one clip | `mutate=draw` PASS on both; 3 rounds, 17 274 paced frames an arm, each clip; check frames exact 25 of 25 (`crc2`) and 28 of 28 (`crc3`) every arm; late copy 6 and 12, frame 0 and 0, software 0 and 0. Paired total, ms a frame (A/A spread), `crc2` then `crc3`: copy − software +13.01 (0.23), +13.19 (0.15); frame − software +7.30 (1.31), +7.30 (0.15); frame − copy −5.69 (1.31), −5.89 (0.15); renderer frame − copy −6.50, −6.55. Totals (derived, median of 6 runs, `cpuS` summed over 2 880 frames): copy 18.2 and 18.2, frame 12.4 and 12.4, software 5.1 and 5.1 ms a frame (`crc1` recomputed the same way: 18.0, 12.2, 5.0). PSS growth to peak copy 41.0, 41.5, frame 54.2, 52.4, software 53.5, 45.9 MiB; codec service 0 on every arm *(undercounted, as cell 5)* | **the order holds on all three clips**: software, then frame (+7.1 to +7.3 ms), then copy (+13.0 to +13.2), every paired total beyond its spread; the per-clip spread of each total under 0.3 ms |
| **6**, cell S (`cell-6-element-step/`) | is a step on the element exact, and how long (D) | plant PASS; 18 opens, 6 876 moves, 0 unread; T0 exact at G 1, 8, 16; TM 1 wrong at G 1, 2 at G 8 (each read the next frame), 0 at G 16; callback median 26.7–28.6 ms, p90 78–127 ms; 77–91 % of moves past 1.3 periods (60 Hz) | T0 frame-exact; TM not at G 1 and G 8 (3 of 6 876, under the 1 % void line). For D (derived): the median seek fits a 31.25 ms frame period, the p90 is 2.5–4 periods, so D's play would miss frames |
| **P**, the element over three loops (`sitting-2/cell-P/run/summary.json`) | does the player run in hardware without dropped frames | drop plant PASS (5 of 66); E420: hardware 10 of 10, 0 dropped in 1 of 10 opens, 1–2 in the others; E400: 0 dropped in 0 of 10 (1–2 each); no stall (loops 1 999–2 049 ms against 2 219) | **not without dropped frames** (needs 9 of 10 at 0), either form. E400's opens are labelled hardware by the log rule, but their threads show dav1d in the renderer and no MediaCodec thread (derived): a reader defect, E400 likely played in software |
| **F**, the first picture, E against W (`sitting-2/cell-F/`) | who paints first | delay plant moved E − W by 123.5 ms (PASS); 10 rounds: E 99.7 ms, W 100.0 ms; E − W +14.3 ms (−16.1 to +97.5) against an A/A spread of 50.6 | **a tie** |
| **M**, CPU and PSS over 90 s, E, W and S (`sitting-2/cell-M/run/summary.json`) | W against the player in cost (§5.5's second clause) | idle check PASS; 3 rounds, 18 opens at 32.5–33.4 °C, every run ran. Paired within rounds, ms a frame (A/A spread): E − W renderer −3.44 (0.19), GPU process −2.03 (0.61), total −5.56 (0.82); S − W renderer −0.05 (0.07, a tie), GPU −4.12 (0.11), total −4.14 (0.21); S − E total +1.23 (0.82). PSS growth from each open's start to its peak, median, E 34.2, S 83.7, W 101.9 MiB; the whole-Chrome peak (derived by VIEW-DECISION-PAGE-REVIEW, median of 6) E 366.4, S 415.1, W 434.1 MiB, the player's about 84 % of W's. E: hardware, 2–5 dropped a run, 2 785 shown against W's and S's 2 880, late not read (the player reports drops only); W 0–1 late; the codec service reads 0 on every arm *(undercounted: E's and W's totals are lower bounds; S − E and E − W not known)* | **the player costs less than W, beyond the spread, in CPU and memory**: §5.5's cost clause fires ("then A, with the owner's word on Amendment 13"). On CPU a frame the order is E, then S (+1.2 ms), then W (+5.6 ms) |
| **GPU**, WebGPU's external texture on a 10-bit frame (`sitting-2/cell-GPU/run/summary.json`) | does WebGPU keep a hardware frame's 10-bit greys | planted run failed its planes control, as it must; 2 rounds, adapter Adreno 7xx: `r10_420` on the hardware decoder, by `textureLoad` and by sampling, 256 of 1 024 levels, 0 of 8 frames exact, 8 of 8 not grey, worst 4.1 codes; software planes 1 024 of 1 024, 8 of 8 exact, drawn 256; `r10_400` refused by the hardware decoder at flush; `r8_420` 8 of 8 exact on every path | WebGPU keeps 8 bits of a 10-bit hardware frame, and tints it: **not the DBT drawn path**; WebGL2 `RGBA16F` (698 levels, cell 2) stays the one that keeps depth |

### Where the rules stand tonight

* **Protocols A and B do not choose A**: W is exact and on time (cell 4), and the player is not without dropped frames (P).
* **The cost clause does choose A** (cell M against cell 5's W): on `uscine_crc1` the player costs the phone 5.6 ms less CPU a frame
  than W, beyond the A/A spread, and adds about a third of W's memory while playing (34 against 102 MiB of growth; Chrome's whole peak
  366 against 434 MiB, about 16 % less, derived). The CPU alone fires the clause. *Corrected 2026-12-09 (undercounted): with the decoder's CPU unread on both arms, E − W's CPU is not known; the memory leg, Chrome's own PSS and untouched by the miss, still reads the player under W (34 against 102 MiB of growth; no A/A spread read for memory), so the clause fires on memory, not on CPU.* The rule's own words make it **A, with the owner's word on
  Amendment 13**, and that word is given: the owner accepted on 2026-12-07 the element's exact frame shown only while paused.
* **The incumbent is cheaper than W too** (cells 5 and M agree: S − W −4.1 ms a frame in M, software 5.0–5.1 against 12.2–18.2 ms in
  cell 5 on each of the three clips), and within 1.2 ms a frame of the player (on `uscine_crc1`, the one clip M ran). §5.5 did not foresee this: it compared W only with the player. On this phone W
  is the costliest of the three on CPU and memory; its remaining case is what nothing here read (energy, the codec service's CPU,
  which reads 0 on every arm and may be a reader gap). *Corrected 2026-12-09: it was a reader gap (the correction at the top); W's cost is higher than read, so this order holds.*
* **D is against the phone's numbers** (derived from cell 6): a seek's p90 runs 2.5–4 periods.
* **Verdict, with its scope** (one S23, one clip for cost, three for exactness, brightness 1, on charger): **W is not the ultrasound
  view on this evidence**: against W the pre-registered rule names A. Between A and today's software path no rule was registered:
  A costs 1.2 ms a frame less CPU *(undercounted: A's decoder CPU not read; not known which is cheaper)* and about 50 MiB less memory growth (peak 366 against 415 MiB, derived), drops 2–5 frames in 90 s (1–2 in three loops), and shows an
  asked exact frame only when paused; the incumbent keeps every frame exact and checked. The owner's note of 2026-12-07 ("element
  playback is a candidate ..., not the target; our path ... is the incumbent it is measured against") leaves that comparison to
  protocol C (`us-element.md` §7.4, registered, not run), which measures E against our path on every measure in one harness.
  *2026-12-09*: cell 5 on `uscine_crc2` and `-3` repeats `uscine_crc1`'s order and sizes within 0.3 ms a frame, so the cost verdict
  against W holds beyond one clip for the incumbent; the player was measured on `uscine_crc1` alone (cell M), so its side of the
  comparison stays one clip's.

### Open, and what decides each

* The player against the incumbent: protocol C (`us-element.md` §7.4; one harness, every measure, no overall winner named).
* ~~The order on other clips~~: closed 2026-12-09, cell 5 holds on all three clips. Cell M (the player) on `uscine_crc2` and `-3`: not run.
* ~~Whether the codec service's CPU is read at all~~: answered 2026-12-09, not for the hardware arms (the correction at the top). Open: its share, by cells 5 and M re-run with the fixed reader.
* E400's path: fix the log attribution (threads against the log line), then re-read P's E400 opens.
* Colour and range on the phone (C1–C3; option (d) waits on C3): **out of the round**. C3 did not run in sitting 2
  (`sitting-2/C3-not-run/`): Playwright's `_android` needs Chrome's flag "Enable command line on non-rooted devices", and the owner
  answered 12-08 that the flag stays off. The headless colour evidence (`element-colour-match.md`) is what stands.
* What a hardware decode saves in energy: the energy cell (`hardware.md` §24), not on the card.
* Breast cine, other phones, Firefox Android, iPhone: not covered.

## 2. The DBT view

### The candidates

| | the path |
| --- | --- |
| **software** (today) | 10-bit 4:0:0 AV1 decoded by dav1d or `prefer-software`, `copyTo`, checked against its digest |
| **hardware** | the same slices recoded 10-bit 4:2:0 with neutral chroma (the S23 refuses 4:0:0), decoded `prefer-hardware`, drawn by WebGL2 into `RGBA16F`, unchecked; software every phone's fallback |

Each at G 1 and G 8. The owner's word (`hardware.md` §21.4): "Try it, as a candidate (the owner, 2026-12-06, Amendment 24) ...
nothing in the product changes until a phone result and a decision say so."

### What decides between them (pre-registered, quoted)

§23.2 (row DBT-HW-TRY): "A prediction is **held** when the range over rounds lies inside its band, **refuted** when it lies wholly
past its bound, **undecided** otherwise. Latency and rate are read apart and never divided into each other." It decides "whether the
hardware view is fast enough at the view's size, and deep enough in our window, to build as the DBT view's path on the phones that
take it, with software kept as every phone's fallback. The build is the owner's call on this evidence (Amendment 23)." The rate bar
(§21.2): "at least twice" three software decoders. G 8 (§23.4): "refuted if the median ratio over rounds below 3 × or above 6 ×".

### What came before today (each cited)

* S23, 256 × 256 (measured, §19.1): hardware 5.5–8.3 ms a decode, software 2.0–7.8: not faster at that size.
* Hardware 10-bit into WebGL2 `RGBA16F` kept 1 024 levels, none exact, at most 2.61 codes off (measured, §19.1).
* The 4:2:0 neutral form against 4:0:0 on `dbts_b1`: bytes ×0.9996 (G 1), PSNR within 0.004 dB (measured, §20.4).
* 2560 × 3328 is AV1 level 5.0; Android promises only level 4.1; Tensor phones refuse it (source and derived, §20.2).
* Software `dbts_b1` frame 122–178 ms with three decoders busy (measured, `view-feel.md` §5.1).

### Today's cells

**Cell 1, the cost split** (`cell-1-hwcost/`, the page's own `summary` row; 8 rounds, 672 decodes an arm; hardware frames all
`RGBA`, software all `I420P10`; 192 software copies checked, 0 failed). Hardware `output` = 5.25 ms + 1.75 ms/MP (rounds 4.71–5.39
and 1.68–1.82): **held**, both inside their bands. Software 24.6–31.7 ms/MP, above its theory band of 10–21. Crossover about
0.086 MP (derived). At the ultrasound clip's 0.23 MP the fits give hardware 5.7 ms against software 9.8 ms (derived, synthetic
units). Hardware `native` b and `draw` b undecided.

**Cell 2, the DBT view at G 1** (`cell-2-hwdbt/`; 8 rounds, A B B A, 4 800 frames an arm; 1 600 software slices checked, 0 failed;
the hardware decoder named in 96 of 96 hardware runs). Medians, measured:

| | hardware `full` 2560 × 3328 | software `full` | hardware `crop` 1920 × 1080 | software `crop` |
| --- | --- | --- | --- | --- |
| a slice alone, `decode()` to output, ms | 17.5 | 111.4 | 11.8 | 67.7 |
| paired hardware − software, range over rounds | −99.5 to −86.7 | | −59.2 to −46.0 | |
| draw into `RGBA16F`, ms | 7.9 | 28.8 | 5.4 | 18.5 |
| three decoders filling, slices/s | 94.1 | 48.4 | 186.1 | 107.6 |
| ratio over rounds | ×1.59–2.09 (median 1.96) | | ×1.68–1.83 | |
| distinct levels kept | 698 | 180 | 660 | 177 |
| a 64-wide window, greys shown | 64 of 64 | 18 of 64 | 64 of 64 | 17 of 64 |
| largest error against the view's luma, codes | 2.70 (mean −2.42) | 6.12 | 2.70 | 2.20 |

Under §23.2: size **held** (level 5.0 served on the S23); latency **held** at both sizes, hardware faster in every round; draw
**held**; depth and the narrow window **held**; rate against ×2 **undecided** (7 of 8 rounds below 2; ratios by round 1.59, 1.97, 2.09,
1.94, 1.98, 1.95, 1.98, 1.95, derived by VIEW-DECISION-PAGE-REVIEW). Every hardware sample sits
about 2.4 codes low (measured, not traced).

**2 at G 8** (`sitting-2/cell-2-g8/`, `claude/hardware-table` at `bff4f67a0`; 8 rounds, 416 runs a round on the G 8 units, no
error row; on battery, adb over Wi-Fi, 31.5–34.8 °C; the hardware decoder named in 96 of 96 hardware runs, the software runs' 52
mentions read by hand as the previous hardware run's teardown). Medians, measured; ratios against cell 2 derived here from the two
cells' medians, not paired by round:

| | hardware `full` | software `full` | hardware `crop` | software `crop` |
| --- | --- | --- | --- | --- |
| a slice reached through its group, ms | 87.5 | 508.7 | 59.1 | 263.7 |
| paired hardware − software, range over rounds | −450.5 to −400.2 | | −245.1 to −188.4 | |
| G 8 over G 1 (derived) | 5.0 × | 4.6 × | 5.0 × | 3.9 × |
| one frame's own decode, ms | 17.4 | 114.5 | 11.8 | 64.9 |
| draw, ms | 7.5 | 28.4 | 4.8 | 16.8 |
| three decoders filling, slices/s | 86.0 | 34.0 | 175.9 | 83.1 |
| paired, range over rounds | +45.8 to +56.0 | | +80.1 to +104.0 | |
| `fill3` G 8 over its G 1 (derived) | 0.91 | 0.70 | 0.95 | 0.77 |
| levels kept; a 64-wide window | 700; 64 of 64 | 180 | | |

Against §23.4 (derived from medians; the round-by-round ratio is the card's reading by hand, not done here): hardware's jump at
`full` 87.5 ms inside its predicted 32–176 ms, software's 508.7 inside 380–815; G 8 over G 1 at 5.0 × inside 3–6 × (**held** on the
medians, and round by round, derived by VIEW-DECISION-PAGE-REVIEW with rounds matched by index across the two sittings: `full` hardware
4.78–5.36 ×, software 4.21–5.04 ×; `crop` hardware 4.57–5.19 ×, software 3.34–4.46 ×); a delta frame's own decode no slower than a key's (17.4 against G 1's 17.5 ms, under 1.5 ×: **held**); hardware `fill3`
at 0.91 of its G 1, over 0.7 (**held**); depth as at G 1. With three decoders each, hardware fills about 2.5 × software at `full`
(86.0 against 34.0, derived; no rate bar registered at G 8), because software loses more to the group's chain than hardware does.

### Where the rules stand tonight

At G 1 on this phone and this volume, the hardware view passes every registered test but the rate, which straddles its ×2 bar
(**undecided**). At G 8 every registered prediction holds on the medians: a jump into a group of 8 costs about 88 ms in hardware
against about 509 ms in software at full size, a delta frame costs no more than a key, and the hardware fill keeps 0.91 of its G 1
rate while software keeps 0.70. **Verdict, with its scope** (one S23, `dbts_b1`, on battery, brightness 1): the hardware DBT view is
fast enough and deep enough at both G on this phone; at G 8 its fill margin over three software decoders (about 2.5 ×, derived)
clears the ×2 that G 1 only touched. Building it, with software every other phone's fallback, is the owner's call (Amendment 23);
the rows give no reason against it on this phone.

### Open, and what decides each

* ~~G 8's ratio round by round~~: closed 2026-12-09 by VIEW-DECISION-PAGE-REVIEW, every round inside 3–6 × (above).
* The rate margin: only a new, registered quantity (one hardware decoder against three software is ×1.9–2.2 at `full`, ×1.47–1.62 at `crop`, derived after the fact).
* Other phones: a run on another chip; `crop` (level 4.0) is the size every hardware decoder must take.
* The −2.4-code shift: traced only if the preview is ever compared numerically.
* Energy: §24's cell, not on the card.
* The cost of a second path and the 4:2:0 form: the owner's to weigh.

## For the owner, in plain words

**Ultrasound.** Today the phone showed that asking its video chip for frames through our own code (W) gives exactly the right
picture, on time, on three real clips. But on the clip measured for cost, that path is the most expensive of the three: the
browser's own player uses about 5.6 ms less processor a frame and adds a third as much memory while playing (Chrome's total about
16 % less), and today's software decode is close to the player (1.2 ms a frame more). The rule written beforehand says: then the player, given the condition you already accepted on
12-07 (an exact frame shows exact only when paused). The player also drops two to five frames in each 90 seconds of looping. So the
chip through our own code is out on this phone unless energy says otherwise, and what remains is the player against what we do today,
which the third protocol, already written, measures side by side. *9 December*: the two other clips repeat the cost result almost to
the tenth of a millisecond (software about 5 ms of processor a frame, the chip through our code 12 to 18), so for our own decode against
the chip it is now three clips' answer; the browser's player was measured on one clip only.
*9 December, evening*: the tool that read the processor missed the phone's own video-decoder service, so every arm that used the chip
(our code through the chip, and the browser's player) read cheaper than it is; our software decode was read whole. What stays: our
software decode is cheaper than the chip through our code, by more than measured. What is now open: the player against our software
decode on processor (your local run today, counting the service, had ours at 705 against the player's 782 ms a second of play), and
the player against the chip through our code on processor; on memory the player is still well under it. The tool is fixed; cells 5
and M re-run with it give the missing share.

**DBT.** At one slice at a time, the phone's chip decodes a full slice in about 17 ms against 111 ms in software, draws it faster,
and keeps far more grey levels in a narrow window (64 of 64 against 18). In groups of 8 slices, a jump costs about 88 ms on the chip
against about half a second in software, and with three decoders filling the chip is about two and a half times faster. Every test
written beforehand holds on this phone except the one-slice fill rate, which sat right on its bar. Whether to build it, with software
kept for phones whose chip refuses the size, is yours.
