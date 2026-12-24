# MESSAGES-BY-METRICS-REVIEW: findings

Blind review (this session wrote none of the work), 2026-12-24, of `docs/design/protocol-metrics.md` on
`claude/messages-by-metrics` at `7efe36686` (PR 826 into `claude/ideal-protocol`), against its brief in
`docs/queue-measure-2026-12-22.md` and the evidence it cites (`docs/transport/evidence/want-on-the-wire.md`, the same
commit). Nothing was measured. Labels: **read** (code or a page), **source** (quoted, from the crate's published
source), **derived** (arithmetic or a run of the product's own pure function), **theory**.

## What was checked and holds

* **Every number recomputed.** §3.3's 30 cells (K = ⌈rate × (RTT + 16 ms) ÷ f⌉ + 1, and the D_min column by
  `docs/adr/client-window-depth.md`'s rule), §4's 15 cells (min(1, 4f ÷ (rate × RTT + f))), the ratios 32 202 ÷ 26 792 =
  1.20, 30 670 ÷ 26 792 = 1.145, 32 202 ÷ 30 670 = 1.050, §3.4's 375 + 255 kB = 630 kB ≈ 252 ms and (9 − 1) × 20 ms =
  160 ms: all as written (derived). The link rates and RTTs are `link-conditions.md`'s; the medians 2 150 822 B and
  462 928 B are `lab/transport-waste/sizes.json`'s (read). The want-on-the-wire rows quoted (JUMP, RETURN, SCROLL, both
  runs) match its tables (read).
* **The quinn quote** in §3.2 is verbatim from quinn-proto 0.11.19 `TransportConfig::send_window`'s doc comment, and
  the 10 MB default is `8 * STREAM_RWND` = 8 × 1.25 MB there (source).
* **Were the weights chosen after the winner? No sign of it.** The first push (`6280a3e9d`) already had §1's D/T
  column as it stands, and recommended the list; the recommendation flipped to today's messages at `1610956d3` with no
  metric moved between D and T (only metric 4's definition gained a clause). What the history cannot show is that §1
  was fixed before any candidate was scored: metrics and scores went up in one commit (minor m1).

## Blockers

**B1. The observable the recommendation says is missing is already in the server's code (read, source; theory for
what it gives).** §3.1 (b), §6, the table's recommendation, the plain words and the owner decision all rest on "an
observable for unsent bytes that quinn was not found to offer". 3.1 (b) does not need an unsent count; it needs to
know whether a frame's stream is still *open* in the sense that the page may not have it. quinn 0.11.11
`SendStream::stopped()`: "Yields `None` if the local side `finish()`es the stream and then the peer acknowledges
receipt of all stream data" (source). The server already awaits it for every whole frame
(`server/src/transport/link.rs`, `Media::send`: `uni.quic().finish(); uni.quic().stopped().await` in `self.acks`,
read). So "open" = finished-and-unacknowledged is a per-stream fact the server holds today. Under it a frame buffered
and unsent at quinn's 10 MB is open and not written again, which is C's 1.46–1.55 mechanism the advocate named; what
stays as duplicates is a frame whose acknowledgement reached the server before the new list did, i.e. one the client's
QUIC had whole before the page sent the list and the page had not yet read: the browser's own read delay, not a
one-way delay plus quinn's buffer (theory). A connection-wide second observable also exists:
`Connection::stats().udp_tx.bytes` against bytes written (source; approximate: headers, retransmits). The page lists
`stopped` among `SendStream`'s methods but does not weigh it. *Consequence:* "the list needs a hold" is not
established; the hold-free trial of §6 is buildable now, and the recommendation is at most **provisional** until it
runs.

**B2. Metric 2 is scored as a sum, which hides the step the reader waits on (read, derived).** §1 defines metric 2 as
"ms from the gesture to its picture (the viewer's `steps`)", the wait at *a* step, and calls it the reader's. The
scoring uses only the sum of a cell's steps (the +20 % on r150's SCROLL). The same rows give, on r150, the slowest
step: RETURN A 2 734 ms against C+ 1 157; SCROLL A 3 114 against C+ 1 796; steps over 3 s, A 2 and C+ 0 on SCROLL
(want-on-the-wire.md §Results, medians of 4, read). On the reader's step, held-back C+ is better than unheld A on r150
in both cells, and A+ (A held the same way) is too (1 178 and 1 230). The page says A "meet[s] every deciding metric"
and that the list costs "a fifth"; neither line states the step it loses. Both aggregations are defensible, but one
must be chosen in §1 and both quoted, and the "+20 %" rests on one cell, 4 visits, one cloud container, padded
codestreams (the evidence's fixtures), which the top of the page does not say.

**B3. The cap against an idle link: §3.3's whole-series claim is not consistent with the cap it chooses, and the
cap does not hold a whole series (derived).** (i) "The page must send a new list every K − (frames a round trip)
frames, ⌈N ÷ (K − b)⌉ lists for N frames" holds only if the list's cap *is* K; the same section sets the cap at 1 024
entries, under which a series that fits is one list, re-sent by §6's rule only near its end. K is the smallest safe
*refill threshold*, not the cap; the page uses one word for both. (ii) "1 024 entries ... holds any window *nearby*
makes" is shown for a 65-frame window only. Run on the product's own `wantOrder` (`client/view/controller.js` at
`7efe36686`, groups of 1) and the downloader's `ranges` rule, a whole series as one list is: at the series' end 1
range for any N; a still reader at the middle, 64 ranges at N = 65, 298 at 300, 998 at 1 000, **1 998 at 2 000**; moving
(`toward` 1), 24, 102, 334, 668 (derived). So a still reader in a series past about 1 030 frames overflows the cap;
"one ask a gesture" then fails by the cap, not by K, and the page must send the list's head and re-send, which is the
case to count. (iii) K is in frames from the median size; a run of frames under the median drains sooner. On the
fixtures it does not bite (minimum 449 154 B against the median 462 928 B; 2 080 445 against 2 150 822, read), but the
rule for the page's loop should be in bytes: send again when the bytes named and not landed fall under rate × (RTT +
the page's turn), which is also simpler than a frame count.

## Minors (for the gathering row; no fix row for these alone)

* m1. §1 is headed "before any candidate is scored" but went up in the same commit as the scores (`6280a3e9d`): say so.
* m2. "The deciding metrics are the first five rows" while §1 marks six D (1–6); the top table has no row for metric 1
  or for the open's and a step's wait.
* m3. Metric 4 as computed divides by distinct frames written, so a frame sent once and not needed counts 1.000: that is
  not the owner's rule ("bytes sent for each byte needed"), and it favours whichever candidate runs further ahead.
  Say what the owner's form would show, or that it is unmeasured.
* m4. The page's turn of 16 ms is *assumed* on a desktop; the file's first rule judges a design on a phone first. A
  phone's turn under decode load is not measured; K's sensitivity to it is one line.
* m5. Metric 9's demotion is argued from bytes alone; the owner's "fewer asks" was also about the server's work a
  message. One clause.
* m6. Not this page's, for ASK-DEPTH-BY-LINK's review: its brief clamps the depth at the server's 16 commands, while
  this page's §3.3 derives D_min 40 at cellular p90 and 50 kB.

## Verdict

Not merged (the row's rule). The arithmetic and the quotes hold; the weights show no sign of being set after the winner.
The recommendation does not stand as written: its one stated obstacle to the list (B1) is answered by a signal the
server already awaits, its deciding wait is scored so that the reader's worst step is not seen (B2), and the cap
against an idle link conflates the cap with the refill threshold and does not hold a whole series in the order the
product makes (B3). Fix rows appended: MESSAGES-BY-METRICS-FIX and its review. ASK-DEPTH-BY-LINK is not affected:
A's depth fix is right whichever design wins.
