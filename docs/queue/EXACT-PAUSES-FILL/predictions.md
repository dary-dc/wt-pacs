# EXACT-PAUSES-FILL: the per-cell predictions, written before any run

Written 2026-12-22 by row EXACT-PAUSES-PREDICT (`docs/queue-measure-2026-12-22.md`), a session that builds and runs nothing,
for the protocol of `docs/design/exact-behind-fill.md` §5 (`claude/exact-behind-fill` `050087d5b`, cited below as *D:line*),
which leaves them to "the protocol row … written by a session that will not run it" (D:146-147). No counted run of
EXACT-PAUSES-FILL exists at this writing: no status file, no `docs/queue/EXACT-PAUSES-FILL/` but this page, no
`claude/exact-pauses-fill` branch (read 21:40 UTC). The run cites this page at its commit and writes no predictions of its own.
*Corrected 2026-12-22 by EXACT-PAUSES-PREDICT-FIX* (`docs/queue/EXACT-PAUSES-PREDICT-REVIEW/findings.md`, B1, B2, m1 to m3), each in
place with its first wording quoted, by a session that will not run EXACT-PAUSES-FILL; still no run, status file or branch of it
(read 22:00 UTC).

Labels: **measured** (a row timed it, named), **read**, **derived** (computed here from measured or read inputs, the
arithmetic shown), **theory** (argued from §2 and §4, untested). Every Δ is an arm against the release, same round, cell
and press, as §5's interval defines it (D:144-146): negative is faster. "Tie" means the 95 % interval is predicted to
contain zero.

## Inputs, each with its source

| symbol | value | label, source |
| --- | --- | --- |
| F, the exact frame | 2 148 202 B (2.15 MB) | read, D:18, D:74 (`floors.py 2148202 …`) |
| the forms | LOSS 20 Mbit/s, 40 ms, queue 200 packets (~0.12 s); DEEP18 18, 46 ms, 800 ms; LTE 50, 38 ms, ~0.79 s; CLEAN 90, 2 ms, 300 packets (~0.04 s) | read, `claude/link-ceiling:docs/transport/link-ceiling.md` at `708615b98` (*LC*) :78-82 |
| the release's press, window | LOSS 2 624, DEEP18 2 318, LTE 638, CLEAN 363 ms | measured, READ-AHEAD-O1, LC:148-149 |
| the release's press, read-ahead | CLEAN 935, LTE 1 284, LOSS 2 674, DEEP18 2 177 ms | measured, READ-AHEAD-O1, LC:150 |
| the press with the fill over | LOSS 1 091, DEEP18 1 199, LTE 574 ms; CLEAN not measured (floor 193 ms, its excess the decode, LC:226) | measured, LC:147 |
| E, the excess behind the fill (window) | LOSS 1 533, DEEP18 1 119, LTE 64 ms; CLEAN ≤ 170 ms | derived: the two rows above |
| D, fill bytes already handed to quinn at the press | about 1.9 MB (derived by EXACT-LEVERS, D:72-75; *corrected (m3)*, first written "≥ 1.9 MB"); 5.1 MB written ahead on one connection (measured, D:75-77); ≤ 10 MB, the send window (read, D:63) | as given |
| W, the view's bytes in the network | one BDP in the pipe plus what stands in the queue: from one BDP queued (2 BDP, BBR's cwnd gain, D:50-51, theory) to the measured standing queue's 294 ms (D:51), the queue capped by the form's (LC:78-82). BDP = rate × round trip: LOSS 2.5 MB/s × 40 ms = 100 kB, queue min(735, 300) kB, W 200-400 kB; DEEP18 2.25 MB/s × 46 ms = 104 kB, queue min(662 kB, 1.8 MB), W 207-765 kB; LTE 6.25 MB/s × 38 ms = 238 kB, queue min(1.84, 4.95) MB, W 475 kB-2.08 MB; CLEAN 11.25 MB/s × 2 ms = 23 kB, queue min(3.3 MB, 450 kB), W 240 kB (BBR's initial window, LC:428, above 2 BDP's 45 kB)-473 kB. *Corrected (m2)*: first written "capped by the form's queue: LOSS 200-400 kB, DEEP18 207-662 kB, LTE 475 kB-1.84 MB, CLEAN 240 kB (BBR's initial window, LC:428)-450 kB", the upper end taken as the queue alone except LOSS's | derived |
| N, fill streams buffered at the press | D ÷ 464 166 B (the mean view frame, LC:137): 4 (1.9 MB) to 11 (5.1 MB) | derived |
| the keep part at a 1 s press | not started on LOSS and DEEP18; running on CLEAN and LTE | measured, `claude/work-ledger:docs/queue/READ-AHEAD-O1.md` at `ecf047fbd` :34 |

## The model the predictions come from (theory, D:47-82, D:108-119)

While the fill's connection has bytes to send, the exact frame gets about half the link (cause 2, D:54-57). A pause stops
new fill frames but not D (D:66-72), so cause 2 lasts while D drains. Over the exact frame's transfer:

* **the release and B alone**: the fill sends throughout, so the exact frame takes about 2F ÷ rate. B trims D, but without a
  pause the fill keeps its share (D:95, "the queue standing in the network is cwnd's, unchanged").
* **P, P′**: the exact frame shares the link with min(D, F) of fill, so the gain is (F − min(D, F)) ÷ rate: **zero once
  D ≥ F**, and at D = 1.9 MB LOSS 0.10, DEEP18 0.11, LTE 0.04, CLEAN 0.02 s (derived). This is D:116-118's "P alone may gain
  little of the excess".
* **P with B**: only W is left beside the exact frame (D:95, D:118-119), so the gain is (F − W) ÷ rate: LOSS 0.70-0.78,
  DEEP18 0.61-0.86, LTE 0.01-0.27, CLEAN 0.15-0.17 s (derived), and never more than E, this page's derived bound (the press
  less the press with the fill over, LC:147), tighter than D:113-114's bound, the 1.3-1.7 s excess over the link floor.
  *Corrected (m1, m2)*: first written "DEEP18 0.66-0.86, LTE 0.05-0.27" and "never more than E (D:113-114, the bound)".
* **P with R**: R drops what quinn buffers for a stream the client has cancelled; W still arrives (D:96). The client cancels
  only a stream it has seen (D:96); the fill's streams go one after another in rank order (D:17, S6 at D:190-191), so each
  of the N buffered streams starts, reaches the client and is stopped a round trip plus the standing queue later, at the
  fill's half share. Its cost to the press is about N × (RTT + q) ÷ 2: LOSS 0.13-0.88 s (q 27-120 ms), DEEP18 0.15-1.87 s
  (q 27-294 ms) (derived). So P with R sits between P and P with B.

The model does not explain all of E. On LOSS window, cause 2 at most (F ÷ rate) plus a full queue is 0.86 + 0.12 = 0.98 s
against E = 1.53 s; on CLEAN read-ahead it gives at most 0.19 + 0.04 = 0.23 s against the 572 ms read-ahead adds over
window (derived). The rest (theory, unchecked): BBR's share for a new flow beside a long-running one is less than half;
loss recovery on LOSS; the client's own work storing keep frames on CLEAN. A gain larger than predicted where the model
misses is evidence about that rest, not a refutation of the model's direction.

## Window cells (X during the fill)

| cell | arm | press to *✓ Lossless*, Δ | label | refuted if |
| --- | --- | --- | --- | --- |
| LOSS | P | 0 to −0.10 s: tie | derived (D 1.9-5.1 MB; *corrected (m3)*, first written "D ≥ 1.9 MB") | median Δ below −0.25 s, or P's interval excludes zero |
| LOSS | B | tie | theory | B's interval excludes zero on the faster side |
| LOSS | P with B | −0.70 to −0.78 s, beyond its interval | derived | interval contains zero, or median above −0.35 s |
| LOSS | P with R | between P's and P with B's: −0.65 s to 0 | derived | median faster than P with B's by more than P with B's half-interval, or slower than P's beyond its interval |
| DEEP18 | P | 0 to −0.11 s: tie | derived | median below −0.25 s, or interval excludes zero |
| DEEP18 | B | tie | theory | interval excludes zero on the faster side |
| DEEP18 | P with B | −0.61 to −0.86 s, beyond its interval (*corrected (m2)*, first written "−0.66 to −0.86 s") | derived | interval contains zero, or median above −0.31 s, half the gain's lower end as LOSS's (first written "−0.33 s") |
| DEEP18 | P with R | between P's and P with B's: −0.71 s to 0 | derived | as LOSS |
| LTE | every arm | tie (E = 64 ms is all there is to gain) | derived from measured | any arm's median below −0.15 s with its interval excluding zero |
| CLEAN | every arm | tie (the press is the decode, LC:226) | derived from measured | any arm's median below −0.10 s with its interval excluding zero |

**By §5's rule (D:141-144)**: P is predicted **not adopted** (no gain beyond its interval on LOSS, DEEP18 or LTE). P with B is
predicted to improve beyond its interval on LOSS and DEEP18, two of three; whether that "adds to P" counts when P is not
adopted is §5's to read, not this page's. P with R: no confident prediction, its derived range spans zero.

## Read-ahead cells (X during the keep part; P′ here only)

**Which press §5 means is not settled by its text.** It runs these cells "as LINK-CEILING and READ-AHEAD-O1 ran them" (D:132-133),
a press 1 s after frame 0 shown, when the keep part had **not started** on LOSS and DEEP18 (READ-AHEAD-O1.md:34, measured).
Both readings are predicted, so neither is written after a run:

* **(a) the 1 s press.** LOSS and DEEP18 are window cells in all but name (2 674 and 2 177 ms against window's 2 624 and
  2 318, measured): every arm as in the window table, and **P′ ties the release** (no keep part to pause, derived). CLEAN and
  LTE: below.
* **(b) a press once the keep part runs** (as K1, READ-AHEAD-O1.md:25: CLEAN 1.7, LTE 2.0, LOSS 3.7, DEEP18 3.6 s): every
  form as CLEAN and LTE below, with D the keep part's written-ahead bytes (READ-AHEAD-O1.md:36: 8 to 32 keep frames written,
  3.7-14.9 MB, derived × 464 166 B).

| cell | arm | press Δ | label | refuted if |
| --- | --- | --- | --- | --- |
| CLEAN, LTE | P, P′ | tie, P′ tied with P (D far above F) | derived | either's interval excludes zero on the faster side by more than 0.10 s |
| CLEAN, LTE | B | tie | theory | interval excludes zero on the faster side |
| CLEAN | P with B | −0.15 to −0.17 s from the link | derived | slower than the release beyond its interval; a gain beyond −0.25 s says the rest above is the share or the client, not the link |
| LTE | P with B | −0.01 to −0.27 s: a tie is inside it (*corrected (m2)*, first written "−0.05 to −0.27 s") | derived | slower than the release beyond its interval; a gain beyond −0.27 s is the rest above, as CLEAN's (first written "interval contains zero with median above −0.03 s", which the corrected range no longer supports) |
| CLEAN, LTE | P with R | between P's and P with B's | derived | as the window table |
| LOSS, DEEP18 under (b) | P, P′, P with B, P with R | as the window rows of their form, P′ tied with P | derived | as there |

## The other readings, every cell

| reading | arm | prediction | label | refuted if |
| --- | --- | --- | --- | --- |
| J1 asked during the pause | every arm | tie: an ask ranks above every fill stream on its connection (`take_ask_priority`, D:96; S6, D:190-191), the pause never holds it (the change, D:123), and the exact connection's share is the same in every arm | theory | any arm's J1 slower beyond its interval |
| first picture | P, P′, P with R | tie: these arms act only on a press (read, D:93-96) | derived | slower beyond its interval |
| first picture | B, P with B | tie: a send window that follows cwnd keeps the pipe full (theory); on one connection the window alone cost the fill +13 to +108 ms (measured, D:95) | theory | slower beyond its interval |
| refill end after the press | P, P′ | +1 round trip (the resume's ask) to +0.93 s: from +0.04-0.05 s (derived, LOSS, DEEP18, LTE) to EXACT-LEVERS' +0.37 to +0.93 s under Cubic (measured, D:41-42) | derived, measured bound | earlier than the release beyond its interval, or later by over 1.5 s |
| refill end | B | 0 to +0.11 s | measured analog, D:95 | later by over 0.3 s |
| refill end | P with B | P's plus B's: +0.04 s to +1.04 s (P's +0.04 s to +0.93 s, derived and measured, D:41-42; B's 0 to +0.11 s, measured analog, D:95) | derived from two bounds; that the two costs add is theory | earlier than the release beyond its interval, or later by over 1.8 s (P's 1.5 s plus B's 0.3 s). *Added (B2)*: first written with no row for P with B |
| refill end | P with R | P's, plus the bytes sent twice ÷ rate | derived | earlier than P's beyond its interval |
| bytes sent twice | P, P′, B, P with B | 0: no stream is reset; what was written still arrives (D:66-72) | read | any arm but P with R above zero beyond the release's |
| bytes sent twice | P with R | N × (RTT + q) × rate ÷ 2 plus at most one frame in progress: LOSS 4 × 67 ms × 1.25 MB/s = 0.34 to 11 × 160 ms × 1.25 MB/s = 2.2 MB, DEEP18 4 × 73 ms × 1.125 MB/s = 0.33 to 11 × 340 ms × 1.125 MB/s = 4.2 MB, as its time cost: 1.87 s × 2.25 MB/s (derived; never above D, 5.1 MB at N = 11). *Corrected (B1)*: first written "DEEP18 0.37-2.2 MB", LOSS's rate and upper end | derived | above D, or zero |

## Fixtures and limits (§5's, D:148-150)

`dbts_b1` and its view `dbts_b1-q8-g8`; headless Chromium, software decode, one 4-vCPU container; the relay's one queue as the
model of a phone's radio queue (theory). **No host cell**: this file runs nothing on the lab host, so §5's host cell
(D:133) is left out of the run and of these predictions. The model's inputs D, W and q are bounds from other rows, not
read in this run; its own run reads bytes sent twice, and its server logs can read D at the press if the run's page wants
to check the model's inputs.
