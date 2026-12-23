# How many frames must *nearby* hold ahead so that a frame owed when Wi-Fi is lost is not late?

*2026-12-23. Follows [`first-version-trial.md`](first-version-trial.md): §5 refuted P1 (with one frame ahead, a frame owed
at Wi-Fi lost was late in 2 of 12 W-read rounds, by up to 0.28 s), which by [`first-version.md`](first-version.md) §5
makes *nearby*'s depth the next question; §6 then removed the server's slow start. Emulation only: behaviour, and
differences between depths interleaved on one runner, never a phone's times. Sections 1–4 are **pushed before the first
counted run**.*

## 1. The decision

How many frames the first native version's *nearby* must hold ahead at the reading pace, `P` = 0.937 s.

| outcome | leads to |
| --- | --- |
| `k` = 1 is never late, at any switch moment | *nearby* needs nothing beyond one frame ahead; the design keeps its line |
| `k` = 1 is late only where theory (§2) says, `k` = 2 never | the floor is the `k` of §2's rule, 2 at this pace; *nearby*'s memory window (56–383 frames on the fixtures, `first-version.md` §2) is above it once filled, so nothing is built: the design states the floor and where it binds |
| `k` = 2 is late too | a cost §2 does not hold; read from the rows before a depth set by the pace is considered |

## 2. Theory (*derived* from §6's rows, the fixed server)

A reader `k` ahead asks frame `i` `k · P` before it is due. Let Wi-Fi be lost `φ` after frame `i`'s ask. The frame is owed
at the switch only while it is not yet whole, `φ < T_w`, its ask-to-last-byte on the warm connection. A reconnect arm
asks it again on the new connection and has it whole `W` after the loss. It is due `k · P − φ` after the loss, so it is
late exactly when

> `k · P − W < φ < T_w`, by `φ − (k · P − W)`.

There is no such `φ` when `W + T_w ≤ k · P`: the floor is **`k = ⌈(W + T_w) / P⌉`**. The move keeps the bytes it has, so
this band is the reconnect arms' only.

From §6.1's fixed-build W-read rows (run 51415129292, 36 runs, [`rows/2026-12-23-new-connection-transfer/counted/fixed/W-read/`](../../../lab/switch-client/rows/2026-12-23-new-connection-transfer/counted/fixed/W-read/)),
*measured*:

* `W` = **0.6263–0.6273 s** in all 10 reconnect-arm runs whose frame 4 was owed: asked again 0.286–0.287 s after the loss
  (`S` 0.2 s + `D_rt` + one `R`), whole 0.340 s after that.
* `T_w` = **0.3364–0.3370 s** in all 21 runs whose switch fell after frame 4 was whole.
* Due after the ask: 0.935–0.937 s (the ask runs up to 2 ms behind its schedule).
* At `φ` = 0.3025–0.3049 s the owed frame was on time by **3.5–6.2 ms** (6 runs), the closest any run came.

So at `k` = 1, `W + T_w` = 0.964 s > `P`: the band is **0.3085 < `φ` < 0.337 s**, 29 ms wide (3.1 % of `φ`'s range), late
by at most 29 ms. At `k` = 2, `W + T_w` < 2`P` by 0.91 s: no band; `k` = 2 holds while `W` < 1.54 s, i.e. while the new
connection is ready within about 1.2 s of the loss. §2 of `first-version.md` read `k` = 1's condition as `k · P` against
the wait alone; the owed frame was asked up to `T_w` before the loss (corrected there in place).

The trial's W-read cannot show the band: at its seed `φ` is drawn in the same sequence as §6's run (the six runs a
round are shuffled before `φ` is drawn), and none of its 12 `φ` falls in 0.3085–0.337 s (0.3024, 0.3034 and 0.3048 come
closest). Hence a second cell aimed at the band.

## 3. Protocol

* **Fixtures.** §3 of `first-version-trial.md` unchanged: one GitHub `ubuntu-24.04` runner, every run in one job;
  client ↔ router links `netem delay 40ms rate 20mbit limit 10000` (`R` 80 ms, 20 Mbit/s, no loss); 48 frames of 607 232
  random bytes; *W*: Wi-Fi's address and routes removed, mobile's default route 0.2 s later; `--trigger os`; the
  product's `series-server --raw-quic` with its defaults built at this branch's tip (the quinn-proto patch of §6 in),
  restarted for every run.
* **Arms.** Reconnect, make-before-break, move (§3 of the trial), each at `--ahead 1` and `--ahead 2`: six runs a round,
  shuffled by the cell's generator, then `φ` drawn, the same for the round's six (`first_version.py --depths 1,2`).
* **Seed** 20261223; each cell's generator `20261223 × 100 + i`, `i` its place in the driver's list: W-read 0,
  W-read-edge 6.
* **Cells**, 12 rounds each, in this order:
  1. **W-read**, as the trial: frames 0–11, `φ` uniform over 0 to `P`.
  2. **W-read-edge**: as W-read, `φ` uniform over 0.29–0.35 s, the band and 20 ms either side. At this seed its 12
     `φ` (*derived* from the generator): 0.3187, 0.3496, 0.3223, 0.3461, 0.3273, 0.2993, 0.3262, 0.2904, 0.3181,
     0.3459, 0.3359, 0.3378 s.
* **Reading.** `first_version_rows.py` per depth; [`nearby_depth_rows.py`](../../../lab/switch-client/nearby_depth_rows.py):
  per run `φ`, the owed frame's `W` and its slack (due less last byte), every frame's lateness; the counts below. A miss
  (no switch, no `done`, a due frame never whole, a non-zero exit) is counted, not dropped.
* **Workflow** `native-nearby-depth.yml`, on a push to this branch only; rows leave as an artifact and are committed.

## 4. Predictions (*derived*, §2), each refuted as worded

| | prediction | refuted if |
| --- | --- | --- |
| N1 | `k` = 2: no frame late in any arm, either cell; the owed frame's slack 1.871 s − `W` − `φ`, 0.90–1.25 s | any late frame at `k` = 2 |
| N2 | `k` = 1, reconnect arms: a late frame only at `φ` in the band, 0.304–0.342 s with 5 ms for the edges; W-read: none (no `φ` there) | a late frame outside 0.304–0.342 s |
| N3 | `k` = 1, reconnect arms, W-read-edge: late at every `φ` in 0.314–0.332 s (rounds at 0.3187, 0.3223, 0.3273, 0.3262, 0.3181: 10 runs), each by `φ` − 0.3085 s ± 5 ms (0.010–0.019 s); at 0.3359 and 0.3378 s, within 1 ms of `T_w`, either | an on-time frame at `φ` in 0.314–0.332 s, or a lateness off by more than 5 ms |
| N4 | the move: no late frame at either depth | any |
| | `W` 0.62–0.64 s in every reconnect-arm run with a frame owed, at both depths | read, not a verdict |

**Bytes** (*theory*): the depth moves when a frame is asked, not what is sent; each frame is sent once but the one
owed at a reconnect, asked again whole at either depth (§6.1: 1.075× for the reconnect arms, the move 1.009×). No
controller trace is taken here.

## 5. Results (measured, 2026-12-23)

Run 51427584719 at `218c4c6f9` (this page pushed before it at `d9765dcf7`), both cells on one `ubuntu-24.04` runner
(4 cores, AMD EPYC 7763, kernel 7.0.0-1020-azure); no core above 30 % busy in any second, so the host did not saturate.
**Misses: 0 of 144 runs.** Rows: [`rows/2026-12-23-nearby-depth/`](../../../lab/switch-client/rows/2026-12-23-nearby-depth/)
(`counted/depth.tsv` one line a run, `counted/depth.txt` the counts, `counted/kK/summary.txt` the trial's reading per
depth). Times are differences on this runner, not a phone's.

| | result | verdict |
| --- | --- | --- |
| N1 | `k` = 2: no late frame in 72 of 72 runs; the owed frame's slack 0.919–1.244 s (24 runs) | holds |
| N2 | `k` = 1, reconnect arms: no late frame outside 0.304–0.342 s; W-read none (as predicted, no `φ` in the band) | holds |
| N3 | `k` = 1, reconnect arms, W-read-edge: late at all 5 `φ` in 0.314–0.332 s, both arms (10 of 10 runs), by 0.008–0.018 s, each 1–2 ms under `φ` − 0.3085 s; at 0.3360 and 0.3378 s frame 4 was whole before the loss: on time | holds |
| N4 | the move: no late frame at either depth (48 runs) | holds |
| | `W` 0.6255–0.6271 s in all 48 reconnect-arm runs with a frame owed, both depths | as §2 |

The band's lower edge, read from the rows: on time by 10.3–10.6 ms at `φ` 0.2994 s, late by 8.3–9.1 ms at 0.3182 s, so
0.3095 s (theory 0.3085 s); its upper edge is `T_w`: frame 4 whole at `φ` 0.3360 s. Make-before-break and plain
reconnect are the same here: Wi-Fi is lost abruptly, so the old connection has nothing left to finish.

**Verdict (scope: this emulation, one runner, `R` 80 ms, 20 Mbit/s, no loss, 593 KiB frames, `S` 0.2 s, `D_rt` 1–2 ms,
the server with §6's BBR fix, `P` 0.937 s).** One frame ahead is late whenever Wi-Fi is lost in the last 27 ms of the
owed frame's transfer, by up to 27 ms, exactly where `k · P − W < φ < T_w` puts it; two frames ahead are never late, with
0.92 s to spare. The floor is `k = ⌈(W + T_w) / P⌉`: **2** at this pace. *Nearby* holds its memory window ahead once
filled, 56–383 frames on the fixtures (`first-version.md` §2), far above 2; so nothing is built: the floor binds only
while *nearby* fills, at a series' start and after a jump, the two cases the first version already leaves uncovered.
A phone's `S` and `D_os` enter `W`: `k` = 2 holds while the new connection is ready within about 1.2 s of the loss
(*derived*); no phone row.

**Loser re-checked once.** `k` = 1 lost to its band, not to its build: the band's place and size are the theory's to
1 ms, and the transport under it is §6's fixed server, which no longer adds the ProbeRtt stall. A `k` = 1 that never
loses would need `W + T_w ≤ P`: a ready time under 0.26 s with `S` 0.2 s, or an ask by offset (§4 of
`first-version.md`), which leaves only the frame's missing part to wait for (*derived*).

**For the owner, in plain words.** When Wi-Fi drops while the next image is arriving, the app has to fetch that image
again over mobile data, which here takes about 0.63 s. With only one image held ahead the reader is safe unless Wi-Fi
drops in the last few hundredths of a second of that image's download: then the image shows up to 0.03 s late. With two
images held ahead it never happened, with almost a second to spare. The app's normal setting already holds dozens of
images ahead once it has loaded them, so nothing needs to change; the only moments at risk are the first second of
opening a series and right after a jump, which were already known. Emulated times, not a phone's.
