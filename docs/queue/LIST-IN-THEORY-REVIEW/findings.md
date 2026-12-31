# LIST-IN-THEORY-REVIEW: findings

Blind review of `docs/queue/LIST-IN-THEORY/page.md`, `regions.py` and `regions.txt` at `de1a392b7d` (the row's last page
commit; done at `0f2dd8f6dd`), against the row's brief (`docs/queue-list-2026-12-30.md` §LIST-IN-THEORY), its rule of
evidence and §Reviews (`docs/queue-measure-2026-12-22.md`). The reviewer wrote none of the work, and did not open
ORDERED-LIST-TRIAL's rows or the model pages (LIST-TWO-GAINS, LIST-UNDER-WAY-LIMIT); §6's model figures were not checked
against those pages, only their arithmetic.

**Verdict: does not hold as written. Two blockers (B1, B2) and five minors; one fix row and its review appended.**

## What was checked, and holds

* **Sources, read again (2026-12-31).** RFC 9000 and RFC 9002 from rfc-editor.org: the four quotes are verbatim (§4, §13.2.2,
  §18.2; RFC 9002 §7.7). quinn-proto 0.11.19 and quinn 0.11.11 from crates.io: `send_window: (8 * STREAM_RWND).into()`, with
  `STREAM_RWND` = 12 500 000 ÷ 1000 × 100 = 1.25 MB, so 10 MB; the `send_window` doc comment; `set_priority`'s doc comment
  (quinn `send_stream.rs`); "A simple token-bucket pacer"; `PathStats` with `rtt`, `min_rtt`, `cwnd`, `lost_bytes`;
  `set_send_window` on `quinn::Connection`; "Minimum RTT registered so far for this estimator". All as quoted.
* **Our code at `8f4e57e668` and `2b7c5af0da`.** `askDepth: 4`; `serveWant`'s two modes (a fill only with nothing owed,
  `ended` empty and a run of four or more; otherwise `unsent.slice(0, askDepth - owed)`); `ended.delete(head)` then an ask;
  `take_ask_priority` above every `fill_priority`; `main.rs` `send_window: None`; `SHALLOW_SEND_BUFFER`, `UNDER_WAY`, `PIECE`
  as given. Today's "neither pacing nor flow control: a request window" (§1) is sound by the quoted definitions.
* **Arithmetic.** `regions.py` rerun (Python 3, `-I`): output identical to `regions.txt`, byte for byte. Recomputed by hand:
  P1 (3.60 → 1.27 s), P2 (0.84 → 1.27 s), P4 (+0.69 to +0.72 s across 20 to 50 ms), P5 (0.87 → 3.63 s), P7 (0.205 s); §4's
  table (all twenty cells), 242 and 70 Mbit/s at 2 MiB, 309 Mbit/s at 4 MiB, 3.32 / 0.80 / 0.128 s; the rate-from-min_rtt
  rule's bounds (Q ≤ R (m + 2a), full while m′ ≤ 2m + a); §2.5's asks-mode rate; §2.7's 18 GB and 6.1 GB; A1, A3, A4, A9
  and the three proposed lines' figures; the owner's worked example. All correct.
* **Formulas §2.1 to §2.4** re-derived: consistent if the frame's "half" is read as the part not yet handed to quinn, which
  is also what makes F/2 + Q right under Cubic (the queue holds bytes already written). The page should say so in one line
  (m5).

## Blockers

**B1. The verdict answers the brief's question by a rule the spec does not have.** §7 says the design stands "by theory",
"its gain larger than its one loss". The gain (§2.1, a stop after outrunning the link) and the loss (§2.2, a jump from rest
while the window fills) are different gestures; comparing their sizes needs how often each happens, which the page does
not have. The spec's own test, `LIST-DESIGN/page.md` §9, **quoted**: "Adopted if no gesture on any link is slower than
today beyond the spread between rounds". The page's §2.2 predicts a sure loss of (F/2 + L) ÷ R on that gesture on every
link (P2: +0.43 s at 2 MB, 20 Mbit/s), so by the page's own theory the design fails the spec's test unless that spread
exceeds the loss. And the spec's finish decision (§4) was costed against "today, up to 10 MB written ahead", which the
page's A9 shows is not today's fill under a short-queue controller (today's ask passes the fill; ahead of it is only what
has left quinn). So the decided cost was weighed against the wrong baseline. **Fix:** §7 says, by theory, that the design
fails spec §9 on the jump from rest while the window fills, on every link, by (F/2 + L) ÷ R; that finishing was decided
against a baseline the theory corrects (A9); and that "stands without the trial" is the owner's to decide between
(a) accepting that loss (§9 amended to name it) or (b) a design that lets the newest list's first frame pass the frame
being written in that case (the ways spec §4 "Finish" already weighed, named, with no figure of theirs used). The gains stay stated
with their scope. The owner's explanation is changed to match.

**B2. W's size, which the row decides, is not derived.** §4 and §7 give 4 MiB as "as large as memory allows", but no
memory bound is stated, and the page's own formulas point elsewhere: under a controller that keeps a short queue, W over
R (m + a) is never reached (the server writes only while unsent < L, so under way is at most cwnd plus L and a piece), and
today runs with W = 10 MB. A W of 10 MB therefore costs no more memory than today (§2.7: today ≤ 10 MB + the reads, the
list ≤ W + about two frames) and removes loss (b) up to today's own ceiling (356 Mbit/s at 200 ms, `regions.txt`), where
4 MiB keeps it from 145 Mbit/s at 200 ms (§4). **Fix:** §4 and §7 derive W from a stated bound: either today's 10 MB
(same ceilings as today, same memory), or a smaller one with the memory budget that justifies it named as the owner's;
P5 and proposed line 3 follow.

## Minors

* **m1. Today's whole-frame chunks are left out of today's ceiling.** `link.rs` `write_frame` hands each body as one
  `Bytes` (WIRE.md §The send path), and quinn releases a segment only when the acknowledged prefix passes its end
  (`send_buffer.rs` `ack`, read; `buffered()` counts `front_trimmed`). So today's fill can hold as little as W − F in flight, not W:
  (10 − 2) MB ÷ 225 ms = 284 Mbit/s at the low end for 2 MB frames at 200 ms, not 356. The page applies this to the list (W − 2 × 64 KiB)
  but not to today. P5 moves from +2.8 s to about +2.6 s (inside its own refutation bound); the ceilings in §2.5, §4 and
  `regions.py` `rate_today` should give that range (or W_t − F as the bound).
* **m2. Today's fill is bounded by the window, not only by W.** `serveWant` fills `unsent.slice(0, inRun)`: only the
  window's unsent run, at most D frames. So today's fill writes ahead at most min(W_t, D·F), as the list at rest lists
  at most D frames. With D = 15: 750 KB of 50 KB frames, 3 MB of 200 KB. §2.6 (bytes never looked at), §2.7 (memory,
  reads) and §2.8 / §3's Cubic grid for the jump from rest (Q_t and Q_l both capped near D·F) overstate both sides for
  small frames; §3's "the list wins 50 to 500 Mbit/s for every frame" does not hold for small frames where D·F is under
  the network's buffer. This bound is also a read-from-code candidate for A6's "3 MB on small frames", which the page
  attributes to the browser's credit, not read. D itself varies with the series (spec §6): name it as an input.
* **m3. 3.3 s of queue at 5 Mbit/s is the W bound, not the network's.** §4 says "up to the network's buffer", then quotes
  3.3 s at 5 Mbit/s and proposed line 3 does so unqualified; at c725 the network's buffer caps it at 0.725 s, as §2.8
  itself says. Proposed line 3 and §4's two later uses say "where the network holds 2 MB".
* **m4. Two loose labels.** §3: "50 KB on slow long links, by L ÷ R (66 ms at 5 Mbit/s, 200 ms)": L ÷ R there is 105 ms;
  66 ms is the cell's difference (three frames slightly outlast the round trip). §1: "no patch touches what is read
  here": `requeue-on-priority` changes `set_priority` on a queued stream and `held-ack-no-rtt` drops some RTT samples, so
  min_rtt; neither changes a result here, but each is named.
* **m5. Edits after reading the models, and one missing line.** The diff `96374254e6..de1a392b7d` changes §2.1, §2.8's
  BBR case, §3's Cubic row and §4's rate rule after the models were read; A2 and A5 name two of them. §6 names all four
  (or the page links that diff). §2 says once that the frame's "half" is the part not yet handed to quinn.

## Appended

`LIST-IN-THEORY-FIX` (B1, B2, m1–m5, in place, dated notes) and `LIST-IN-THEORY-FIX-REVIEW`, in
`docs/queue-list-2026-12-30.md`. No other row waits on LIST-IN-THEORY, so no needs change.

## For the owner, in plain words

The theory page is careful and its arithmetic is right: I redid every number and reran its script. It shows the list
helps a lot when the reader scrolls faster than the link (a 2 MB picture on 20 Mbit/s: 3.6 s down to 1.3 s) and costs
about half a picture when the reader jumps while the screen is still filling (0.84 s up to 1.27 s), because the list
finishes the picture it is sending where today's server lets the new one go first. Where it goes wrong is the
conclusion. It says the gain outweighs the loss, but they happen in different moments, and your spec's own test says no
gesture may get slower; by the page's own theory one does, on every link. That choice, keep finishing and accept the
loss or not, is yours, and the page should put it to you that way. Second, it picks 4 MiB for W without a reason it
states; by its own formulas, under the controller you deploy, today's 10 MB costs no more memory than today and keeps the
fast long links as fast as today.
