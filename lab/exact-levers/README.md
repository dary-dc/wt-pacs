# The exact path's levers

Queue row EXACT-LEVERS (`claude/work-ledger:docs/queue-2026-11-30.md`): what EXACT-PATH-OPTIONS found to help the
*Lossless* press whichever path wins (`claude/work-ledger:docs/queue/EXACT-PATH-OPTIONS/page.md` §4), each measured
alone and together on today's two sessions, by that page's protocol (§6): floors first, stages timed, predictions
before the rows. Branch `claude/exact-levers`, from `claude/release-2026-12-03` at `1d02a7188` with
`claude/exact-frame-stages` merged for its stamps (`lab/exact-stages/README.md`). Each lever is off by default.

| lever | what it does | where |
| --- | --- | --- |
| **pause** | while an exact frame is owed, the view's downloader asks nothing more and ends its running fill (`end_stream`); its frames still on the wire are dropped by the session and owed again, asked once the exact frame is in | `?exact={"pause":true}`: `controller.js` `#fetchExact`, `consumer.js` `pause`, `downloader.js` `pause` |
| **warm** | the exact series' decoder decodes and hashes one codestream no frame asked for as it starts, its picture dropped, so the first press finds the code run once; nothing more from the wire | `?exact={"warm":URL}`: `viewer.js` fetches it from the static host, `decoder.js` `warm` |
| **38 400 B start** | the exact series' server starts its congestion window at 38 400 B, not quinn's 12 000 | `EXACT_SERVER_ARGS="--initial-window-bytes 38400"` on `scripts/demo-pair.sh`, the flag of `server/src/transport/tuning.rs` |

Two warm codestreams, made by `warm.py` as the ingest codes the exact series (`ingest.HTJ2K_ARGS`), not committed
(`lab/exact-levers/warm/`): **tile**, the middle 512 × 512 of `dbts_b1`'s frame 0, 195 726 B, real samples at its
10 bits; **flat**, the whole 2560 × 3328 frame at 0, 12 308 B. The tile runs the HT block decoder on real code-blocks
at 1/32 of the samples; the flat one runs the wavelet, the sample pass and the hasher over a full frame's memory with
every code-block empty. Which of the two removes the first press's excess says which part makes it.

```bash
PATH=$PWD/lab/av1/.venv/bin:$PATH scripts/demo-series.sh OUT dbts_b1     # dbts_b1 and its view dbts_b1-q8-g1
lab/av1/.venv/bin/python lab/exact-levers/warm.py ingest/.build lab/av1/data/dbts_b1 lab/exact-levers/warm
cargo build --release -p series-server
node lab/exact-levers/run.mjs OUT dbts_b1-q8-g1 --rounds 10 --out rows.jsonl                  # loopback, six arms
node lab/exact-levers/run.mjs OUT dbts_b1-q8-g1 --arms base,pause,iw,warmTile,all --rounds 10 \
  --link "--rate-kbit 18000 --delay-ms 23 --queue-ms 20" --out rows.jsonl
node lab/exact-levers/summary.mjs rows.jsonl
```

## Procedure

A **load** is a fresh browser context (an empty OPFS, so every frame is from the wire), the pair restarted with the
arm's server flags, the view's fill to its end, 1 s, then two presses: a jump to frame 25, then to frame 44, each to a
part of the series no earlier fill fetched (the view holds 15 of `dbts_b1`'s 17.0 MB frames, so each jump refills 15
view frames of ~470 KB, ~7 MB). A **during** load presses as soon as the jump's own frame is painted, the other 14 on
their way; a **rest** load presses 10 s after it. Press 1 of a load is the exact session's first transfer and its
decoder's first decode; press 2 finds both used once. The arms run in a Williams order in each round, both kinds of
load each round, their order alternating; every Δ is an arm against `base` of the same round, kind and press, its
median and a 95 % bootstrap interval over rounds (`summary.mjs`, three mutants killed on its test). Every exact frame
is checked against its digest, as the product does; a load that fails or a frame not exact is counted and left out.

Arms: `base`; `pause`; `warmTile`; `warmFlat`; `iw` (the 38 400 B start); `all` (pause, the tile, the start). The
links run all six on loopback and five (no `warmFlat`) through `lab/scripts/link_impair.py`, both sessions on one
queue, as a phone's link is.

## Floors, written before the rows (2026-12-04)

The wire stage, from the downloader's ask to the exact frame's last byte, s (**derived**, `floors.py 2148202 6574218`:
one exact frame of 2 148 202 B, a backlog of 14 view frames of 469 587 B; slow start doubling each round trip from the
start window; during a download the two sessions share the link half and half until the backlog drains):

| Mbit/s | RTT ms | queue ms | rest, first | rest, first, 38 400 B | rest, grown | during, first | during, first, 38 400 B | during, paused | F / R |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 18 | 46 | 20 | 1.10 | 1.04 | 1.00 | 2.11 | 2.05 | ~~1.20~~ 1.98 | 0.95 |
| 18 | 46 | 800 | 1.10 | 1.04 | 1.00 | 7.61 | 6.77 | 7.61 | 0.95 |

**Corrected after the rows (2026-12-04): the paused floor was wrong.** It took the whole backlog off the link at the
press, but a jump's want is nearest first, not ascending, so the view asks four frames at a time and those four,
~1.9 MB, are already on the wire when the press comes; the pause stops the asks after them, not them. With them
draining beside the exact frame the floor is 1.98 s, not 1.20 (`floors.py 2148202 6574218 1878348`), a 6 % gain,
which is what EXACT-PATH-OPTIONS §4 said of the pause in A ("helps the next frame, not much this one").

On loopback the wire has no floor of its own: 16 ms warm and 33 ms on the first ask (**measured**, EXACT-FRAME-STAGES).
The decode's floor is its warm time, 59.9 ms on this host (**measured**, ibid.); the paint ~29 ms.

## Predictions, written before the rows (2026-12-04)

* **warm**: press 1's decode falls toward press 2's. *Theory*: V8's dynamic tiering compiles a WebAssembly function
  with TurboFan once it has run enough (v8.dev, *WebAssembly Dynamic Tiering ready to try in Chrome 96*); the tile runs
  the same functions as a frame, so it should remove most of the ×3.2; the flat frame runs no HT block decoding, so if
  it removes much, the memory's growth or the hasher is the cause. Predicted: tile, press 1's decode within 1.5× of
  press 2's in ≥ 8 of 10 rest loads; flat, less than half the excess removed. Press 2 unchanged by either. Its cost: one
  decode of ~30–60 ms on the exact decoder's thread at the series' open, beside the view's fill; the fill's time within
  its spread.
* **38 400 B start**: on loopback nothing (no round trips to save). On 18 Mbit/s at 46 ms, press 1's wire −50 to −80 ms
  at rest (1.7 fewer round trips: log₂ 3.2), and less than 10 % during a download (2.11 → 2.05 s; 7.61 → 6.77 s on the
  deep queue). Press 2: nothing (quinn has no restart after idle, so the window press 1 grew is still there).
* **pause**: on loopback the press is CPU-bound, not wire-bound: ±20 ms, nothing claimed. On 18 Mbit/s with a 20 ms
  queue, during a download, press 1's and press 2's wire fall from ~2.1 s toward ~1.2 s; on the 800 ms queue the
  1.8 MB already queued drains first, so the gain is smaller than the 20 ms queue's. At rest: nothing. Its cost: the
  view's refill ends later by about the exact frame's time, ~1 s at 18 Mbit/s, and the frames the ended fill had on
  the wire cross twice.
* **all**: the sum of the three, within the spread: no lever undoes another.

A lever with no cost that shows a gain is said to be ready to be on (the brief).

## Fixtures and limits

One exact series (`dbts_b1`, 50 frames, 2560 × 3328 at 10 of 16 bits, one public dataset) and its view at Q 8, G 1
(Amendment 9's choice for DBT, provisional). One 4-core cloud container, headless Chromium on SwiftShader, both
servers and the browser on one host, so the decode and the view's decoders share four cores; the link is a userspace
relay (`docs/rig-limits.md` §3). No phone, no loss cell, no ultrasound clip, no option C.
