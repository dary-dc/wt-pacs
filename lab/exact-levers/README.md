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
view frames of ~470 KB, ~7 MB). A **during** load presses ~~as soon as the jump's own frame is painted, the other 14 on
their way~~ as soon as the quality label reads *AV1 view* after the jump; a **rest** load presses 10 s after it.
*Corrected after the review (2026-12-04)*: press 1 during comes 22–27 ms (medians by arm) after its jump on every link, **at the jump**,
before any view frame of the new part can have arrived (470 KB is 0.21 s at 18 Mbit/s), because the label already reads
*AV1 view* from the fill; press 2 comes 421–555 ms after its jump on the links and ~300 ms on loopback (medians by arm), once the label has changed back from *✓ Lossless*,
**after its first view frame**. No floor changes: the exact frame ends before the backlog drains either way. The next
jump comes 3 s after the label, and a view frame is counted only before it, so a load whose refill had not ended by then
is **cut**: its *view done* is taken at the next jump, a lower bound (`summary.mjs`'s *cut* column). Press 1 of a load is the exact session's first transfer and its
decoder's first decode; press 2 finds both used once. The arms run in a Williams order in each round, both kinds of
load each round, their order alternating; every Δ is an arm against `base` of the same round, kind and press, its
median and a 95 % bootstrap interval over rounds (`summary.mjs`, seven mutants killed on its test, four of them on the
cut loads' bound). Every exact frame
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
| 18 | 46 | 0 | 1.10 | 1.04 | 1.00 | 2.02 | 1.98 | 1.89 | 0.95 |

*Corrected after the review (2026-12-04)*: the 800 ms row charges every slow-start round the full queue, so its
*during* figures are the **full-queue bound**, never a floor; the 800 ms queue's floor is the same model with the queue
empty, the 0 ms row (its paused figure with the four asks in flight, below).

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

## Results, 2026-12-04 (measured; 10 rounds a cell, 640 presses, none failed, every exact frame exact)

Rows and summaries: `rows/loopback-1204.*`, `rows/18m-46-20-1204.*`, `rows/18m-46-800-1204.*` (`summary.mjs`, which
names a link by its rate, round trip and queue, so a rerun of a summary reproduces it byte for byte);
the drop-log diagnostic `rows/18m-46-20-drops-1204.*` (`drops.py`). Δ is the arm minus `base` of its round, ms, median
[95 % bootstrap interval]. *Total* is the press to *✓ Lossless*; *wire*, the ask to the last byte; *view done*, the jump to
the view's last frame of the new part.

| press | lever | loopback | 18 Mbit/s, 20 ms queue | 18 Mbit/s, 800 ms queue |
| --- | --- | --- | --- | --- |
| first, during | pause | −12 [−58, +42] | −24 [−277, +286] | **−2308 [−2336, −2270]** |
| first, during | 38 400 B | −2 [−16, +27] | **−708 [−916, −265]** | **−165 [−221, −152]** |
| first, during | warm (tile) | **−49 [−85, −18]** | −11 [−469, +358] | **−24 [−54, −16]** |
| first, during | all three | **−75 [−106, −55]** | **−1006 [−1300, −601]** | **−2365 [−2389, −2335]** |
| first, rest | 38 400 B | −14 [−51, +17] | **−57 [−69, −41]** | **−79 [−95, −49]** |
| first, rest | warm (tile) | **−35 [−64, −23]** | −26 [−47, +9] | **−25 [−39, −13]** |
| first, rest | all three | −28 [−53, +6] | **−78 [−102, −46]** | **−92 [−117, −82]** |
| second, during | pause | +3 [−40, +36] | −310 [−390, +20] | **−1733 [−2091, −1539]** |
| second, during | 38 400 B | −2 [−55, +36] | +59 [−517, +404] | **−543 [−1871, −318]** |
| second, rest | any | medians within ±8 | within ±6 | within ±5 |

Base, for scale (total, ms): loopback first press 244 during and 142 at rest, second 299 and 88; 18 Mbit/s with 20 ms
3336, 1359, 2480 and 1093; with 800 ms 4416, 1353, 3651 and 1084.

**What each costs** (view done, the same Δ): the pause holds the view's refill back by **+876 ms [+666, +1124]** on the
first press with the 20 ms queue and +369 [+270, +682] with 800 ms (+411 and +108 on the second): the view waits while the
exact frame comes. The 38 400 B start moves the view's end by +80 [−185, +287] (20 ms) and +202 [+102, +596] (800 ms) on
the first press: the bytes the exact frame took sooner, the link's total unchanged. The warm decode takes 19 ms (tile,
median, 10–54) or 118 ms (flat, 59–174) on the exact decoder's thread at the series' open; the initial fill on loopback
moved +98 ms [−14, +172] (tile) and +109 [−13, +221] (flat), **not resolved and not excluded**; with all three +6
[−79, +118]. The link cells bound the tile's: +2 [−19, +40] (20 ms) and +13 [−44, +47] (800 ms), 20 loads each.

*Corrected after the review (2026-12-04)*, **the cut loads**: on the 20 ms queue ~~9~~ 8 of 50 first presses during a download
were cut by the next jump (all three 5 of 10; the pause, the 38 400 B start and the tile 1 each; base none). Taken at
their cut time (`summary.mjs` now), the view's delay on the first press during is **at least** +932 [+666, +1123] for the
pause (written +876), +145 [−185, +305] for the 38 400 B start (written +80) and **+208 [+120, +320] for all three**
(written nowhere). In those loads the second jump starts with the first's refill still on the wire, so **press 2 during
on the 20 ms queue is not the same condition across arms** and is left out of the verdict; the 800 ms queue and loopback
cut no load.

**The floors** (the protocol's rule: a stage over 1.5 times its floor is explained before the run counts):

* The host sustains the link: a second press at rest carries 2.15 MB in 1.00 s at 18 Mbit/s (17.2 Mbit/s of goodput)
  on both queues, its floor 1.00 s. Loopback is CPU-bound: four cores share the browser, both servers and the view's
  three decoders, so its press is the decode's; nothing is claimed of a wire there.
* At rest the first press is 1.22 s against 1.10. During a download with the 20 ms queue the second press is 2.27 s
  against 2.11. **The first press during a download, 3.19 s, is 1.51 times its 2.11 s floor.** Explained, as theory
  consistent with the rows and not proved: the exact session starts cold beside a view flow that already holds the
  link, and a 20 ms queue at 18 Mbit/s is 45 KB, so its slow start ends in loss while its window is still small and it
  grows from there in congestion avoidance; the relay dropped 21 and 43 packets while two such frames were on the wire
  (`drops.py`; the drop log of the later loads was lost, the relay killed before it flushed). The second press, its
  window already grown, meets the floor, and the wider start brings the first to 2.66 s (1.26 times).
* ~~**With the 800 ms queue the floors are not floors**: the first press during a download took 4.27 s against 7.61
  derived. The model charges each slow-start round a full 846 ms trip; the queue's limit is 800 ms, not its occupancy.
  So no stage there is judged against a floor.~~ *Corrected after the review (2026-12-04)*: 7.61 s is the full-queue
  bound; **the floor is 2.02 s** (the queue empty), and the base's first press during a download, wire 4.27 s, is **2.1
  times it**, over the protocol's 1.5. Explained by these rows: the view's flow keeps the queue occupied, so each round
  trip of the exact session's slow start waits behind it; **the pause, which empties it, brings the wire to 2.00 s, 1.06
  times its paused floor of 1.89 s**. The deep-queue cell is judged against a floor after all, and the pause's result
  there is the strongest check the row has.
* **Press to ask** (the key's event to the exact downloader's ask) is 1–3 ms on every press but press 2 during, where it
  is 96–110 ms on the links and 121–140 ms on loopback (medians, every arm, the pause's included). Its floor is a message
  between threads, ~0. **Not explained.** It moves no Δ, but if it is the product's it is 0.1 s on every press during a
  scroll that no lever here touches. Where to look: press 1 comes before any view frame of its jump, press 2 while they
  arrive, so the likeliest place is the view worker's event loop, busy taking, decoding and painting the refill when the
  press's message comes; a stamp at the message's arrival in the view worker, and the view's takes (`stages-view.js`
  logs them; `run.mjs` keeps only their count) kept beside the ask, would show it.
* **The paused floor was wrong** (above): corrected to 1.98 s for the 20 ms queue, where the pause measured no gain.

## Verdict (scope: this host, `dbts_b1` and its view at Q 8 G 1, the three cells)

*Rewritten after the review (2026-12-04).* The first verdict called the 38 400 B start's view delay "no cost" and the
pause's a cost, though both are bytes the exact frame took from the view on the same link. **One rule now judges both,
and which rule holds is the owner's**:

* **Reading A, a view delay bought by the exact frame is a cost.** Then ~~no lever is free everywhere. The 38 400 B start
  is ready to be on where the queue is short (press 1 during −708 ms [−916, −265], the view +145 [−185, +305] at least,
  not resolved)~~ **no lever is shown ready on either link** (*Corrected by EXACT-LEVERS-FIX-2 (2026-12-04)*: an
  unresolved cost is judged as the warm decode's is). The 38 400 B start where the queue is short is a gain whose cost
  is not excluded (press 1 during −708 ms [−916, −265], the view at least +145 [−185, +305], a lower bound reaching
  +305 ms), so not shown free, and a small trade where it is deep (−165 [−221, −152] on the press, +202 [+102, +596] on
  the view). The
  pause is a trade on the deep queue (−2308 [−2336, −2270] on the press, +369 [+270, +682] on the view) and a loss on the
  short one (no resolved gain, the view at least +932 [+666, +1123]). All three on the short queue: −1006 [−1300, −601]
  on the press for at least +208 [+120, +320] on the view.
* **Reading B, it is the order Amendment 12 decided** (the exact frame before the background download). Then neither
  delay is a cost, and **both the 38 400 B start and the pause are ready to be on**: each gains on some link and costs
  nothing else measured; on the short queue the pause gains nothing resolved for press 1 and is harmless by this reading.
* **Either way**: the pause pays where the router's queue is deep (the phone's case per
  `docs/transport/link-profiles.md` §1), because the view's asks keep that queue full; on a shallow one the view's four
  asks in flight drain beside the exact frame whether paused or not. A pause that stops those four too would test the
  shallow case's remaining question. The 38 400 B start cuts the first press more than the floors predicted (−0.06 s),
  because a cold slow start ending in loss is what it shortens; its flag exists today (`--initial-window-bytes`, the
  exact server alone), opt-in and the owner's (`link-conditions.md` §IWDEEP).
* **The warm decode is outside the rule**: its possible cost is a decode on the exact decoder's thread at the series'
  open, not bytes the exact frame took. It removes much of the first press's decode excess (25–48 ms of 47–65 on
  loopback, 18–32 ms on the links), but not by what I predicted: the flat full-size codestream, which runs no HT block
  decoding, removes as much as the real tile or more. *Hypothesis, not tested*: the excess is the full frame's memory
  growth and whole-picture passes (wavelet, sample pass, hash), not WebAssembly's tier-up. Its cost on the fill is not
  resolved on loopback (+98 ms [−14, +172]) and bounded on the links (+2 [−19, +40], +13 [−44, +47]), so **not shown
  free**; a warm decode after the fill would remove the question.
* **EXACT-RACE-RUN's "levers that earned it"** are ~~the 38 400 B start under reading A (on the short queue only)~~ none
  under reading A (*Corrected by EXACT-LEVERS-FIX-2 (2026-12-04)*) and the 38 400 B start with the pause under reading B. With no reading chosen when it starts, it runs the second set, the one
  Amendment 12's order implies, names the reading and marks its verdict provisional.
* Press 1's decode here is ×2.1 the warm one (90.6 against 43.2 ms at rest on loopback), not EXACT-FRAME-STAGES' ×3.2:
  that row ran an earlier tree with the view's decoders idle; nothing here explains the difference. Press 2 during on
  the 20 ms queue is left out (the cut loads, above); the 0.1 s from press to ask on press 2 during is not explained.

## In plain words, for the owner

When you press *Lossless*, three cheap changes were tried on today's two-line design, each alone and all together, on
a fast local link and on an 18 Mbit/s link with a short and with a deep router queue. **Pausing the view's download**
while the lossless frame comes halves the wait on a link whose router holds a deep queue (4.4 s to 2.1 s), because the
view's frames were keeping that queue full; with the queue drained the lossless frame arrives in 2.0 s, what the link
allows. On a link with a short queue it does not help and the view's other slices finish at least 0.9 s later.
**Starting the lossless line's sending at 38 400 bytes instead of 12 000** saves 0.06–0.08 s at rest and 0.2–0.7 s
during a download, because a line starting small loses packets early and then grows slowly; on the deep queue the view
then finishes 0.2 s later, since both share one link, and on the short queue at least 0.15 s later, by an amount not
pinned down (somewhere between 0.2 s sooner and 0.3 s later). **Warming the lossless decoder** with a tiny decode when the
series opens saves 30–50 ms on the first press; it is the full picture's size, not the code's first run, that makes the
first decode slow; whether it slows the opening fill is not shown. Together, the first press during a download went
from 3.3 s to 2.4 s on the short queue (the view at least 0.2 s later) and from 4.4 s to 2.1 s on the deep one.

**Your choice**: when the lossless frame makes the view's other slices wait, is that a cost, or simply the order you set
(the lossless frame first)? If it is the order, the pause and the wider start are both ready to be on; if it is a cost,
~~only the wider start is, and only on links with short queues; elsewhere each is a trade~~ none is shown ready yet: the
wider start gains on the short queue but its cost to the view there is not ruled out, as the decoder warm-up's is not,
and on the deep queue each change is a trade (corrected by EXACT-LEVERS-FIX-2). A 0.1 s wait between the key
and the ask on a press made while the view is still arriving is not yet explained. Measured on one cloud machine
through a simulated link, one series, no phone.
