# The lossless press with lists only, against today

*Question, one:* how long does a lossless press wait with lists only (`docs/WIRE.md` §The list) against today, at rest
and during a fill? [`lists-only-against-today.md`](lists-only-against-today.md) §1 could not run it: no optimal-quality
view and its exact series in its container. Protocol written 2027-01-02 by this row's session before any counted row;
the smoke and the pilot run uncounted beside its writing.

## 1 · Arms, rig, fixture

**Arms:** T, L6 and L2 of [`lists-only-against-today.md`](lists-only-against-today.md) §1, unchanged: T `claude/release-v0`
at `8f4e57e668`, `--release`; L6 and L2 this branch (the trial's tree, `27eebeff2a` and its rig), `--release --features
lab-levers`, at W = 6 and 2 MiB; all `--congestion bbr-bound --initial-window-bytes 240000`. Between `27eebeff2a` and
`claude/ordered-list-only`'s newest reviewed tip `8e382b232b` only the native client, a controller test and docs
changed, not the server or the page (**read**, `git diff --stat -- server client`), so L is the newest version of the
page and the server.

**The pair (the fixture).** `scripts/demo-series.sh` on the public set `dbts_b1` (`lab/av1/data.json`: NCI Imaging Data
Commons, collection `ea1141`, CC BY 4.0, DOI 10.7937/2bas-hr33), the repository's ingest at its pins (aomenc 3.15.1,
dav1d 1.5.4, OpenJPH 0.31.0, built here from source by `ingest/tools.sh`), 324 s on this container's 4 cores:

| series | what | bytes | a frame |
| --- | --- | --- | --- |
| `dbts_b1` | the exact series, HTJ2K, 50 frames 2560 × 3328, 10 bits stored | 107 410 091 | frame 0: 2 113 277 |
| `dbts_b1-q8-g8` | its optimal-quality series, AV1 Q 8, G 8, depth 10, the deployed first series (`deploy/README.md`) | 23 208 296 | 449 154–472 041 (frames 0–15) |

`scripts/pair-check.mjs` passed it (nothing left out). *Limits:* one series, one modality (DBT), one view setting, a
press on frame 0 only; real decoding in headless Chromium (AV1 by WebCodecs, HTJ2K by the page's WASM decoder), on the
container's CPU, not a phone's.

**Rig.** [`against-today.mjs`](../../../lab/want-message/against-today.mjs) with `PAIR` and `VIEW`: one `series-server
--root` a tree and flags serves the view and its exact series, each by its id's bytes in hex as `scripts/demo-pair.sh`
lays them; the page dials the view and names the exact series with `?exact=`; `server/dev-server.py --exact-metadata`.
Two new cells:

* **PRESS**, at rest: 3 s after the opening's fill, `l` on frame 0, the frame in view. Nothing is under way.
* **PRESS-FILL**, during the fill: 300 ms after the first picture, `l` on frame 0, while the opening's fill runs.

Judged, each: the press's wait, from `l` to the label written *✓ Lossless*, which the page writes only once the exact
frame's XXH3-64 digest matched and it painted (`client/README.md` §Optimal quality, exact on request). A press not so
labelled in 15 s counts 15 s; a *Lossless check failed* is reported.

*Changed from the trial's rig (decided before any counted row):* node and Chromium run under `taskset -c 0-2`
(`against-today.sh` with `PAIR`), so the browser's real decoders stay off the relay's core 3. Unpinned, the smoke's six
r40 visits were all VOID (relay p99 2.5–3.4 ms); pinned, three of three kept (p99 0.35–0.39 ms) (**measured**,
[`rows/exact-press-smoke.jsonl`](../../../lab/want-message/rows/exact-press-smoke.jsonl), rounds 900–901, uncounted).

**Links:** r40 (20 Mbit/s each way, 20 ms one way, 170 packets), c725 (103 Mbit/s, 13 ms, 725 ms) and c55 (103 Mbit/s,
27.5 ms, 725 ms), as the trial's. No loss but the queue's.

## 2 · Host, pilot, visits, rule

As the trial's §2: a visit is VOID when the relay was late (p99 over 1 ms), kept and never counted; a link past one
visit in four VOID is where the host saturates and nothing is claimed there. Arms interleaved by `lab/order.mjs`'s
Williams rows seeded by round. **Pilot** rounds 100–101, every cell, link and arm, uncounted; each pair and cell needs
`n = ⌈(2.1·s/δ)²⌉` rounds, at least 6, δ the larger of 100 ms and a tenth of the second arm's median; counted rounds
from 0, whole, as many as the largest `n` asks, cut at **2027-01-03 06:00 UTC**. **Rule:** for each pair (L6 − T, L2 − T,
L6 − L2) and cell, the paired difference by round, its median and a 95 % t-interval: a **gain** when wholly under 0, a
**loss** when wholly over, else **the same within the spread**. Read by
[`against_today.py`](../../../lab/want-message/against_today.py) (a press cell's one judged step is `press`).

**After the pilot, before any counted row** (pushed 2027-01-02 13:37 UTC, this row's session). The pilot's
two rounds ([`rows/exact-press-pilot.jsonl`](../../../lab/want-message/rows/exact-press-pilot.jsonl), read by
`against_today.py --visits` into `exact-press-pilot.txt`) ask for **7 rounds** (c55 PRESS-FILL's L6 − L2; every other
pair 6). VOID: r40 0, c725 0, c55 1 of 12. Counted rounds 0–6 run.

## 3 · Predictions, before any counted row

m the round trip, R the rate, F = 2.11 MB the exact frame 0, f ≈ 0.47 MB a view frame; d the exact frame's decode,
digest and paint, not predicted (the smoke's at-rest presses, uncounted, suggest about 0.1 s).

1. **At rest, the same in every arm** (**derived**): nothing is under way when the press goes out, and each arm sends
   the one exact frame at once: the wait is about m + F ÷ R + d, r40 0.89 s + d, c725 0.19 s + d, c55 0.22 s + d.
   L6 − T, L2 − T and L6 − L2 the same within the spread on all three links. *Refuted by* a gain or a loss there.
2. **During the fill, lists only may lose a little** (**theory**, an upper bound). Today the exact frame's stream
   outranks every fill frame's (`link.rs` `rank`, at `8f4e57e668`, **read**), so only what is already sent is ahead of
   it. With lists, the server writes the exact frame after what it has written, which finishes (the list's
   specification §2, rule 4): ahead of it at most one view frame and the QUIC send buffer's 128 KiB more than today, so
   L − T a loss of at most (f + 128 KiB) ÷ R: r40 0.24 s, c725 and c55 0.05 s. *Refuted by* a loss over that, or a gain
   beyond the spread.
3. **W on the press** (**derived**, the trial's §3 prediction 2): W does not bind at r40, c725 or c55; L6 − L2 the same
   within the spread, but during the fill at c725 and c55, where BBR's startup may queue up to W in the 725 ms buffer: a
   loss of at most (6 − 2) MiB ÷ R = 0.33 s. *Refuted by* a loss elsewhere, or one over 0.33 s.
4. **The press is exact:** every judged press is labelled *✓ Lossless*; no *Lossless check failed* in any arm.

## 4 · Results

*Pending: the pilot, then the counted rounds.*
