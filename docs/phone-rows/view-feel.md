# Which view of `dbts_b1` feels fastest (VIEW-FEEL)

*2026-12-03, VIEW-FEEL (`claude/work-ledger:docs/queue/VIEW-FEEL.md`), the owner's Amendment 10: the view opened first is chosen
for how fast it feels; a coarser quantizer with longer groups is shown beside it. On `claude/eval-release` `c5b811b9b`, with
`claude/device-round-mobile`'s kit brought to it. No default moves.*

## 1 · The arms and the reader

Three AV1 views of `dbts_b1` (50 slices of 2560 × 3328, 10-bit; its exact series 107 MB), each opened in a fresh browser:

| arm | series | bytes of the exact series |
| --- | --- | --- |
| `g1` | Q 8, every frame alone (`dbts_b1-q8-g1`) | 23.5 MB, 1/4.57 (*measured*, the bundles, `lab/devices/feel/series.sh`) |
| `g8` | Q 8 in groups of 8 (`dbts_b1-q8-g8`), the release's view | 23.2 MB, 1/4.63 |
| `q24` | Q 24 in groups of 16 (`dbts_b1-q24-g16`) | 1.63 MB, 1/66.0 |

The reader, from the first picture on, while the series may still arrive (`during` in `lab/devices/release-page.js`): a jump to
slice 45, a jump to 20, a scroll to the last slice at 9.4 slices a second (106 ms a step), a scroll back to the first at 25 a second
(40 ms a step); then the window's fill, and every frame of the series arrived (90 s at most). Measures per open, as
`lab/devices/release_read.py` reads them: the first picture; each jump's time to its picture; per scroll the median and longest
wait of a step for its picture (or a later one), the steps over 100 ms, the slices passed unpainted, and the last step's wait;
the window's fill; every frame arrived.

## 2 · The phone's command (the owner's machine, Wi-Fi)

```bash
lab/devices/feel/series.sh                 # once: demo-series/ with the four dbts_b1 series (about 7 minutes on 4 cores)
lab/devices/release_round.sh feel          # the phone on the same Wi-Fi, by USB: 12 rounds of the three views, 25 minutes at most
lab/devices/release_round.sh read          # the read, and the stripped rows into docs/phone-rows/raw/round-3-feel/
```

The phone: on the laptop's Wi-Fi, USB debugging allowed, charging, unlocked, power saving off; the command prints the one firewall
line to run first (UDP and TCP 4433–4436). Each round opens the three views once, each first in turn; the same command again goes
on where it stopped. Its dry run is `lab/devices/release_round.sh dry feel` (§4).

## 3 · Predictions, before any counted row

*Theory*, from figures already measured: the phone decodes a `dbts_b1` view frame in 133–135 ms on each of 3 decoders, ~21 a second
(`docs/client/evidence/fill-bound-on-phone.md`); on one cloud container on loopback, one run each, first picture 610 / 548 / 474 ms,
every slice 4.6 / 4.6 / 3.7 s, a jump 201 / 463 / 234 ms for `g1` / `g8` / `q24` (`client/README.md`, the 23 series' table).
A ratio is against `g8`; a difference *matters* past a tenth of `g8`'s median, or a refresh (17 ms) for a wait, or one step.

| | unshaped (decode-bound) | LTE by the relay (50 Mbit/s, 38 ms, 0.1 % loss) |
| --- | --- | --- |
| first picture | all three tie | `q24` first; `g1` and `g8` tie |
| jump to 45, to 20 | `g1` fastest (one decode), `q24` between, `g8` slowest (up to 8 decodes) | during the fill: `q24` fastest (its group arrives soonest) |
| scroll 9.4 a second | `g1` and `g8` keep up (median wait under 2 refreshes); `q24` ties | `q24` keeps up; `g1` and `g8` wait on the wire past the held part |
| scroll back 25 a second | groups lose: every step back decodes from its keyframe; `g1` passes the fewest unpainted | the same, `q24` worst on slices passed (groups of 16) |
| the window's fill, every frame | `q24` ×0.8, `g1` ties `g8` | `q24` ×0.3–0.6 (the wire, 1.6 MB against 23); `g1` ties `g8` |
| the decoder slowed to the phone's 135 ms | every measure of `g8` and `g1` slower by up to ×1.3; `q24` the least | wire-bound arms move least |
| `?window=v0` | ties on first picture; no measure better by a tenth (WINDOW-V0-TIMED refused it on a far jump) | the same |

Refuted where a decided ratio falls on the other side of 1 from the table.

## 4 · The cloud's run

*2026-12-03 14:49–15:48 UTC, `lab/devices/feel/cloud.sh docs/phone-rows/raw/view-feel 8` on `claude/view-feel` `09f3b3d04` with
`decode-floor.patch` applied (its lever unset), headless Chromium 158, SwiftShader, 4 cores. Cell C: the three views, each again
under `?window=v0`, and `g8` twice (the A/A), 7 opens a round in a turning order, a fresh browser each; 8 rounds on each link, the
two links' rounds alternated. 112 opens, none failed. Rows: [`raw/view-feel/`](raw/view-feel/) (`open-plain/`, `lte-plain/`);
the read: `raw/view-feel/read.txt` (`lab/devices/feel/read.py`). Every number is **measured** here: a paired ratio to `g8`,
median [its 95 % interval], decided where the difference's interval lies past the tenth (or the refresh, or one step).*

**Where the host saturates.** On its decoders. A view frame of `dbts_b1` decoded in 294 ms (median of the opens' means;
`g1` 282, `g8` 323, `q24` 241) on each of 3 decoders, against the phone's 133–135 ms: this container is **about twice as slow
as the phone** at decoding, so every arm here is more decode-bound than the phone, and the 135 ms floor the brief asks for
changes nothing (the lever works: at 600 ms every decode read 600). Every step of every scroll, in every arm and on both links,
waited over 100 ms: the scrolls measure this decoder, not a reader's phone, and no claim is made of a phone's scroll.

**Unshaped** (decode-bound), `g8`'s medians and the others against it:

| measure | `g8` | `g1` ÷ `g8` | `q24` ÷ `g8` |
| --- | --: | --- | --- |
| first picture | 828 ms | ×1.02, n.d. | ×0.89 [0.75–1.17], n.d. |
| jump to 45 (during the fill) | 1 760 ms | **×0.47** [0.34–0.67] | **×1.72** [1.55–2.24] |
| jump to 20 | 1 258 ms | **×0.53** [0.38–0.78] | **×0.12** [0.10–0.15] |
| scroll at 9.4 a second: longest wait | 900 ms | ×0.72, n.d. | **×0.31** [0.28–0.38] |
| scroll at 9.4 a second: slices passed unpainted | 18 | ×1.00, n.d. | **×0.54** [0.44–0.69] |
| scroll back at 25 a second: median wait | 377 ms | ×3.03 [1.01–3.78], n.d. | **×0.63** [0.21–0.82] |
| scroll back at 25 a second: the last step's wait | 833 ms | ×0.99, n.d. | **×0.31** [0.18–0.49] |
| the window's fill | 2 775 ms | ×1.14, n.d. | **×1.41** [1.31–1.73] |
| every frame arrived | 5 470 ms | ×0.96, n.d. | **×0.15** [0.14–0.20] |

**LTE by the relay** (50 Mbit/s, 19 ms each way, 0.1 % loss): the same picture. `q24`'s first picture ×0.81 [0.76–0.93] (n.d.:
the difference is not past a tenth); `g1` jumps to 20 ×0.38, `q24` ×0.12; `q24`'s scrolls ×0.30–0.55 on waits and ×0.42 on slices
passed at 9.4 a second; `g1`'s fast scroll back **×2.50** [1.89–3.67] on the median wait and ×1.32 on the longest, decided
*higher*; every frame arrived: `g8` 7 992 ms, `q24` **×0.12**; `q24`'s window fill ×1.16, n.d.

**The A/A**: `g8` again against `g8`, n.d. on every measure on both links (medians ×0.72–1.11), no decision: the spread is
what the intervals above already carry.

**`?window=v0`**, each view against itself: n.d. on every measure but one, on both links. Unshaped, every frame arrived
×0.11 (`g1`), ×0.09 (`g8`), ×0.39 (`q24`), decided *lower*: v0 asks the whole series at once where today's window paces the
rest with the reader. On LTE the same measure is not decided (`g1` ×1.40 [0.45–2.40], `g8` ×0.93). No reader's measure moves.

**The predictions, read** (§3):

* First picture: **held** unshaped (all n.d.); on LTE `q24` first, **not decided** (×0.81, under a tenth).
* Jumps: `g1` fastest **held**; `q24` between **refuted**: slowest to 45 (its 16-frame group decoded from its key frame, ×1.72),
  fastest to 20 (already arrived, ×0.12).
* Scroll at 9.4 a second, every arm keeps up: **refuted** by this host's decoder (every step over 100 ms); `q24` waits least.
* Scroll back at 25 a second, groups lose and `g1` passes the fewest: **refuted**: `q24` is best on every wait, `g1` worst on
  the median wait (×2.5–3.0) with the same slices passed.
* The window's fill, `q24` ×0.8 unshaped: **refuted**, ×1.41 slower (sixteen-frame groups decode in order on three decoders).
  Every frame arrived, `q24` ×0.3–0.6 on LTE: **refuted low**, ×0.12.
* The floor: not run (above). `?window=v0` no better on any measure: **refuted** on one, every frame arrived unshaped; held on
  every reader's measure.

## 5 · The answer: the phone beside the cloud

### 5.1 · The phone's run

*2026-12-03, the owner's machine, `lab/devices/release_round.sh feel` on `claude/view-feel` `5ad2150c0` (the code measured
`5ad2150c0e`, which holds SCROLL-BACKLOG's change `7163378a0`). One Android phone, Chrome 158, 8 cores, GPU painter, decode by
WebCodecs; 5 GHz Wi-Fi to the laptop (RSSI −21 to −24 dBm, link 866 Mbit/s), charging. Cell F: the three views, 12 rounds, each
first in turn, a fresh browser an open and the site's storage emptied after it; 4 warm-up opens, 36 counted, none failed.
Rows: [`raw/round-3-feel/feel.jsonl`](raw/round-3-feel/feel.jsonl), the read: `raw/round-3-feel/feel-read.txt`
(`lab/devices/release_read.py`). **Measured**, paired ratios to `g8` over the 12 rounds, the rule of §4.*

**Where the host saturates.** On the phone's decoders: a view frame took 122–178 ms (the opens' means), on 3 decoders. Not the
link: the Q 8 views arrived at 76–141 Mbit/s, unchanged over the round. The scroll at 9.4 a second waited a refresh and a paint
(median 21–24 ms) in every arm: the phone, unlike the container, keeps a reader's pace.

| measure | `g8` | `g1` ÷ `g8` | `q24` ÷ `g8` |
| --- | --: | --- | --- |
| first picture | 974 ms | ×1.08, n.d. | ×1.02, tie |
| jump to 45 (during the fill) | 698 ms | ×0.90, n.d. | **×1.56** [1.45–1.90] |
| jump to 20 | 415 ms | **×0.40** [0.35–0.57] | **×0.05** [0.04–0.05] (arrived already, 12 of 12) |
| scroll at 9.4 a second: longest wait | 342 ms | **×0.44** [0.40–0.49] | **×0.10** [0.09–0.13] |
| scroll at 9.4 a second: slices passed unpainted | 2 | 1, n.d. | **0** |
| scroll back at 25 a second: slices passed unpainted | 16 | 6, n.d. [0–1.13] | **4**, ×0.22 [0.14–0.30] |
| scroll back at 25 a second: steps over 100 ms | 8 | 2, n.d. | **2**, ×0.19 [0–0.33] |
| the window's fill | 1 857 ms | **×1.33** [1.18–1.38] | **×1.18** [1.13–1.27] |
| every frame arrived | 2 930 ms | ×1.18, n.d. | **×0.38** [0.33–0.39] |

`g1`'s scroll back is not decided because it is two things: the split below.

### 5.2 · Part way through, the scroll back got worse

**A split made after seeing the rows**, not registered: rounds 1–7 against rounds 8–12, medians, each arm alone (*measured*).

| | `g1` 1–7 → 8–12 | `g8` 1–7 → 8–12 | `q24` 1–7 → 8–12 |
| --- | --- | --- | --- |
| a frame's decode, ms (the open's mean) | 136 → 162 | 128 → 163 | 94 → 102 |
| battery before the open, °C | 34.5 → 38.2 | 34.9 → 38.2 | 35.2 → 38.2 |
| scroll back at 25 a second: slices passed unpainted | **0 → 26** | 14 → 23 | 2 → 7 |
| … longest wait, ms | **46 → 1 430** | 177 → 303 | 122 → 299 |
| … median wait, ms | **19 → 471** | 20 → 32 | 18 → 20 |
| … the last step's wait, ms | 20 → 391 | 15 → 26 | 20 → 17 |
| first picture, ms | 1 033 → 1 014 | 976 → 973 | 999 → 1 018 |
| jump to 20, ms | 165 → 173 | 399 → 456 | 20 → 21 |
| scroll at 9.4 a second: longest wait, ms | 156 → 151 | 339 → 343 | 37 → 34 |
| goodput, Mbit/s | 92 → 99 | 131 → 128 | 7.8 → 7.1 |

The turn is not at the split's boundary but inside round 8: its `g8` (8.4 min into the round, 133 ms a decode) and `q24` (8.8 min,
99 ms) are still at the earlier level, its `g1` (9.1 min, 163 ms) and every open after it at the later one. Before it, `g8`'s decode
held at 122–138 ms while the battery went from 31.5 to 37.6 °C; after it, 160–178 ms. A step, not a drift.

### 5.3 · Heat, time, or the store filling (the brief's 1)

* **Not the store or the cache** (*measured*). Each open is a fresh browser and the site's storage is emptied after it (an open
  whose storage was not emptied would have failed; none did). What an open read again from its own cache stayed the same in every
  round (`fromCache` 76–78 for `g1` and `g8`, 49–54 for `q24`), and so did the bytes from the wire and the peak held waiting
  (`waitingPeak` 19.0–20.2 MB at Q 8). Nothing grows with the round.
* **Not the link, the server or memory** (*measured*): RSSI, link rate and goodput flat; the first picture, the jump to 20 and the
  9.4-a-second scroll unchanged; memory available to the phone rose from 2.4 to about 3.8 GB in the first rounds and stayed there.
* **Heat and time cannot be told apart in these rows**: both rise with every open. What the rows do show: the change is a **step
  in decode time**, in all three views within one round, at a battery of 37.9–38.2 °C, after ten minutes flat while the battery
  rose six degrees. A step at a temperature is what a thermal limit on the processor's clock does (*theory*: a governor's trip
  point; the battery sensor trails the chip). Android's thermal status read 0 (none) throughout, which the clock limits below its
  first level do not move (*theory*, not checked on this phone). Something else that starts once ten minutes into a session would
  look the same: **heat is the likely cause, not shown.**

### 5.4 · Why the scroll back at 25 a second fell behind (the brief's 2)

*Derived*, arithmetic on the measured decode times, written after seeing the rows. The inputs: three decoders; a step every
T = 40 ms; the view's memory window of 15 frames (`memoryWindow`) wanted as the frame under the reader and **7 on each side**
(`wantFrom`, `client/view/controller.js`); at the turn, 17 frames already decoded in the new direction (every open of `g8` and of
the warm `g1` shows its first undecoded step at 17–19).

* **Where any decode time loses.** Three decoders paint 3/D frames a second; the reader needs 1/T = 25. They keep up for good only
  at **D ≤ 3T = 120 ms**. The cool phone (136 ms) and the warm one (162 ms) are both past it: in both the scroll back lives on
  what was decoded before it, and the question is only when that runs out.
* **When it runs out.** Decoding starts once the want's front leaves the 17 held frames, at the 10th step (0.4 s). From then the
  queue grows by 1/T − 3/D frames a second, and a frame entering the want 7 steps ahead is late once its wait in the queue passes
  7T − D. So it is late after t* = [3(7T − D)/D] ÷ (1/T − 3/D), at step 10 + t*/T:

| decode, ms | 120 | 130 | 136 | 141 | 150 | 162 | 178 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| first late step (of 49) | never | 55 | 37 | 30 | 23 | 18.4 | 15 |

  Within this scroll of 49 steps it falls behind from **D ≈ 131 ms**. Checked against the rows (`g1`, first step whose frame was
  not decoded): cool opens at 132–141 ms, steps 26, 27, 38, 41, 44 and two never; warm opens at 159–164 ms, steps 17, 17, 18,
  19, 19. The warm opens sit on the line; the cool ones scatter around it (the open's mean decode is the only input).
* **Why single frames fall off a cliff.** Once the reader is on the decoders' front, the want is nearest first: each free decoder
  takes the next frame 1 to 3 steps ahead, its decode takes D/T = 4 steps at 162 ms (3.4 at 136), so the reader has passed it
  before it is ready, and today's controller paints only the frame under the reader. Every decode from then on serves a frame
  already left: the warm `g1` opens paint 2–5 slices between their first late step and the hand's stop (12 in the first warm
  open), and the frame under the hand comes 229–515 ms after it. The state is absorbing at any D > 3T; the cool phone stayed out of it only because 49 steps ended
  first. **Groups degrade instead:** a group is decoded from its key frame upward, and a scroll back meets its top frame first,
  so whatever the delay, the group's lower frames come out before the reader gets to them; every group's chain paints some of
  its frames (the warm `g8`'s pattern is 2–3 painted of each 8, the cool one's 4–5), and the loss grows with D without a cliff.
  `q24` (about 100 ms a frame) stays under 3T, cool and warm, and lost only within its 16-frame groups.
* **SCROLL-BACKLOG's change acts, but not on this.** It is in the measured code. At G = 1 it reads from the cache no further ahead
  than the decoders take, drops a queued frame the reader has left, and serves the queue in the want's order. The loss here is not
  in a stale queue but in the choice of what to decode, and a frame already with a decoder is never recalled; so the cliff is the
  same with it. What it changes is the end: the frame under the stopped hand is next, not behind a backlog. These rows hold no arm
  without it, so how much it shortened the 229–515 ms is not measured here.

### 5.5 · SCROLL-UX's candidates at 162 ms a decode (the brief's 3)

*Derived*: `claude/work-ledger:docs/queue/SCROLL-UX/feel.py`, its decode set to 136 and 162 ms and its decoded-at-start to the
17 frames of §5.4 (one line changed, the copy and its output in `claude/work-ledger:docs/queue/PHONE-WARM-READ/`); 3 decoders,
7 ahead, a 60 Hz display, as there. The round's scroll back, 49 slices at 25 a second:

| candidate | painted share, 136 → 162 ms | hand's slices kept | stop → slice under the hand, s | longest still, s |
| --- | --- | --- | --- | --- |
| `newest` (today's) | 0.73 → 0.59 | 1.00 | 0.17 → 0.19 | 0.70 → 1.00 |
| `every`, held | 1.00 → 1.00 | 0.96 → 0.90 | 0.02 → 0.02 | 0.08 → 0.10 |
| `every`, trailing | 1.00 → 1.00 | 1.00 | 0.14 → 0.32 | 0.08 → 0.10 |
| `close` (150 ms) | 1.00 → 0.80 | 1.00 | 0.14 → 0.19 | 0.08 → 0.50 |
| `nearest` | 1.00 → 0.94 | 1.00 | 0.17 → 0.19 | 0.07 → 0.08 |

A flick of 40 at 60 a second at 162 ms: `newest` 0.40 painted, 0.57 s still; `every, held` keeps 0.60 of the hand's slices;
`every, trailing` lands 0.87 s after the hand; `close` 0.53 painted; `nearest` 0.62.

**The model checked against the phone, for `newest`**: cool, it predicts 0.73 painted and the phone painted all of them (median
0 passed); warm, 0.59 against the phone's 0.47 (26 of 49 passed) and a longest still of 1.00 s against 1.43 s. The model starts
the decoders at once and wants 7 ahead of the hand, not 7 on each side; its numbers are a ranking, not a forecast. The ranking:
at 162 ms only `every, held` keeps every slice and a picture that never stands still, at the price of one step in ten of the hand;
`nearest` loses the fewest slices of those that follow the hand; `close` starts to skip; `newest` is the one that freezes.

### 5.6 · The smallest phone cell that settles the cause (the brief's 4)

*Designed, not built or run.* One arm, `g1` (its cliff marks the state: 0 or 26 slices passed), the same open; three parts: from
cool (battery ≤ 33 °C after a rest) open after open until two opens in a row decode over 150 ms (at most 16); ten minutes' rest,
screen off; four opens. Beside each open, the processor's limits, which `state()` does not read today:

```bash
while :; do echo "$(date -u +%s) $(adb shell 'cat /sys/devices/system/cpu/cpufreq/policy*/scaling_max_freq /sys/devices/system/cpu/cpufreq/policy*/scaling_cur_freq /sys/class/thermal/thermal_zone*/temp 2>/dev/null' | tr '\n' ' ')"; sleep 5; done > cpufreq.log
```

About 15 minutes of phone time. **Heat**: a cluster's `scaling_max_freq` drops at the open where decode steps, at about the same
battery temperature; after the rest the decode is back near 136 ms and the scroll back paints every slice. **Time** (anything that
builds up through a session): no recovery after the rest, no clock limit. The kit needs two small changes for it, not made here:
an arm filter for the `feel` table, and the limits in `state()` (a phone may refuse the reads without root: not checked).

### 5.7 · The predictions of §3, checked on the phone (unshaped column; LTE was not run on the phone)

* First picture, all three tie: **held** (`q24` tie, `g1` n.d. at ×1.08).
* Jumps, `g1` fastest: **held** to 20 (×0.40), not decided to 45 (×0.90); `q24` between: **refuted** as on the cloud, slowest to
  45 (×1.56), fastest to 20 (already arrived).
* Scroll at 9.4 a second, `g1` and `g8` keep up, `q24` ties: **held** (medians 21–24 ms, under two refreshes); `q24`'s longest wait
  ×0.10 is more than a tie.
* Scroll back at 25 a second, groups lose and `g1` passes the fewest: **held cool** (0 passed against 14 and 2), **refuted warm**
  (26 against 23 and 7); over the 12 rounds not decided for `g1`, and `q24`, a group arm, passes fewer than `g8` (×0.22).
* The window's fill, `q24` ×0.8 and `g1` ties `g8`: **refuted**, ×1.18 and ×1.33, both slower. Every frame arrived, `q24`:
  ×0.38, lower than the ×0.8 predicted.
* The decoder at the phone's 135 ms, `g8` and `g1` slower by up to ×1.3 on every measure, `q24` least: the phone did it on its
  own (128–141 ms cool, 159–178 warm). **Refuted** in shape: the warm decode moved none of first picture, jumps or the
  9.4-a-second scroll, and moved `g1`'s scroll back ×25 on its median wait; `q24` least, **held**.
* `?window=v0`: not in the phone's cell.

### 5.8 · The answer

**The phone** (*measured*, one phone, Wi-Fi; cool and warm by the split after the data):

* All three open at the same speed: the first picture in about 1.0 s.
* **Cool**, `g1` (Q 8, every frame alone) is the best Q 8 view: no slice passed on the fast scroll back, the jump to slice 20 in
  0.17 s, its window filling 0.6 s later than `g8`'s. `q24` is as good on every scroll (0–2 passed) and has the whole series in
  1.1 s, but a jump into a 16-frame group not yet decoded takes 1.0–1.3 s.
* **Warm**, `g1` falls off the cliff (26 of 49 passed, the picture still for up to 1.4 s); `g8` degrades (23 passed, 0.3 s); `q24`
  holds best (7 passed, 0.3 s), its decode under the 120 ms that three decoders need at 25 a second.
* So, for feel alone, **`q24` is the view that is never the worst on this phone**, cool or warm, except a jump into the middle of
  an undecoded group. At Q 8, **`g1` while the phone is cool and `g8` once it is warm**: no single Q 8 view wins both, and the
  scroll's mechanism, not the view, is what fails warm (§5.4, §5.5).

**The cloud** (§4, *measured* on a container that decodes twice as slowly as the phone; written before the phone's rows):

* **Which feels fastest, on Wi-Fi and on a mobile link: `q24` (Q 24 in groups of 16)** for a reader who reads through and turns
  back, on both links: the same first picture, a third of the longest wait, half the slices passed unpainted, and the whole series
  in hand in 0.8–1.0 s against 5.5–8.0 s. It loses on one move: a jump into the middle of a group not yet decoded (to 45: ×1.7,
  3.1 s here), and its window fills ×1.2–1.4 later. **`g1` (Q 8, every frame alone)** is the fastest jump (×0.4–0.5) and the
  slowest fast scroll back (×2.5–3.0). **`g8`, today's view, is best on no decided measure.** On a mobile link `q24`'s advantage
  grows with the wire (1.6 MB against 23); on these rows the link barely moved it, because this host's decoder is the bound.
* **What Q 24 costs in the picture** (`docs/av1/snr-preview.md` §3b, `dbts_b1`, PSNR all-sample, median frame, *derived* there
  from the quality-metrics rows): **45.2 dB at Q 24 against 51.9–52.1 dB at Q 8**, 6.7–6.9 dB less; Q 8 is the highest rung at
  which every frame's error stays within its noise on `dbts_b1` (the same file, §3a, anchor (a)), so Q 24 is past what the noise
  rule allows. Its SSIM and noise-rule figures at Q 24 on `dbts_b1` are
  not in the repository: not measured here (the brief asks for no new study).
* **Not known:** how a phone's decoder (twice as fast here, hardware or not) changes the scrolls; whether `q24`'s ×1.7 far jump
  holds where decodes take half the time; a real Wi-Fi or radio link; any series but `dbts_b1`. No default moves.

**Beside each other.** The phone confirms the cloud's `q24` on the jumps (slowest to 45, fastest to 20), the scroll at 9.4 a
second (the least wait, no slice passed), the slices passed on the scroll back, the whole series in a third of the time and its
window filling later; on the scroll back's waits the phone keeps up and finds a tie where the cloud found `q24` lower; LTE was not
run on the phone. It
differs on `g1`: the cloud's fast scroll back was `g1`'s worst (×2.5–3.0), the cool phone's is its best and the warm phone's is
the cloud's again. Both are decoders past 3T at 25 a second; the cool phone was past it by little enough to finish the scroll.

**In plain words.** On this phone, over Wi-Fi, all three views show the first picture in about a second. What separates them is the
fast scroll back. Three decoders keep up with 25 slices a second only if each takes 120 ms or less a slice. Cool, the phone took
about 136 ms: slightly too slow, but what it had decoded ahead lasted through a 49-slice scroll, so the every-frame-alone view at
Q 8 showed every slice. About nine minutes in, at a battery of about 38 °C, every view's decode stepped up by a fifth to a quarter
(likely the processor slowing as it warms; not proven). Then the every-frame-alone view ran out of decoded slices after 17 steps,
and from there each decoder worked on a slice the hand had already left, so the picture stood still for up to 1.4 s. Views in
groups of 8 slices lose some slices of each group but never stop. The coarse view (Q 24, groups of 16) decodes fast enough to keep
up warm or cool and holds the whole series in about a second, but it costs about 7 dB of picture and jumping into the middle of a
group it has not decoded takes about a second. **Which to open first:** for feel alone, the coarse view, cool and warm. At Q 8,
the every-frame-alone view while the phone is cool, the groups of 8 once it is warm; nothing at Q 8 is best in both, because
it is the scroll's rule (today's: always the slice under the hand, newest first) that fails when the decoders fall behind, not the
view. SCROLL-UX's "every slice, held" would show every slice at either speed, at the price of the hand covering about nine
tenths of the ground on this scroll (derived). No default moves.

## Fixtures and limits

`dbts_b1` alone (one DBT volume, CC BY 4.0): one size of frame, 50 slices; no ultrasound, no colour. The cloud's rows: one
4-core container, headless Chromium, SwiftShader, software AV1 decode; links by a userspace relay, none a radio. The phone's
rows (§5.1): one phone, one Wi-Fi link close to the laptop, charging, 12 rounds in 14 minutes; no mobile network, no second phone,
no desktop. Its cool and warm halves are a split made after seeing the rows; their cause (§5.3) is not shown, and §5.4 and §5.5
are arithmetic fitted after the fact, on each open's mean decode time.

## Review

*2026-12-03, VIEW-FEEL-REVIEW (`claude/work-ledger:docs/queue/VIEW-FEEL-REVIEW.md`), a session that wrote none of this page or its
kit. Read: `git diff c5b811b9b..claude/view-feel -- lab docs` at `886cf44f6`, VIEW-FEEL's own part `009e075a1..5ad2150c0`, and §5
(PHONE-WARM-READ's) against its rows. **No blocker**: docs and lab only, no default moves, and every number checked reproduces.*

**Checked and holding.**

* **The predictions came first.** §3 at `9ac9202ef` (14:20 UTC) and at the tip differ in one line, §4's heading; the first row was
  pushed at `b0b0f11f4` (15:08). The rows were taken on `09f3b3d04`, after the predictions and with the first-picture fix in.
* **The read reproduces.** `lab/devices/feel/read.py` on the two committed `rows.jsonl` gives `raw/view-feel/read.txt` byte for
  byte, and §4's tables are its numbers. §5.2's split recomputed from `raw/round-3-feel/feel.jsonl` gives the same medians (`g1`
  136 → 162 ms, 0 → 26 passed; `g8` 128 → 163, 14 → 23; `q24` 94 → 102, 2 → 7). §5.4's formula recomputed: 18.4 at 162 ms, 37 at
  136, 55 at 130, never at 120, and the crossing within 49 steps between 131 and 132 ms.
* **The kit.** The two test files: 36 tests pass. `decode-floor.patch` applies to the tip. Seven mutants: three killed (an arrival
  that never came read as 0; the round's `--opts` dropped; `window` dropped from the query), four survive (N2, N5).
* **The first-picture fix** (`release-page.js`) is right and confined: only an open with `during` steps keeps its first read, which
  is the mobile round's J `filling` and the feel cells; every other cell still reads the first picture after the fill, as before.
  The mobile round's J note is corrected in place, as the rules ask.

**Should fix, none blocking.**

* **N1. Every open of every cell now polls for "every frame arrived".** `run` starts `arrivedWhole` unconditionally (`page.whole =
  arrivedWhole(page)`), so the phone, desktop and mobile rounds' cells (K, G, T, E, D, J), which never ask for `whole`, now call
  `view.metrics()` ten times a second for up to 90 s: a message to the view worker, one to the downloader and the session's
  `link()` each time. Their earlier rows (round 3's 60 pairs, the mobile round's dry run) were taken without it, so a rerun of
  those cells on this kit adds an observer they did not have. VIEW-FEEL's own reads are not touched (every arm polls alike). Fix:
  start it only when the open's `steps` hold `whole`.
* **N2. The last step's wait is not tested by its test.** In `test_a_scroll_reads_its_last_steps_wait_for_its_picture` the last
  step is also the longest wait (30 then 250 ms), so `measures` returning the longest wait passes it (mutant survived). Make an
  earlier step the longest.
* **N3. One prediction read against §3's own rule.** §3: "Refuted where a decided ratio falls on the other side of 1 from the
  table." Every frame arrived on LTE, `q24` ×0.3–0.6 predicted, ×0.12 measured: the same side of 1, so **held, larger than
  predicted**, not "refuted low". Likewise the unshaped scroll back's `g1` ×3.03 is n.d. (§4's table says so); the refutation of
  "`g1` passes the fewest" rests on `q24`'s decided ×0.90 and stands.
* **N4. §4's decode time is the unshaped link's, unlabelled.** 294 ms is the median over the unshaped rows' 56 opens, all seven arms;
  the per-view 282 / 323 / 241 are the unshaped rows' three base arms. Over both links: 279 ms (`g1` 274, `g8` 318, `q24` 240).
  The claim (about twice the phone) stands either way.
* **N5. Cool `g1` "no slice passed" is a median.** §5.8 says the cool phone's `g1` passed no slice on the fast scroll back; of its
  seven cool opens, five passed none, the first 11 (at 139 ms a decode) and the sixth 2. Say "median 0, 5 of 7 opens none". The
  feel test's `READ` assertion compares the table with the constant it was built from; `FEEL_PAIRS` and feel's 25-minute default
  are untested (mutants survive): configuration, acceptable.

**Noted.** The turning order is a rotation, so each arm always follows the same one (`g8-again` after `q24-v0`); with a fresh
browser an open the carry-over is the host's heat and the servers' state, small here, but a shuffled block (the mobile round's
seed) would remove it.

**The dry run** (`lab/devices/release_round.sh dry feel`): **green**, 2026-12-03 20:18 UTC on `claude/view-feel`
  `1e19cc2ee` with this container's own series (`lab/devices/feel/series.sh`, 244 s on 4 cores; the four bundles' sizes equal §1's
  to the byte): 4 warm-ups and 9 opens, none failed, each view first once in each block of three, every open's five phases in
  order and every frame arrived in 4.8–5.5 s (Q 8) and 0.74–0.83 s (`q24`). Two departures, both from this container, not the
  kit: `lab/devices/headless_chrome.sh` needs podman, absent here, so `CHROME=` named a wrapper over the Playwright Chromium with
  the same flags (not committed); and `ss` is absent, so `prepare`'s check that the round's ports are free passed without looking
  (`|| true`) — a nit: on a host without `ss` that check is silently skipped.

**In plain words.** The page's numbers are what its rows say, and its guesses were written before the rows. The kit needs two small
repairs before it is used for the other rounds: a new background check that should run only when asked now runs in every test,
and one new test does not test what its name says. One prediction is called wrong where by the page's own rule it was right in
direction, only larger. Nothing here changes a default or blocks a merge.
