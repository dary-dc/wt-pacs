# One mode: is the scroll window the only way the view fetches frames?

Written 2026-12-06 by row MODES-ONE (`claude/work-ledger:docs/queue-2026-11-30.md`, Amendment 23: "the window is the top
candidate over the fill and on-demand modes for the cine-like case and the goal; MODES-ONE states it formally, theory
first, then its run, and names what could be removed and what proves it wrong"). **Nothing was built, run or removed
here**: the claim, its theory, and the protocol MODES-ONE-RUN runs. The owner decides on the run's evidence.
Corrected in place 2026-12-06 by MODES-ONE-FIX on MODES-ONE-REVIEW's three blockers and seven minors
(`claude/work-ledger:docs/queue/MODES-ONE-REVIEW.md`): §6.3's reading measure, §6.5's tolerance and the exact press's
re-check, T's start, §3's link wording, §6.4's predictions, §7's omissions, the hours.
**Run 2026-12-06 by MODES-ONE-RUN** (`docs/client/evidence/one-mode.md`, 1 194 visits, one cloud host): on demand's removal
is **not proposed** (the claim is wrong for `g1` on LOSS and for two decode-bound CLEAN cells, one of them provisional; H does
not recover them; its §Predictions against the rows names every miss of §6.4); R3
stays off (V worse on `g1` R, T, B); X adds nothing (on demand ties the default on the exact press).

Read at `claude/release-2026-12-07` `972b5fe3b` (the code; `file:line` below is that tree), `claude/window-v1` `61b1f7638`
(`docs/design/window.md`, the ranks R0-R3 and the *never* rules), and `main` `ab2cc0fb0` (WINDOW-V0-TIMED's rows,
`lab/window-v0/jump-1202-summary.txt`). Labels: **measured** (a row timed it), **derived** (arithmetic on measured or read
inputs), **theory**, **assumed**, **read in code**. "Window" here is the glossary's *scroll window*; the *memory window* is
its decoded part.

## For the owner, one screen

```
                what the view fetches                              where it is today
 on demand      the frame under the reader, nothing else            ?fill=0, a product URL parameter, off
 fill           every frame, nearest first, all decoded             the default, for a series that fits 256 MiB decoded
 scroll window  R1 the frame under the reader                       the default for a series that does not fit: R1 + R2;
                R2 the decoded frames around it (memory window)     R3 only behind ?window=v0, off
                R3 the rest, kept coded on the device
 (the exact series has its own downloader and only ever asks: R0, on request, the owner's rule; not a view mode)
```

**The claim, in one line.** The fill and on demand are not modes of their own but the scroll window at two settings: the
fill is the window whose decoded part holds the whole series; on demand is the window with nothing held around the reader
and nothing kept ahead. One mechanism with two numbers (how many frames are decoded around the reader, how far the kept
part runs) covers all three (theory, §2).

**The code already mostly agrees** (read in code, §1). The fill has no code of its own: it is the window's order over a
series that fits. On demand has about 15 product lines (`wantFrom` returns `[c]`); the downloader never branches on it.
`?window=v0` (R3) has about 95 product lines and 260 of tests.

**What is left is two questions, each with a run:**

1. **Is on demand still needed?** Theory says it loses every reading case in scope (read through, turn, burst, cine:
   ×2 to ×2.4 a step on LTE, derived; on a lossy link both modes are link-bound and the gap shrinks to ×1.1-1.25, near the
   tolerance) and may win the exact press during a fill, only because a decided pause is not built yet (§3, §6.5.1). Beyond
   that it wins only things outside the goals or the scope: fewer bytes when the reader leaves at once, and a far jump. Measured once (WINDOW-V0-TIMED, one cloud host, far jumps only): on demand
   was **faster** than the default on a far jump into a held series (×0.66-0.74), because the window hands the decoders its
   whole new window before the reader's frame, a known break (`window.md`, *R2's decoders, reader first*), not the mode.
2. **Is R3 on by default?** Refused once (WINDOW-V0-SWAP) on far jumps, now out of scope (Amendments 11-13); on the cells
   still in scope it was mixed: a scroll ×1.09-1.19 slower on five of six form and direction pairs (LOSS forward ×0.92
   faster), a near move ×0.57-0.73 faster on LTE and LOSS and ×1.09 slower on CLEAN.

**For ultrasound the question is already settled by arithmetic**: both clips fit the memory window (515 and 21 frames
against 1 024 and 1 155, derived), so the default *is* the fill and `?window=v0` runs the same path. Only on demand
differs there, and in cine it cannot keep the clip's rate on any link with a round trip near the frame period (theory, §3).

**Measured 2026-12-06** (`docs/client/evidence/one-mode.md`): on demand loses a turn on LTE (×2.6-2.95) and cine on LTE
and LOSS (30-35 of 250 frames skipped), but wins read-through and bursts at `g1` on LOSS (−0.7 to −2.3 s), and the
head-first lever does not recover them: the claim is wrong there, so nothing is removed. R3 regresses on `g1` reading: off.

**What it would remove** if the run says so: `?fill=0` and its ~15 lines, its checks and lab arms (moved to `lab/` as the
reference arm); and either `?window=v0` as a switch (R3 on for every series) or R3 itself (~95 lines, as a commit history
keeps). **What proves the claim wrong**: a reading cell in scope where on demand beats the window beyond the noise rule,
and still does once the reader-first break is ruled out; or the exact press, where on demand still wins once the decided
pause is built (§6.5).

## 1 · Every mode and switch that chooses what the view fetches

Read in code at `claude/release-2026-12-07` `972b5fe3b` (a read-only inventory, spot-checked). V `client/viewer/viewer.js`,
C `client/view/controller.js`, S `client/view/store.js`, D `client/transport/downloader.js`.

| switch | set by, default | what it does | product or lab | code only for it |
| --- | --- | --- | --- | --- |
| `?fill=0` (`fillMode`) | URL, fill on | the want is `[c]` (C:25) | product (not in `head.js`'s lab list) | ~15 lines: C:24-25 (`wantFrom`'s parameter and its line), C:92, C:123, C:132, C:133 and C:161 guards, C:308 and `#wholes`; V:50, V:66 (its definition), V:185, V:212, V:237 (`firstWant`), V:320, V:399, V:442 (hooks); `view.js:34,54` |
| the memory window | metadata: 256 MiB of decoded frames (C:7, C:59) | caps the want and the store; a frame let go is read back from the cache | product, always | only when it is smaller than the series: C:26-29, `nearestGroups` C:35-40, the hysteresis (`#wantedGroups`, `#toward`), S's eviction |
| `?window=v0` (`keepAhead`) | URL, off | the want is the whole series; its decoded part as above, the rest kept coded, a group a run | product, off | ~95 lines: `windowOrder` C:42-56; D `serveKeep`, `keptAhead`, `unkeep`, `goodput`, the keep clause of `isQuiet`; `cache.js` `drop`, `room`; ~260 test lines (D 9 tests, C 2) |
| `?delivery=view\|exact\|level` | URL, `view` | which series is fetched, not how; `level` wants level pictures first | product | ~30 lines for `level` |
| the exact series' downloader | automatic with a paired exact series (V:292) | asks only: on a press, and one unpressed ask ahead (C:349) | product | uses D's `ask`, its only product caller; **not** `?fill=0` |
| `fill`, `cancel` commands | `client.fill()` | add frames to a fill | no product caller (view.js forces `fill: undefined`) | DELETE-FILL-CANCEL's row |
| `askDepth` 4, `perDecoder` 2, `decoders` ≤ 3 | `cfg`, `?opts` overrides | asks outstanding; frames a decoder holds | product defaults, overrides lab | — |
| `startOnNeed`, `recycleAtBytes` | `?opts` | one decoder grown on need; a session recycled | lab | DELETE-LAB-HOOKS's row |
| server `--fill-resumes-after-asks`, `--ask-stream-priority`, `--send-window-follows-cwnd` | `lab-levers` build | an ask before the fill with the fill resumed; asks on their own stream; a send cap | lab | the wire's O4 (ASK-BOUND's row) |

Cine branches on no mode: each tick is a step (`Cine.tick` → C `show(i)`), so it inherits the want of whatever mode runs.
`check.mjs --cine` runs only in the fill's arms (`run_check.sh:26,34`): cine under `?fill=0` or `?window=v0` is untested.
`#askExactAhead` (C:353) walks the decoded part, so the mode sets how far exact frames are asked ahead: the slice alone on
demand, the memory window otherwise.

## 2 · The claim, stated formally

A series has `n` frames; the memory window holds `W` decoded frames (`memoryWindow`); the link carries `r` bytes a second
of goodput; a frame is `b̄` coded bytes; R3 runs for `T` seconds of the link (the cost cap, `window.md` decision 2). The
window wants, in this order: **R1** the frame under the reader `c`; **R2** the `min(W, n)` frames nearest `c`, the
reader's direction first, decoded and held; **R3** the rest along the reader's path up to `r·T` bytes, kept coded.

From the definitions (theory):

* **the fill** is the window with `W ≥ n`: R2 is the series, R3 is empty. Today's default for every series that fits.
* **the fill of a large series** is the window with `n·b̄ ≤ r·T`: R3 reaches the end, `W` frames are decoded.
* **on demand** is the window with `W = 1` and `T = 0`: R1 alone.

**The claim.** For the reader's cases in scope (open; read through at a reader's pace; turn; burst; rest; cine; the exact
frame on request), on a phone on a lossy wireless link, with the goals (a fast first picture, a fast fill, a low latency
for the frame under the reader and for the asked exact frame; `README.md` §Purpose), one setting, `W` from memory and one
`T`, does at least as well as the fill and as on demand on every case, within the noise rule. So neither needs code or a
switch of its own.

**Out of scope**: a far jump ("no test, rule or wire change is made for a far jump", Amendment 12); several series at once
(an added rule in `window.md`, not designed); element playback (if `<video>` plays the clip, the browser's buffer decides
what it fetches and the window governs DBT and the WebCodecs clip only, US-ELEMENT-DIRECTION).

## 3 · Theory, case by case

Inputs: the phone decodes ~22 view slices a second over three decoders, 134 ms for one (measured, one phone,
`window.md`); `dbts_b1`'s view 0.464 MB a slice (measured, bundle); a reader 9.4 slices a second, 106 ms a slice (derived
from published sources, `window.md` N-pace); the relay's forms LTE 50 Mbit/s RTT 38 ms and LOSS 20 Mbit/s RTT 40 ms.
LOSS's goodput is far below its rate: ~3 Mbit/s at 1 % (derived, `ask-model.md` §12.3) to ~5 Mbit/s (derived: WINDOW-V0-TIMED's
LOSS fill, 16 slices of 0.464 MB in ~12 s, ~1.3 slices/s), so 0.8-1.3 slices a second on LOSS, 13.5 on LTE (6.25 MB/s ÷
0.464 MB, derived). `W` (derived, `memoryWindow`): `dbts_b1`
15 of 50 (17.0 MB a decoded frame; 16 at groups of 8, two groups), `dbts_c1` 54 of 69, `dbts_a1` 65 ≥ 56,
`usb_cine_long` 1 024 ≥ 515, `uscine_crc1` 1 155 ≥ 21.

| case | window (default; with R3) | on demand | predicted order |
| --- | --- | --- | --- |
| **open** | frame 0 asked first, the rest behind it | frame 0 asked alone | a tie: the first ask is the same (measured ×0.98-1.05, all three, WINDOW-V0-TIMED) |
| **read through** at 9.4/s, DBT | pipelined. LTE: the link brings 13.5 slices/s and decode 22, the link the slower, both faster than the reader's 9.4: no wait after the first slices (derived). LOSS: link-bound at 0.8-1.3 slices/s, a slice every 0.74-1.24 s, most slices passed (derived). (A loss-free 20 Mbit/s link would bring ~5.4 slices/s, ~3.9 s of waits on a first pass, `window.md`.) R3 no help on a first pass from the open, 0 waits from ~4.2 s after it where the link outruns the reader (derived) | one slice at a time: RTT + `b̄/r` + decode. LTE 38 + 74 + 134 ≈ 250 ms a slice, 4 slices/s against 9.4. LOSS 40 + 740-1 240 + 134 ≈ 0.9-1.4 s a slice (derived) | window < on demand: on LTE ×2.4 a step's period (250 against 106 ms); on LOSS both link-bound, ×1.1-1.25 a shown slice and nearly the same slices passed (derived) |
| **turn** mid-series | the tail behind is decoded (at slice 37: 7 at groups of one, `wantFrom` alternating ahead and behind; 5 at groups of eight, the reader's group and the one ahead held, derived): the first steps cost nothing; past it, one decode from the cache | each step back a cache read and a decode, ~0.14 s (derived, `window.md`) | window ≤ on demand |
| **burst**, 8 slices at 25/s, 0.4 s rest | from the decoded frames ahead; R3 refills from the device in the rest | each step asked: 8 × 0.25-0.36 s behind the hand | window < on demand |
| **rest** | R2 fills, then R3 if on | nothing | a tie for the reader; bytes differ |
| **cine**, a US clip at 25 or 32/s | the clip fits: decoded whole after the first pass; the first pass at the decoders' pace | each tick one ask: a round trip alone (38-40 ms) eats the 31-40 ms period, so frames are skipped on every form but CLEAN (theory) | window < on demand; on CLEAN a tie at best |
| **the exact frame on request** | its own connection; it shares the access link with the view's fill while that runs, and with R3, up to about twice as slow (theory, `window.md`). The pause that removes this is decided (Amendment 12: "The exact frame pauses the background download while it is on its way") and not built (none in `client/` at `972b5fe3b`, read in code) | the view's link idle once frame `c` is here | on demand ≤ window during a fill until the pause is built; a tie after the fill, and with the pause (theory) |
| **a fast fill** (the goal) | the decoded part, then R3 | never fills | window; R3 slower on a decode-bound host (measured ×1.08-1.16, CLEAN) |

**Where the window needs O4 (ASK-BOUND).** Only where an ask waits behind bytes the window already handed to the
transport: the far jump (out of scope) and the exact press while R3 sends (cell X below; the pause of Amendment 12 removes
R3 from X but not the bytes already written). The reading cells do not: R3's head is the reader's own path, so the bytes
in front of the reader's next slice are that slice's.

## 4 · Where the window could lose

1. **A far jump while R3 sends** (measured ×3.51 LTE, ×4.59 LOSS, `dbts_b1-q8-g8`): out of scope; O4 is its fix.
2. **A jump into a held series, against on demand** (measured ×0.66-0.74 for on demand, J2): the window hands its whole
   new window to the decoders and the reader's frame waits behind it; a named break, not the mode (*decoding follows the
   reader*, `ask-model.md` §13.4 step 4; lab lever H took a read-back from 376 to 170 ms, measured, `dbts_c1`, one host).
   The same break can show in a burst or a turn past the decoded tail: in scope, so the run checks it (§6.5).
3. **A reader who leaves early**: bytes, not latency. On demand sent ×0.38-0.65 the packets of the default, R3 ×1.3-1.9
   (measured, a proxy). Bytes are a cost the owner weighs (data on cellular, V0-INVENTORY T10), not a goal here.
4. **A very fast link**: decode-bound, R3's writes and reads take the same cores (measured CLEAN fill ×1.08-1.16 slower
   with R3, a 4-vCPU host with software decode; a phone's hardware decode not known).
5. **A very slow link**: nothing beyond 1 for reading cells (R3's bytes are on the reader's path); a jump waits behind
   committed bytes (out of scope).
6. **A tiny series** (`uscine_crc1`, 4.9 MB decoded): no difference; the window is the fill.
7. **A full device**: R3 runs only into room the store grants (`window.md`, added rule); past that the window is today's
   R1 + R2, no worse; on demand is unaffected.
8. **A memory-starved phone**: holding `W` decoded frames is the budget's question (256 MiB, Amendment 2); on demand is
   `W = 1` of the same code, not another mode.

## 5 · What on demand and the fill would still be needed for, and what removing them removes

**The fill**: nothing; it has no code of its own. Nothing to remove.

**On demand**: (a) the exact series: no, it asks through D's `ask` and never reads `fillMode` (read in code); (b) a
data-saver on a metered link: not asked for; if wanted it is `W = 1, T = 0` of the window, a setting, not a path;
(c) the lab's reference arm F: moves to `lab/` as a lever; (d) the far jump: out of scope.

**Removing `?fill=0`** removes ~15 product lines (§1) and, in checks and the lab: `check-view.js` `stepsOnDemand`;
`check.mjs --fill 0` (on-demand, tabs and strip, `acrossARestart`); `run_check.sh:27,30`; `demo-check.mjs`'s `&fill=0`
passes; `series-check.mjs:141`; `hooks.js:67`; `levers.js` `?after` (steps only on demand) and its test; three controller
tests that run both modes keep their fill half. The lab's past arms (`lab/window-v0/jump.mjs` F, `lab/window-strip`,
`lab/proposals/r2.sh`) keep working against the commit before the removal. The status line loses *on demand*.

**R3 on by default** removes the switch, not the ~95 lines; **R3 refused for good** removes the ~95 lines and ~260 test
lines, `?window=v0`'s refusals (V:50, V:101) and its checks (`run_check.sh:30`, `level-check.mjs:109`). Either is a commit:
history keeps every candidate (Amendment 23).

## 6 · MODES-ONE-RUN, pre-registered

Written 2026-12-06 by MODES-ONE, a session that builds nothing for the run; a session that wrote none of this runs it.

### 6.1 · Arms and trees

| arm | tree | query | where |
| --- | --- | --- | --- |
| **P** | the release branch's tip at the run's start (its commit named) | default | every cell |
| **AA** | P again | default | every cell: the noise rule's A/A |
| **F** | P | `&fill=0` | every cell |
| **V** | P | `&window=v0` | DBT cells; on the clips once, CLEAN, 9 runs, as a check that it runs P's path (any difference is a bug, not a verdict) |
| **H** | P with the reader's frame decoded alone first (`claude/window-v1:docs/client/evidence/ask-model.md` §13.4 step 4), the lab lever H ported by hand: its patch (`claude/work-ledger:docs/queue/WINDOW-V1-KEPT-READ/stamps.patch`) does not apply at `972b5fe3b`, its head-first part is ~8 lines (`headChain` in `setWant`, `pump`'s skip, `done`, `?headfirst=1`); the port's commit is named in the rows | `&headfirst=1` | only §6.5's re-check |

### 6.2 · Fixtures, forms, order

* **Fixtures** (`scripts/demo-series.sh`): `dbts_b1-q8-g1` and `dbts_b1-q8-g8` (50 slices, 2560×3328, 10 bits; the window
  smaller than the series), the exact `dbts_b1` for cell X; `usb_cine_long-q8-g8` (515 frames, 512², 8-bit, 25/s;
  lossy-sourced); `uscine_crc1-q8-g8` (21 frames, 552×421, 32/s; sound). **Their limits**: one DBT volume of one system;
  no sound breast cine exists in the fixtures (`FIXTURES.md`): the long clip is lossy-sourced (BUVFM demo set) and the
  sound clip is liver B-mode; every clip fits the memory window, so no clip tests a window smaller than the series.
* **Forms**: CLEAN, LTE (without its blackout), LOSS, as `lab/window-v0/jump.mjs`'s `FORMS` (from
  `claude/delivery:lab/delivery/plan.mjs`), through `lab/scripts/link_impair.py` on its own core.
* **Order**: arms interleaved by `lab/order.mjs`'s Williams order, a fresh browser each visit. **Runs a cell**: 15 a side
  on LTE and LOSS, 9 on CLEAN.
* **Host**: one cloud container, headless Chromium, SwiftShader, software decode; servers and the browser on the cores
  the relay does not use. Decode-bound on CLEAN: CLEAN's cells claim an order on this host only.

### 6.3 · Cells, each with its clock

All times from the page's events (`shown`, `waiting`, `progress`) and `View.cine()`'s log. Every visit also records the
first picture (navigation to the first `shown`) and the relay's packets on the series' port (a proxy for bytes).

**A step's wait** (R, T, and each burst's last slice in B): from the step to its slice's first `shown`, or, when the next
step (or burst) comes first, to that next step: a passed slice costs its whole period, so an arm cannot sum less by
showing less. The last step of a pass waits to its `shown`, capped at 5 s. Worked case: an arm that passes every slice of
R sums 36 × 106 ms plus its last wait, ≥ 3.8 s, more than any arm that shows slices on time.

| cell | fixtures | what the harness does | measured |
| --- | --- | --- | --- |
| **R**, read through | both DBT views | from the first picture + 0.5 s, one step every 106 ms, slice 0 to 37 | the sum of step waits (above); slices passed |
| **T**, turn mid-series | both DBT views, the same visit after R | at slice 37, at once, 15 steps back every 106 ms to slice 22 | the same two. Held behind 37 (derived, §3): 7 at `-g1`, 5 at `-g8`; the rest of T's steps go past the held tail |
| **B**, burst | `dbts_b1-q8-g1` | from the first picture + 3 s: 8 steps at 40 ms, 405 ms rest, four times, from slice 0 | each burst's last slice's wait (above), summed; slices passed |
| **C**, cine | both clips | `play` at the file's rate at the first picture, 10 s; then 10 s more (the second loop) | frames painted on time (end ≤ due + one period) over frames due, first 10 s and second; frames skipped |
| **X**, exact press | `dbts_b1-q8-g8` and its exact series | the lossless button on slice 0 at the first picture + 1 s | press to the lossless `shown` |

No far-jump cell (Amendments 11-13): R, T and B step one slice at a time, X presses on the slice shown.

### 6.4 · Predictions, written before any run (theory, §3)

| cell | F against P | V against P |
| --- | --- | --- |
| first picture | tie | tie |
| R, T, B | F worse on LTE (×2.4 a step's period, derived); on LOSS a tie or F worse by ×1.1-1.25, both arms passing most slices of R (both link-bound, derived); on CLEAN worse or a tie | V a tie on R, T and B on LTE and CLEAN's first pass, slower ×1.1-1.2 on CLEAN (CPU); on LOSS a tie (R3's bytes are the reader's path, link-bound either way) |
| C | F worse on LTE and LOSS (skips); a tie at best on CLEAN | tie (the same path) |
| X | F a tie or better during the fill (the view's link idle sooner; no pause built) | V worse, up to ×2 (no pause in v0) |
| packets | F ×0.4-0.7 | V ×1.3-1.9 |

### 6.5 · What result keeps a mode, written before any run

Per cell and form, for times: the difference of medians, arm − P, in ms, with a bootstrap 95 % interval of that
difference; the tolerance in ms the larger of 30 ms, 5 % of P's median and the AA arm's |AA − P|. This is the ratio rule
of `lab/window-v0/jump-summary.mjs` multiplied through by P's median, the same where P waits and defined where it does not:
the ratio rule's 30 ms ÷ median P is infinite at a P median of 0 (the 12-02 summary's `forwardOver100 … ±Infinity %`),
so it calls a tie whatever the arm does. Worked case: P's R waits 0 ms on CLEAN, V's 45 ms: 45 > 30, *worse*. Ratios
are still printed beside, for reading. For counts (slices passed, frames skipped, frames on time): the difference of
medians beyond one frame.

**A call needs both**: the median difference beyond the tolerance, and its interval clear of 0. A median beyond the
tolerance whose interval holds 0 is **unresolved**: that cell and form get as many runs again, once (15 or 9), and are
called on all of them; still unresolved, it counts against whatever the result would propose (an unresolved F-better
sends §6.5.1 to its re-check; an unresolved V-worse keeps R3 off).

**A reading cell's call** (R, T, B) reads its two measures together: *better* when the wait is better and slices passed
is not worse; *worse* when either is worse; else a tie.

1. **On demand.** If on no reading cell (R, T, B, C) on any form F is better than P: the claim holds for reading, and
   the removal is **proposed** with this run's scope, subject to X below. If F is better somewhere: run H against F on
   that cell and form, 9 runs. H not worse than F: the loss is the reader-first break's, its fix is queued, the claim holds
   pending it. H worse than F: **the claim is wrong there**; on demand is kept for that case and the page says which.
   **X**, the exact press: F better than P on X has a known cause, the decided pause (Amendment 12) not yet built: the
   claim holds pending it, the pause is queued as a row, and X is run again on its tree (P with the pause against F, 15
   runs on LTE and LOSS, 9 on CLEAN); F still better there: **the claim is wrong for the exact press**, and on demand's
   removal is not proposed until the exact series' own path is shown not to need it. F not better on X: X adds nothing.
2. **R3 by default.** V against P on R, T, B (and C as the check): any regression beyond the tolerance keeps R3 off;
   none, and at least one better, proposes R3 on by default, conditional on X re-run once the pause is built. X under V is
   reported and decides nothing: v0 has no pause.
3. **First picture and fill**: a regression of F or V beyond the tolerance is reported with the arm; it does not move 1
   or 2 (F has no fill).
4. **Bytes** are reported for every arm and decide nothing (a cost, the owner's).

**Hours** (derived): ~880 visits (R and T 312, B 156, C 252, X 156; 39 runs a cell across the forms) at 15-25 s
each, 4-6 h on one host, more for an unresolved cell or H. The run commits and pushes each cell's rows as the cell ends.

**Scope of any verdict**: the fixtures and forms above, one cloud host, software decode, a userspace relay, scripted
paces; no phone (its decode, heat and memory), no real link, no Safari or Firefox. A phone cell set is written as a local
row (the owner's phone) only if the cloud verdict is close to a tolerance on a phone-relevant cell.

### 6.6 · Commands (the run session builds the harness, lab only)

```bash
scripts/demo-series.sh demo-series dbts_b1 usb_cine_long uscine_crc1
# a harness lab/modes/run.mjs from lab/window-v0/jump.mjs: its servers, relay, FORMS and Williams order; arms P,AA,F,V(,H);
# cells R,T,B,C,X as §6.3; one JSON row a visit pushed as it lands
PARENT=$PWD DIR=demo-series ID=dbts_b1-q8-g1 FORMS=LTE,LOSS,CLEAN CELLS=R,B ARMS=P,AA,F,V \
  NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/modes/run.mjs
node lab/window-v0/jump-summary.mjs <rows>   # extended as below
```

`jump-summary.mjs` is extended for the run, lab only: R, T and B's step waits as §6.3 defines them (a passed step its
period, the last capped at 5 s) and slices passed; every time judged by §6.5's difference rule in ms with the interval of
the difference, and *unresolved* printed where the interval holds 0; counts by the difference of medians beyond one frame;
the reading cells' joint call. Its 12-02 output is not re-judged by the run.

Order if time runs short: C (settles ultrasound), R on `dbts_b1-q8-g1`, B, X, R and T on `dbts_b1-q8-g8`. A cell not run
is named; no verdict covers it.

## 7 · Evidence so far, and its scope

**MODES-ONE-RUN, 2026-12-06** (measured; every cell of §6.3, `docs/client/evidence/one-mode.md`, rows in `lab/modes/`):
§6.5.1 finds F better than P on `g1` R, T, B on LOSS, `g1` B and `g8` R on CLEAN, `g8` R on LTE and the long clip's cine on
CLEAN; H is worse than F on the first four, so the claim is wrong there (`g8` R on CLEAN provisional), and not worse on the
last two, whose next step is H timed against P (HEAD-FIRST-AGAINST-P). Of §6.4's predictions, F's on LOSS, its bursts, V's on
`g1` LTE and `g8` CLEAN and most packet ratios missed (the page's §Predictions against the rows). F worse on T on LTE
(×2.6-2.95) and on cine on LTE and LOSS; X a tie. V worse on `g1` R, T, B (LTE or CLEAN), a tie on `g8` and the clips.
The rows below are the evidence before it.

WINDOW-V0-TIMED (measured, `dbts_b1-q8-g8`, one 4-vCPU cloud host, software decode, the relay; P the default, F on
demand, V `?window=v0`; 21 runs a side on LTE and LOSS, 9 on CLEAN; `main:lab/window-v0/jump-1202-summary.txt`):

| measure | F ÷ P | V ÷ P |
| --- | --- | --- |
| first picture | ×0.92-1.01, a tie but CLEAN J1 ×0.92 called BETTER | ×0.93-1.04, a tie but CLEAN J3 ×0.93 called BETTER |
| far jump at 0.5 s (J1) | LTE ×0.95, LOSS **×3.00**, CLEAN ×1.10 | LTE **×3.51**, LOSS **×4.59**, CLEAN ×0.89 BETTER |
| far jump at 15 s, series held (J2) | **×0.66-0.74** on all three | ×0.92-1.41 |
| a move to 20 at 2 s (J3) | LTE ×0.82, CLEAN ×0.72, LOSS **×1.59** | LTE ×0.73, LOSS ×0.57, CLEAN ×1.09 |
| scroll at 300 ms a step (S) | not run | slower ×1.13-1.19 on CLEAN and LTE both ways, ×1.09 LOSS back; LOSS forward ×0.92 |
| packets | ×0.38-0.65 | ×1.0-1.94 |

No reading cell at a reader's pace, no cine, no ultrasound, no on-demand scroll was ever timed: the run's cells are new.
The ×0.92 and ×0.93 first-picture calls come from 8 CLEAN runs a side with intervals that reach 1.00 and 1.02: under §6.5
they would be unresolved.

## 8 · In plain words

The viewer can fetch slices three ways. *On demand* asks only for the slice you are looking at. The *fill* fetches and
decodes the whole series, the slice you are on first. The *scroll window* keeps the slices around you decoded and,
optionally, downloads the rest ahead and keeps it compressed on the device. The claim is that these are one rule with two
dials: how many slices to keep decoded around you, and how far ahead to download. Turn both dials up and you get the fill;
turn both to zero and you get on demand.

For ultrasound clips the claim is already true in the code, because a clip fits in memory whole, so the window *is* the
fill. For a DBT volume, which does not fit, the viewer already runs the window, with the download-ahead dial at zero. The
on-demand switch costs little code but a lot of checking, and in theory it is slower in every way a reader reads: it waits
a round trip and a decode on every step, about two and a half times the time between slices at a reading pace on the
LTE form. On a lossy link both ways are starved by the link and the difference shrinks to about a fifth. It was faster once, on a far jump, and that was a fault in the window (it decodes its neighbours before the slice you jumped
to), not a virtue of on demand.

The run measures reading, turning, bursts, cine and the lossless press, each against the same pass mark written here
before the run. A slice the reader scrolls past without seeing counts as a full wait, so a mode cannot look fast by
skipping; where today's default never waits, a difference over 30 ms counts, not a ratio. If on demand never wins a
reading case, its removal is proposed to you with the evidence's quality; if it wins one that the known fault does not
explain, the claim is wrong and on demand stays for that case. The lossless press is the one case where on demand may
win today, because the pause you decided on (the background download stops while a lossless slice is on its way) is not
built; if it wins there, the pause is built first and the press measured again before anything is removed.
