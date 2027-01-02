# LIST-SMALL-FRAMES-REVIEW: findings

Blind review (`queue-measure-2026-12-22.md` §Reviews) of [`LIST-SMALL-FRAMES/page.md`](../LIST-SMALL-FRAMES/page.md) at
`77f529c162` on `claude/work-ledger`, by a session that wrote none of it, 2027-01-02. No run (the row ran none). Rows:
`lab/want-message/rows/against-today.jsonl` at `claude/ordered-list-trial` `44aaa7deb7` (1 386 rows) and
`lists-only-against-today.jsonl` at `claude/ordered-list-only-trial` `382e57a91e` (1 800 rows). This review's own
[`review.py`](review.py) → [`review.txt`](review.txt) (bbr-bound arms only; cubic arms left out). Fixtures as the page's:
simulated links through the Python relay, headless Chromium, one container, trivially decoded frames, no phone; f230 and
f140 not claimed.

**Verdict: the design's conclusions hold** (L, W and the 64 KiB pieces need nothing for small frames; the list's SMALL gain
is every frame viewable; r150's list jump waits on the relay's drops). **Six minors need the page corrected, one of them in a
running row's brief and one in a product doc:** fix rows appended, no blocker.

## What holds (checked)

* **Reruns, byte for byte.** `rows.py` and `fit.py` on the two files give `rows.txt` (but the file-name column) and
  `fit.txt` exactly. The model at `claude/list-under-way-limit` `c07d784972`, unchanged, `run.mjs CELLS=SMALL,SMALL-AT-ROWS`:
  r40 T 139, S 162 ms; r150 T 236, S 264 (LIST-TWO-GAINS §6). With `model.patch` applied and `small.mjs`, `scan.mjs`
  copied in: `small-q0.jsonl`, `small-q1.jsonl` and `scan.txt` identical to the page's.
* **§1's tables** (measured): every jump, frames ahead and every-frame figure matches `rows.txt`; the model column matches
  `small-q1.jsonl`. Overflow counts: r150 525 of 525 other visits and 60 of 60 SMALL (289 + 296 = 585); r40 SMALL 40 of 59.
* **Reads.** Four owed asks: `downloader.js` `serveWant`, `cfg.askDepth: 4` (l. 28, 488 at `44aaa7deb7`). `link.rs:171`
  `open_uni().await`; `fill_priority` earlier first (l. 244); `server.rs:2935` raises the test client's streams to 10 000
  (all at `claude/release-v0`). quiche `main` (fetched 2027-01-02): `kDefaultMaxStreamsPerConnection = 100` and the
  `MaybeSendMaxStreamsFrame` condition quoted verbatim; `quic_max_streams_window_divisor` defaults to 2, so "half" holds.
* **Derived:** 4F ÷ (RTT + F ÷ R) at r150 = 200 KB ÷ 170 ms = 1.18 MB/s, 570 × 50 KB in 24 s; R × m + B at r150 =
  375 + 247 KB; 6.3 MB ÷ 100 = 63 KB, 2.9 MB ÷ 100 = 29 KB; 100 × 10 KB ÷ 55 ms = 145 Mbit/s.
* **Stronger than the page shows:** the rows' `drops` (each overflow episode timed) put an episode between 200 ms before the
  input and 599's landing in **60 of 60** r150 SMALL visits, and in 1 of 29 list visits at r40 (whose drops fall in the
  opening, ~1.1 s after the page). That is the timed evidence §2.2 lacks (review.txt).

## Findings

* **m1 · §1 and §2.4's "4 to 13 ms … for today and for the list alike", "on every link without drops".** r40 today's
  rest is **36 ms** (quartiles 31–46; T 37, TS 34), not ≤ 13; and r40 is not a link without drops (40 of 59 SMALL visits
  overflowed, in the opening). Fix: say the list's rest is 4–13 ms, today's 7–11 except r40's 36, and "without drops at
  the jump" (review.txt's column). The refutation criterion in §3 takes the same words.
* **m2 · §1 "today within 10 %".** The model's today over the rows' every-frame time: c55 +15 %, r150 +11 %, f20 +11 %,
  c725 +7 to +11 % (pooled T, A's T), r40 +9 %. Fix: "within 15 %" (and in the Result).
* **m3 · §1's idle bound, and the proposed §8.2 line.** From the page's own 4F ÷ (RTT + F ÷ R) < R follows
  **F < R × RTT ÷ 3**, not ÷ 4: 125 KB at r150 (not 94), 236 KB at c55 (not 177), 1.34 MB at 230 Mbit/s and 140 ms (not 1)
  (derived). No cell on file falls between the two, so no measured figure moves; the spec line must carry ÷ 3.
* **m4 · §2.2 "C at r150 (0.55–0.76 MB under the list, end of visit) is over what the path holds, 621 KB".** L2's 0.55 and
  L6's 0.60 MB are under it; only D's 0.76 is over, and the model with the rows' C drops only for D (L6 304, L2 284 ms against
  the rows' 778 and 611). The mechanism stands on the timed drops (60 of 60, above), not on the end-of-visit window, which
  is not the window at the jump. Fix the sentence, and the same premise in **BBR-OVER-A-SHORT-QUEUE's brief** ("because the
  window the server keeps (0.55–2.9 MB at the visit's end) is over what the path holds"): that row should read the window
  at the overflow, not at the visit's end. A dated note is added to its brief by this review.
* **m5 · §2.3 and the Result scope today's unexplained jump to r40.** Today's frames ahead exceed its own window on every
  link but r150: r40 T 56 frames (2.8 MB) against C 0.46 MB; c725 T 47 (2.4 MB) against 1.0; c55 T 77 (3.9 MB) against 1.8;
  f20 T 50 (2.5 MB) against 0.85, and the model with the rows' C gives 109, 146, 75 ms against the rows' 189–250, 310, 210.
  The ask not passing the written frames is today's on four links, not r40's "slow mode" alone. Fix: say so in §2.3, the
  "Corrected in this page" paragraph and the Result. `docs/client/evidence/far-jump-two-modes.md` (its slow mode, drops at
  the same 170-packet queue) is the earlier evidence to cite and distinguish: here 5 of 17 slow r40 T visits had no drop.
* **m6 · "A new figure reaches the old choices": the grep missed a choice.** `docs/client/evidence/frame-store-owner.md`
  l. 75 (`claude/release-v0`): "`askDepth` is 4, a constant … it is not derived from the link. **Not timed:** a fill whose
  want stops ascending … runs at that depth instead of as a run." The page times it: at depth 4 today's every frame takes
  24.9 s against the link's 12.5 at r150 and 5.9 against 2.6 at c55, where F < R × RTT ÷ 3. Fix: that line corrected in
  place with the figure and its run, on a branch from `claude/release-v0`, draft PR; no code change (the list removes
  this path; which path is default is the owner's).
* **Nits (gathered in the same fix):** `ASK_DEPTH` is `cfg.askDepth`; L + F = 115.5 KB, not 114; L ÷ F + 1 at 5 KB is 14,
  not 13; `fit.py` pools the cubic arms into c725's groups (medians unchanged without them: list 6, today 7 ms); "5 MB is
  above every C measured but f140's" (bbr-bound only: c725 T-cubic read 8.1 MB); §3's "the rows bound t_f + the page's time
  at 13 ms a frame" reads a per-jump residual as a per-frame time: the per-frame bound is the list's every-frame time, within
  3 % of 600 F ÷ R.

## Actions

LIST-SMALL-FRAMES-FIX (m1–m6 and the nits: the ledger page in place, the Result's lines, `frame-store-owner.md` l. 75 on a
branch from `claude/release-v0` with a draft PR) and LIST-SMALL-FRAMES-FIX-REVIEW are appended to
`docs/queue-list-2026-12-30.md`; a dated note on m4 is added to BBR-OVER-A-SHORT-QUEUE's brief. No row waits on
LIST-SMALL-FRAMES, so no needs change.

## For the owner, in plain words

The small-images page is right in what it concludes: the design needs no change for series of small images, and the
new design's big gain there is finishing the whole series about twice as fast on far or fast links. Some figures on the
way there were off. A threshold was a third too low. One explanation said the server's window was too large when for two
of three versions it was not (the network's buffer did overflow at every jump, which the raw logs show directly). Today's
slow first picture after a jump happens on four test links, not one. One older client document still says the
four-at-a-time asking was never timed; it now has been. A follow-up row corrects these in place, and the congestion-control
row that is running now is told to look at the window when the buffer overflowed, not at the end of the visit.
