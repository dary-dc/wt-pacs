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
