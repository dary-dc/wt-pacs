# The view's decision, December 2026: ultrasound and DBT

Written 2026-12-08 from 20:30 UTC by row VIEW-DECISION-PAGE, while sitting 2 runs; updated at each of its pushes until it ends.
Labels: **measured** (a phone row or a headless row), **derived** (computed here or by a reader from measured rows), **theory**,
**source**. A verdict is given only where a pre-registered rule decides it; everything else is named open. Every number is
re-read from the rows named beside it.

**Fixtures and their limits, for every phone number here.** One Galaxy S23 (SM-S911B, Android 16, Chrome 158.0.8127.107), one
laptop serving the pages over `adb reverse` (no cell timed the network), the home Wi-Fi carrying only adb in cells 1–3. Screen
brightness manual at 1 throughout (cooler than real use; both arms share it). Cells 1–2 on battery; 4, 5, 6, P, F on the
laptop's USB charge, DND, power saving off. Battery 30.8–38.6 °C over the cells (F reached 38.6 °C; heat voided M's first start).
DBT: one volume, `dbts_b1` (50 slices, Q 8). Ultrasound: three clips `uscine_crc1`–`3` (552 × 421, 21–28 frames), cells 5, P and F
on `uscine_crc1` alone; cell 6 on synthetic 552 × 420 clips. No breast cine, no second phone, no Apple device, no energy reading.
Rows: `docs/phone-rows/raw/2026-12-08/` on this branch; conditions in `docs/queue/PHONE-ROUND-SITTING-1.md` and `-2.md`.

## 1. The ultrasound view

### The candidates

| | the path | the exact frame's rules (Amendment 13) |
| --- | --- | --- |
| **incumbent** | WebCodecs `prefer-software` (dav1d) → planes → our painter; full-depth window and level; a digest check a frame | whole, today |
| **W** | WebCodecs `prefer-hardware` → an `RGBA` frame → our painter, by `copy` (copyTo, pack, `texSubImage2D`) or `frame` (`texImage2D` of the `VideoFrame`) | whole; the grey check reads R = G = B = Y; a probe unit and a software fallback (`us-element-exact.md` §5.4, theory) |
| **A** | the `<video>` element plays an fMP4; our canvas covers it only while paused; rules E1–E7 and a colour condition | only while paused (the owner's to accept) |
| **C** | A until the first exact ask, then our path for good | whole, at two play paths |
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
| **5**, cell C with the software arm, `uscine_crc1` (`sitting-2/cell-5-copies-uscine_crc1/copies/copies.json`) | what each draw costs the phone a frame | `mutate=draw` PASS; 3 rounds, 17 274 paced frames an arm; check frames exact 21 of 21 every arm; late copy 6, frame 1, software 0. CPU paired within rounds, ms a frame (A/A spread): copy − software renderer +7.22 (0.35), GPU process +5.76 (0.24), total +12.98 (0.57); frame − software +0.70 (0.31), +6.38 (0.62), +7.15 (0.88); frame − copy renderer −6.53 (0.35), total −5.88 (0.88). Totals (derived, median of 6 runs): copy 18.1, frame 12.2, software 5.0 ms a frame. PSS peak growth copy 51.7, frame 58.0, software 50.6 MiB. The codec service reads about 0.01 ms a frame on every arm (its PSS about 23 MB) | *frame is fit*: yes; *frame saves the page's work*: yes (−6.5 ms). **The incumbent costs less CPU than either hardware draw, beyond the spread**: §5.1's theory (hardware cheaper) refuted on this clip |
| **6**, cell S (`cell-6-element-step/`) | is a step on the element exact, and how long (D) | plant PASS; 18 opens, 6 876 moves, 0 unread; T0 exact at G 1, 8, 16; TM 1 wrong at G 1, 2 at G 8 (each read the next frame), 0 at G 16; callback median 26.7–28.6 ms, p90 78–127 ms; 77–91 % of moves past 1.3 periods (60 Hz) | T0 frame-exact; TM not at G 1 and G 8 (3 of 6 876, under the 1 % void line). For D (derived): the median seek fits a 31.25 ms frame period, the p90 is 2.5–4 periods, so D's play would miss frames |
| **P**, the element over three loops (`sitting-2/cell-P/run/summary.json`) | does the player run in hardware without dropped frames | drop plant PASS (5 of 66); E420: hardware 10 of 10, 0 dropped in 1 of 10 opens, 1–2 in the others; E400: 0 dropped in 0 of 10 (1–2 each); no stall (loops 1 999–2 049 ms against 2 219) | **not without dropped frames** (needs 9 of 10 at 0), either form. E400's opens are labelled hardware by the log rule, but their threads show dav1d in the renderer and no MediaCodec thread (derived): a reader defect, E400 likely played in software |
| **F**, the first picture, E against W (`sitting-2/cell-F/`) | who paints first | delay plant moved E − W by 123.5 ms (PASS); 10 rounds: E 99.7 ms, W 100.0 ms; E − W +14.3 ms (−16.1 to +97.5) against an A/A spread of 50.6 | **a tie** |
| **M**, CPU and PSS over 90 s, E, W and S | W against the player in cost (§5.5's second clause) | running (two void starts, heat and a hidden tab, not counted) | open: *pending sitting 2* |
| **GPU**, WebGPU on a 10-bit hardware frame | the DBT drawn path's depth | not started | open: *pending sitting 2* |

### Where the rules stand tonight

* **A is not chosen by protocols A and B**: W is exact and on time (cell 4), and the player is not without dropped frames (P). The
  first clause of the switch fails on both of its halves.
* **D is against the phone's numbers** (derived from cell 6): a seek's p90 runs 2.5–4 periods.
* **The cost clause waits on M.** What is new and was not foreseen: on this clip **the incumbent software path costs the phone less
  CPU than W** (5.0 against 12.2–18.1 ms a frame), the decode moving into Chrome's GPU process and growing there; memory ties. So the
  question tonight is not only W against A but **W against the incumbent**: W's case on this phone is no longer CPU, only what cell 5
  did not read (energy, the codec service's own CPU, which reads about 0 and may be a reader gap) and the other clips.
* **Verdict: none yet.** W against A: provisional W, as before, now with protocol A's evidence. W against the incumbent: open, the
  evidence so far favouring the incumbent on CPU for one clip.

### Open, and what decides each

* W against the player in cost: cell M (sitting 2, running).
* W against the incumbent on other clips: cell 5 on `uscine_crc2` and `-3` (sitting 3, not scheduled).
* Whether the codec service's CPU is read at all: a check of the reader's process match on the phone (in no protocol yet).
* E400's path: fix the log attribution (threads against the log line), then re-read P's E400 opens.
* Colour and range on the phone (C1–C3; option (d) waits on C3): sitting 3.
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
**held**; depth and the narrow window **held**; rate against ×2 **undecided** (6 of 8 rounds below 2). Every hardware sample sits
about 2.4 codes low (measured, not traced).

**2 at G 8**: *pending sitting 2* (step d, on battery, after M).

### Where the rules stand tonight

At G 1 on this phone and this volume, the hardware view passes every registered test but the rate, which straddles its ×2 bar:
**held on latency, size, draw and depth; undecided on rate**. Building it remains the owner's call (Amendment 23). Nothing is
decided at G 8 yet.

### Open, and what decides each

* G 8: sitting 2's step d (§23.4's ratio of 3–6 ×, delta frames under 1.5 × a key, `fill3` at least 0.7 × G 1).
* The rate margin: only a new, registered quantity (one hardware decoder against three software is ×1.9–2.2, derived after the fact).
* Other phones: a run on another chip; `crop` (level 4.0) is the size every hardware decoder must take.
* The −2.4-code shift: traced only if the preview is ever compared numerically.
* Energy: §24's cell, not on the card.
* The cost of a second path and the 4:2:0 form: the owner's to weigh.

## For the owner, in plain words

**Ultrasound.** Today the phone showed that asking its video chip for frames through our own code (W) gives exactly the right
picture, on time, on three real clips: the first thing that could have sent us to the browser's player did not. The player uses
the chip for the grey-with-colour form but drops one or two frames in nine plays of ten, and it seems to decode our monochrome form
in software. Both show the first picture equally fast. One finding was not expected: on the one clip measured, today's software
decode costs the phone about 5 ms of processor a frame, and the chip's path 12–18 ms, because its frames pass extra steps inside the
browser. So the open question is now also W against what we do today, not only W against the player. The cell comparing the player's
cost is running; two clips are owed.

**DBT.** At one slice at a time, the phone's chip decodes a full slice in about 17 ms against 111 ms in software, draws it faster, and
keeps far more grey levels in a narrow window (64 of 64 against 18). With three decoders filling at once it is about twice as fast,
right on the bar set beforehand, so that part is undecided. Whether to build it is yours; the group-of-8 run comes tonight.
