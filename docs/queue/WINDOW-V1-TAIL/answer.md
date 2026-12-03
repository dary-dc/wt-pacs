# WINDOW-V1-TAIL: how many decoded frames behind a moving reader, and should it follow the reader's speed

*Row WINDOW-V1-TAIL (`docs/queue-2026-11-30.md`), 2026-12-03. **Theory only: nothing built, run or timed; no fixture
opened.** Labels as `ask-model.md` §1: **(S)** source, **(M)** measured in this repository and cited, **(D)** arithmetic
on them, **(T)** this file's model, **(A)** assumed. Code read at `claude/eval-release` (`client/view/controller.js`
`memoryWindow`, `nearestGroups`); design read at `claude/window-v1` `6f2444596` (`ask-model.md` §13.3, §13.4 step 5).
Arithmetic: [`tail.py`](tail.py), its output [`tail.txt`](tail.txt).*

## 1 · The answer, short

* **The tail a turn needs is H = ⌈v · (L + δ)⌉ frames** (T): v the reader's pace, L one decode's latency, δ the wait
  for a free decoder when the turn comes. It does depend on the reader's speed, and on the device and the series.
* **But under O1 (d) the reader is held at the display's pace, which on frames from the cache is the decode rate
  R = N ÷ L** (`ask-model.md` §13.4 step 3b, D). So v · L ≤ N, and **H ≤ N · (1 + k)** whatever the device, the series
  or the hand: k the decodes a decoder must finish before it is free. With N = 3 decoders: **3** if the decoders are
  idle, **6** with one decode in flight each (the queue following the want, SCROLL-BACKLOG), **9** today (`perDecoder`
  2). Speed and device drop out (D).
* **Recommendation: a fixed count, not a share and not a speed: H = min(N · 2, ⌊(W − 1) ÷ 2⌋) = 6 behind on
  `dbts_b1` (W 15), 4 on `dbts_b_max` (W 9)**, the rest of W ahead. Against §13.3's ⌈0.3·W⌉ (5 and 3) it removes a
  turn's wait near the display's pace (45 ms on `dbts_b1`, the phone; 110 ms on `dbts_b_max` at 9.4 slices/s, phone,
  decode assumed); against today's centred 7 and 4 it gives `dbts_b1` one frame more ahead and is the same on `dbts_b_max`.
* **The other side**: a pace-following tail ⌈v̂ · (L̂ + δ)⌉ would keep 3 at 9.4 slices/s instead of 6 and give the
  three frames to the ahead side, which matters only on a link that does not keep up, after a rest that refilled the
  ahead side: each frame there lengthens the next burst by 1 ÷ (v − μ), 0.29 s at 9.4 slices/s on LTE 22 (D), so
  ~0.9 s for three. It costs a pace estimate, a latency estimate and the state to carry them.
* **Groups of 8**: a turn into the group behind needs that group's whole chain, ~8.5 L (1.1 s on the phone, M), so the
  tail it needs is 11 frames at 9.4 slices/s on the phone and ~29–31 at the display's pace (D), more than the two-group
  window (16) holds. No tail share fixes G 8 when the window is smaller than the series; only G 1 does (GROUPS). Today
  that case is no fixture: clips are held whole and DBT views are G 1 (Amendment 9), but Amendment 9 forbids a rule that
  rests on a clip fitting in memory.

## 2 · The model (T)

A reader steps at pace v. At a turn, the k-th frame behind the reader's frame c is needed (k − 1) ÷ v after the first
step back. Frames c − 1 … c − H are held decoded (the tail). Frame c − H − j (j ≥ 1) is in the cache (every passed
frame was fetched; the cache keeps every coded frame, Amendment 1) and is read in ~9 ms (M, KEPT-READ: OPFS), so it waits
only for a decoder: δ, then L. Its want starts at the first step back even before the direction flips, since the tail
slides one frame a step (`controller.js` `#toward` flips after two; §13.2). With N decoders it is ready at
δ + L · ⌈j ÷ N⌉. No wait iff δ + L · ⌈j ÷ N⌉ ≤ (H + j − 1) ÷ v for every j:

* for v ≤ R = N ÷ L, j = 1 binds: **H ≥ v · (L + δ)**; every later j then holds (D);
* for v > R no H suffices on a long backward leg: the decoders fall behind by v − R frames a second. Under O1 (d) the
  reader is not let past R from the cache, so v > R does not arise there (§13.4 step 3b).

δ, the wait for a free decoder (T): **0** if a decoder is idle; up to **L** with the decode queue following the want
(SCROLL-BACKLOG: a queued frame no longer wanted leaves the queue, but a decode in flight runs to its end); up to **2 L**
today, where each decoder holds `perDecoder` = 2 (§13.3 *decode reach*). The moving reader keeps the decoders busy a
share v ÷ R of the time, so the worst case is the one near the display's pace.

**The bound.** v ≤ R = N ÷ L gives v · (L + kL) ≤ N (1 + k). It holds for any L, so it holds when three decoders
contend for the cores and each decode slows (KEPT-READ: 51 → 103 ms a frame on one 4-vCPU host, M), as long as L and R
are the same device's, since the display's pace slows with them.

## 3 · The numbers (D, `tail.txt`)

Inputs. **L, phone**: 133–135 ms a `dbts_b1` view frame, three decoders busy, one phone (M, VIEW-FILL-PHONE-DIAGNOSIS,
as READER §3 cites it); R = 22.4 a second (D; ~21 painted, M). **L, desktop**: no laptop or desktop figure for the view
was found; the only desktop-class one is 97 ms a `dbts_b1` G 1 Q 8 frame through WebCodecs, one cloud host at 1× (M,
`docs/av1/README.md`, groups shard 1; 132 ms on dav1d-WASM). R = 30.9 with three uncontended decoders (D, an upper
bound: contention halves it, KEPT-READ). **`dbts_b_max`**: 3328×4096 against `dbts_b1`'s 2560×3328, decode time
scaled by pixels ×1.6 (**A**: unmeasured; whether a phone decodes its level-6 view at all is unmeasured,
`docs/av1/series.md`). **G 8**: a chain of 8 at ×1.06 a frame (M, `groups.md`: 6 % on WebCodecs). W from
`memoryWindow` (D): 15 and 9.

Frames needed behind, at 5 / 9.4 / 25 slices a second (25 is above both devices' R on `dbts_b_max` and the phone's on
`dbts_b1`: there the reader is held at R under O1 (d), and the figure at R is the bound N (1 + k)):

| series, W | device | L | δ = 0 | δ = L (queue follows the want) | δ = 2 L (today) | wait at ⌈0.3 W⌉, δ = L |
| --- | --- | --- | --- | --- | --- | --- |
| `dbts_b1` G 1, 15 | phone | 134 ms | 1 / 2 / 4 | 2 / 3 / 7 (6 at R) | 3 / 4 / 11 (9 at R) | 0 / 0 / 45 ms at R |
| | desktop | 97 ms | 1 / 1 / 3 | 1 / 2 / 5 | 2 / 3 / 8 | 0 / 0 / 0 |
| `dbts_b_max` G 1, 9 | phone | 214 ms (A) | 2 / 3 / 6 | 3 / 5 / 11 (6 at R = 14) | 4 / 7 / 17 | 0 / **110** / 214 ms at R |
| | desktop | 155 ms (A) | 1 / 2 / 4 | 2 / 3 / 8 (6 at R = 19) | 3 / 5 / 12 | 0 / 0 / 155 ms at R |
| `dbts_b1` G 8, 16 (two groups) | phone | 8.5 × 134 ms | 6 / 11 / 29 | 7 / 12 / 32 | 8 / 14 / 36 | a group behind: 0.42 s at 9.4, entering it at its last frame |

A wait is the first step back's frame late by (L + δ) − H ÷ v; the later steps keep up while v ≤ R (§2). The 100 ms line
(`ask-model.md` §13.3, *tail*) is crossed only on `dbts_b_max` at the reader's pace on the phone and at R on both, and
at G 8.

**What a frame behind takes from ahead.** W is fixed, so H frames behind leave W − 1 − H ahead (T). Ahead serves two
cases. *A link that keeps up* (μ ≥ v): a frame fetched from the wire needs RTT + 8b ÷ G + L ahead of its step; on
`dbts_b1`'s view (b 0.464 MB, M) that is 2 / 3 / 7 frames at 5 / 9.4 / 25 slices/s on LTE 50 for the phone, 1 / 2 / 5
on CLEAN 90 (D); from the cache, the same ⌈v (L + δ)⌉ as behind. With H = 6 and W = 15, 8 ahead covers every case to the
phone's R; with W = 9 (`dbts_b_max`), 4 ahead, and its frames' bytes and decode are larger and not measured here, so the wire case is not derived. *A link that does not keep up*
(μ < v, READER §3: the view on LTE 22 and LOSS 20 at 9.4 slices/s): the ahead side is set by arrivals, not memory, and
the tail is free while it drains; it binds only when a rest lets the link refill the ahead side to W − 1 − H, and then
each frame moved behind shortens the next burst by 1 ÷ (v − μ): 0.29 s at 9.4 on LTE 22, 0.25 s on LOSS 20, 0.05 s at 25
(D). The first pass itself is not shortened by any split (`ask-model.md` §13.4 *What no window can do*).

## 4 · Where a fixed share is enough, and where speed would change the answer

* **Enough**: `dbts_b1` at G 1, both devices, every pace up to the display's, with the queue following the want:
  ⌈0.3 W⌉ = 5 leaves at most 45 ms (phone at R), today's 7 none, the recommended 6 none (D). On a desktop at reading
  paces any tail of 2 or more is enough.
* **Not enough**: small W on a slow decoder: `dbts_b_max` on the phone needs 5 at 9.4 slices/s and 6 at R, against
  ⌈0.3 · 9⌉ = 3 (D on A); and today's backlog (δ = 2 L) everywhere near R. A share of W is the wrong unit: the need is
  set by the decoders (N (1 + k)), not by the memory.
* **Where speed would change it**: only where W is too small to hold N (1 + k) on both sides, 2 N (1 + k) + 1 = 13
  frames with the queue following the want. `dbts_b_max` (W 9) is such a series; there a slow reader could give ahead
  what a fast one needs behind, but the same frames are needed ahead from the cache at the same pace, so the centred
  split is already the fair one (D).

## 5 · Recommendation, its other side, and the cell that would refute it

**Recommended**: behind a moving reader keep **H = min(2 N, ⌊(W − 1) ÷ 2⌋) frames**, N the decoder count (6 at N = 3),
and at G > 1 at least one whole group, as §13.3 says. One constant from a quantity the client already has, no pace state.
It assumes SCROLL-BACKLOG's queue (δ ≤ L); without it the constant is 3 N = 9 and `dbts_b1`'s centred 7 is closer than
any share. For §13.3: the 0.3 share's "A" is replaced by this derivation; step 5's prediction becomes "behind 7 → 6,
ahead 7 → 8 on `dbts_b1`; `dbts_b_max` unchanged at 4 / 4".

**The other side**: a tail by the reader's measured pace, ⌈v̂ (L̂ + δ)⌉, gives a reader at 9.4 slices/s three frames
more ahead on `dbts_b1` (~0.9 s more burst after a rest on LTE 22, D) and nothing on a link that keeps up. It needs a
pace estimate and a decode-latency estimate and is wrong the moment the reader speeds up before turning: a reader who
accelerates to R then turns needs the full 2 N anyway. Not recommended while O1 (d) holds the reader at R; to revisit
if O1 (e) (two speeds, §13.7) is taken, since past V the reader is no longer held at R and §2's bound no longer holds.

**The cell that would refute it**: R2's turn legs (READER §4: a second pass from the cache, then back) on `dbts_b1`'s
G 1 view, at the display's pace, on the phone or on the headless rig with SCROLL-BACKLOG's slowed decoder at 134 ms a
frame, three decoders; arms H = 3, 6 and 7 (today) interleaved with an A/A arm, by the noise rule. **Predicted**: H = 6
and 7 tie, no turn step later than its period by more than the A/A spread; H = 3 late on the first steps back by up to
~0.13 s. **Refuted** if H = 6 shows a turn wait beyond the spread (δ above L: the bound is wrong) or H = 3 shows none at
R (δ near 0: N alone is enough and the constant should be 3). Then `dbts_b_max` on the desktop at G 1, H = 3 against 4,
for the small W.

## 6 · Fixtures and limits

`dbts_b1` (system B, 50 frames of 2560×3328, its Q 8 view; W 15) and `dbts_b_max` (53 frames of 3328×4096; W 9), by
metadata only. L on the phone from one phone, measured with three decoders busy; on the desktop from one cloud host,
one decoder, at 1×; `dbts_b_max`'s L assumed from pixels; a phone's level-6 decode unknown. Turn detection, OPFS reads
(~9 ms) and paint are left out of L (they add to it equally on every arm). The model is a pipeline bound, not a
simulation of `pump`'s dispatch; KEPT-READ shows that dispatch can put the reader's group behind two others (×1.48),
which is δ larger than L, and what SCROLL-BACKLOG's queue and the reader's frame first (§13.4 steps 3, 4) remove.
Nothing here was run on a phone or a browser.

## 7 · In plain words, for the owner

When a reader scrolls through a DBT stack and turns back, the slices they just passed must still be decoded in memory,
or the first steps back wait for the decoder. How many is enough depends on how fast they scroll and how slow the
decoder is: a slice takes about 0.13 s to decode on the phone, so at 9 slices a second about two or three slices behind
cover a turn. Because we hold the reader to the speed the device can show (O1 (d)), the fastest possible reader is
exactly as fast as the decoders, and the count stops depending on speed or device: six slices behind (two per decoder)
always cover a turn. So I recommend keeping a fixed six behind (fewer if memory holds less than thirteen frames, then
half), not 30 % of the window as proposed and not a value tracking the reader's speed. Today's release keeps seven,
which already works for our main fixture; the change matters for very large frames (`dbts_b_max`), where 30 % would
leave a visible tenth of a second on the phone. A speed-following rule would win back under a second of smooth
scrolling after a pause on a slow link, at the price of more state. All of this is arithmetic on measured decode times;
one interleaved turn cell, described above, would confirm or refute it.
