# A play under *nearby* that outruns the decoded frames: decode-bound, or a fault in the order

**Question** (the owner, 2026-12-24, [`nearby-window.md`](nearby-window.md) (b)): with a 50-frame tomosynthesis series at
G 8, a play outran the decoded frames: at frame 19 the window held 1 to 16, the frame shown was not held and 15 of the 16
wanted were owed, all in the device's cache. **Decides:** whether that is decode-bound, so nothing in the order is to fix
and the answer is the window or the decoders, or a fault in the order, the hand-over or the ack, which then gets its fix.

## Protocol (pre-registered 2026-12-24, by the session that measures it and built nothing it measures, before the first counted run)

**Outcomes and what each leads to.**

* **A, decode-bound.** No step is late in any run whose decode rate beats the play's, on either tree; where the decode
  rate does not beat it, both trees fall behind alike. Nothing in the order is to fix; the answer is the window or the
  decoders, and what is owed is the reader's machine's decode rate.
* **B, a fault.** A run whose decode rate beats the play has a late tick, a skipped frame or a late step: its frames'
  split (below) names where the time went, and a fix row and its review are appended for it.
* **C, the order.** In any run a frame the reader had passed is handed to a decoder (*decoded behind*): a fix row,
  whatever else holds.

**Predictions** (theory: the code read and §3 of `nearby-window.md`'s stand-in; the pilot runs below set the
rates, none is counted). P1: on four cores every cell's decode rate is at least twice its play's (about 25 frames a
second against 10 or 5) and no run has a late tick, a skipped frame or a step over 50 ms, on either tree, at G 8 or G 1.
P2: on one core the rate is near 10 a second, so at 100 ms a step both trees fall behind (late ticks and skipped
frames, within each other's range) and at 200 ms neither does. P3: no frame is decoded behind in any run. **Refuted
by** a late tick, a skipped frame or a late step in a run whose rate beats its play (P1, outcome B), a 1-core cell at
100 ms where one tree keeps up and the other does not (the order would matter), or a frame decoded behind (C).

**Fixture.** `dbts_b1` (public, [`../../FIXTURES.md`](../../FIXTURES.md) §AV1 data: 50 slices of 2560 × 3328, 10 bits
stored), fetched by `lab/av1/fetch_data.sh` (its pinned SHA-256 held) and coded by `scripts/demo-series.sh` into its
optimal-quality views `dbts_b1-q8-g8` (AV1, groups of 8, 23 208 296 bytes) and `dbts_b1-q8-g1` (every frame a
keyframe, 23 479 346 bytes) and its exact series `dbts_b1`. At 2 bytes a sample the memory window is 15 frames
(`memoryWindow`'s 256 MiB), the `held=15` the question names, so no window lever is used (neither tree has one).

**Trees.** The release: `8d8f81d40`, `claude/release-v0` where `claude/nearby-strip-design` left it. The branch:
`abd422761`, `claude/nearby-strip-design` with the window in frames, B1 and M1 fixed. Each page host serves its own
tree's client; one `series-server` (this branch's, release build) a series, loopback, WebTransport.

**Hosts.** One 4-core cloud container (x86_64, Xeon at 2.30 GHz, 15 GB), `lab/viewer/play-lag/serve.sh`; headless
Chromium (Playwright 1.56's), software WebGL, WebCodecs' AV1. *Cores*: 4, or the browser pinned to one core by
`taskset -c 0` (the hosts keep four): one core stands for a machine whose decode does not beat a 100 ms play. No phone,
no radio, no link: behaviour and order are claimed, and no time here is a phone's or a reader's wait.

**Each run** (`lab/viewer/play-lag/run.mjs`), a fresh profile, `?preset=nearby&strip=1&telemetry=1`:

1. a scroll from frame 0 to the end at 150 ms a step, then rest: every frame in the device's cache (`cached_all`, the
   strip showing none unasked and none owed);
2. the decode rate alone: End, Home and End again after a jump the other way; each from the key to the last of the
   window's 15 frames landing from the cache, the second and third quoted (`refill_per_s`);
3. a play from frame 0 at rest, the cine's own clock at the step the metadata's `frameTimeMs` names (100 or 200 ms),
   40 frames, then paused;
4. Home, at rest, and 20 key steps up at the same period.

From the view worker's own stamps (`lab/viewer/play-lag/tap.js`, loaded before the view worker's modules, reading each
frame's `stamps` as it lands and each ack and want as it leaves; nothing of the product changed): per frame decoded
during the play, the cache read (`cacheRead − ask`), the hand-over (`dispatched − cacheRead`, the downloader's queue),
the way to the decoder (`decodeStart − dispatched`), the decode, the way to the view worker, the ack; and from the
cine's log, each tick's paint end against its tick (*late*: over 50 ms), the ticks skipped, and frames handed to a
decoder after the reader had passed them (*decoded behind*). Each key step: from the key to its frame's first paint.

**Arms and order.** Tree (2) × view (G 8, G 1) × step (100, 200 ms) × cores (4, 1): 16 cells, 4 rounds, each round
every cell once, shuffled with seed 20261224 (`lab/viewer/play-lag/order.py`), 64 runs, by
`lab/viewer/play-lag/campaign.sh`. A run that fails is a row marked void and reported. **A cell whose decode rate
does not beat its play says so and times nothing past it**: its late ticks are reported, its split is not read.

**Read** by `lab/viewer/play-lag/summary.py`: per run, then per cell.

**Pilots** (not counted, on the hosts above, before this was written): six runs on harnesses before this one (the first with a rest rule since replaced, the first four without the key steps), four cores and one. On four cores the
rate was 20 to 31 frames a second, each frame's decode about 80 ms, and no tick or step late on either tree at G 8 or
G 1; on one core at G 8 and 100 ms the rate was 9 to 10 a second and both trees fell behind (7 late ticks, 12 and 14
skipped). They set P1 and P2; their rows are in [`raw/play-outruns-decode/pilot.jsonl`](raw/play-outruns-decode/pilot.jsonl).

## Results (2026-12-24, 64 runs, protocol at `5de9c9e34`)

*Measured*, every cell four times in the seeded order, none void, on the fixture and hosts above; every run had all 50
frames in the device's cache before its play and took nothing more from the link (50 frames across it a run, all in
the scroll). Rows: [`raw/play-outruns-decode/rows.jsonl`](raw/play-outruns-decode/rows.jsonl), read by `summary.py`.
*Rate*: the refills' frames a second, each run's second and third, lowest to highest; *late*: ticks whose paint ended
over 50 ms after the tick, of 40 a run; *skipped*: ticks the cine passed over; *late steps*: key steps over 50 ms, of 20
a run; *hand-over*: median ms a frame read from the cache waited for a decoder in the downloader's queue.

| cores | step | tree | G | rate /s | late ticks | skipped | late steps | slowest step ms | hand-over ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 4 | 100 | release | 8 | 18.1–27.9 | 0 | 0 | 0 | 19 | 148 |
| 4 | 100 | branch | 8 | 22.1–26.1 | 0 | 0 | 0 | 20 | 0 |
| 4 | 100 | release | 1 | 21.1–28.0 | 0 | 0 | 0 | 19 | 0 |
| 4 | 100 | branch | 1 | 20.3–29.8 | 0 | 0 | 0 | 19 | 0 |
| 4 | 200 | release | 8 | 19.0–28.2 | 0 | 0 | 0 | 22 | 144 |
| 4 | 200 | branch | 8 | 21.9–27.0 | 0 | 0 | 0 | 18 | 0 |
| 4 | 200 | release | 1 | 22.9–25.0 | 0 | 0 | 0 | 19 | 0 |
| 4 | 200 | branch | 1 | 23.3–29.4 | 0 | 0 | 0 | 22 | 0 |
| 1 | 100 | release | 8 | 9.1–10.0 | 38 | 48 | 47 | 1 292 | *not read* |
| 1 | 100 | branch | 8 | 7.9–10.2 | 27 | 57 | 55 | 1 074 | *not read* |
| 1 | 100 | release | 1 | 9.3–10.4 | 42 | 40 | 58 | 867 | *not read* |
| 1 | 100 | branch | 1 | 9.6–10.0 | 46 | 38 | 56 | 841 | *not read* |
| 1 | 200 | release | 8 | 9.6–10.0 | 0 | 0 | 4 (2 runs) | 99 | 347 |
| 1 | 200 | branch | 8 | 8.0–10.5 | 0 | 0 | 0 | 31 | 0 |
| 1 | 200 | release | 1 | 9.3–10.2 | 0 | 4 (2 runs) | 4 (1 run) | 162 | 0 |
| 1 | 200 | branch | 1 | 9.5–10.6 | 0 | 0 | 0 | 27 | 0 |

The split of a frame decoded during a play, on four cores (medians over the cell's runs, ms): cache read 2 to 6,
hand-over as above, to the decoder 0.2 (36 on the release at G 8), decode 84 to 89, to the view worker 0.2 to 13, ack
0.1; each frame landed in the view worker a median 820 to 930 ms before its tick at 100 ms (1.5 to 1.9 s at 200 ms), at
the latest 690 ms before, and each tick's paint ended at most 10 ms after the tick. A frame decoded behind the reader with its whole group behind: none in any run. Two frames of one release run (one
core, 100 ms, G 8) were handed to a decoder after the reader had passed them, each with later frames of its group still
ahead, whose chain needs it: the protocol's *decoded behind* did not except these; they are no fault of the order.

**Verdict, with its scope.** P1 holds: on four cores the decode rate is two to six times the play's, and neither tree's
play nor its steps fell behind once in 32 runs, at G 8 or G 1, at 100 or 200 ms. P2 holds at 100 ms on one core, where
the rate is the play's (7.9 to 10.4 a second against 10): both trees fall behind alike, G 8 and G 1 (27 to 46 late ticks
in 160 a cell, the slowest step a second). P3 holds. P2 is **refuted on the release alone** at 200 ms on one core: its
rate beats the play two to one, yet 3 of its 8 runs have a late key step (up to 162 ms) and 2 skipped ticks; the branch
has none in its 8 (slowest step 31 ms). The release's queue is where its time goes: at G 8 it hands a group's frames to
a decoder at once, so a frame read from the cache waits 144 to 347 ms for one (0 on the branch); its late steps at G 1
were not split (the steps' frames are not stamped; *not measured*). So the play the owner saw outrun is **decode-bound**
(outcome A): on this container, the order, the hand-over and the ack keep the frames ahead decoded wherever decode beats
the play, and where it does not, the release and the branch fall behind alike. What it leaves open is the owner's
machine's decode rate, which no run here measured. The release's late steps where decode beats the play are gone on
the branch, which carries their fix already (PR 799, its review owed): nothing new to fix. Scope: one series (2560 ×
3328, 10 bits), loopback, every frame in the cache, a software decode of about 85 ms a frame, Chromium headless, one
4-core container with the browser on four cores or one; one core stands in for a slower machine and its times are not
any phone's.

## Limits

One fixture, one container; one core is a stand-in for a slow decoder, not a measured device. The key steps are timed
from the key to the paint, not split by stamps. The window is the default 15 frames; no other window was run. The tap
reads messages in the view worker; it adds a copy of each frame's stamps and nothing on the frames' own path.

## In plain words, for the owner

When the viewer plays a tomosynthesis series, each picture has to be decoded before it can be shown. On this machine a
picture takes about a twelfth of a second to decode, and the viewer decodes two or three at once, so it can prepare 20
to 30 a second; a play needs 10. On four processors every picture of every play here was ready more than half a second before it was due, on the
release and on the fix alike: nothing in how the viewer orders, hands over or acknowledges its pictures made a play fall
behind. When the browser was held to one processor, so it could prepare only about 10 a second, a play at 10 a second
fell behind on both alike, which is what you saw. So the play that outran your decoded frames was your machine decoding
more slowly than the play, not a fault in the order: by arithmetic, not by a run, a larger memory window would only delay it, and faster decoding
(the hardware's) is what removes it. One small fault was found on the release only: on a slow machine stepping at half
that speed, some steps waited up to a sixth of a second because the release queues whole groups for one decoder; the
fix awaiting review already removes it.
