# Does `bbr` cost or gain against `cubic-restart` on the lab host's real path? (2026-12-09)

The question (T1, the part a path can give): on the real, rate-capped path between a GitHub-hosted runner and the lab host,
is one session's fill slower or faster under `bbr` than under the default `cubic-restart`? It informs whether `bbr` stays
opt-in; it never withdraws it or moves the default alone (T1 needs a phone on a radio link).

## Protocol

Written 2026-12-09 10:22 UTC, amended 11:09 UTC (corrected 2026-12-09, §Correction), both before any row, by the session that ran it, in
`claude/work-ledger:docs/queue/HOST-CC-POLICER.md` §Protocol, from `docs/queue/TRANSPORT-HOST-PROGRAM.md` §Program rank 3.

* **Arms**, switched on the host's clock inside one runner run (`lab/host/arms.sh` at `5ae01d87e`, a Williams square and its
  mirrors): **A** `cubic-restart` (the default), **AA** the default again (the A/A noise floor, interleaved), **B**
  `--congestion bbr`. Every server recreated for each 45 s slot; each check placed in an arm by `lab/net-client/assign.py`
  (1 000 ms margin) or dropped.
* **Client**: `lab/net-client/jump.mjs` cell F (one session's fill, from a fresh page) on `dbts_b1-q8-g8`, the product's
  WebTransport client, back to back for the job's length.
* **Runs**: N1 and N2, 12 blocks each, without the path sampler (HOST-IW-REAL's run D lost its results over 1 MiB with it);
  P, 3 blocks with the sampler, for the server's path rows only, not pooled into the rule.
* **Rule**: per block the median fill of each arm; B-A and AA-A as fractions of A, their median over blocks and a 95 %
  bootstrap interval (10 000 resamples of blocks, seed 1). **BBR costs** if in both N runs B-A is at least +2 %, its interval
  excludes 0 and it exceeds the A/A spread (the upper end of |AA-A|'s interval); **BBR gains** the mirror; else a tie.
* **Policer reading**: a fill's first loss with its RTT within 20 % of min RTT reads as a policer, above it as a queue.
* **Prediction** (*theory*, written before the rows): BBR's fill 0.85-1.0x Cubic's with no profile, if the path's cap is a
  token-bucket policer that drops without a standing queue.

## Fixtures and limits

The lab host (2 vCPU; the release at `621caeaa5`, H mode; the path's cap about 53 Mbit/s each way, outside both kernels:
[`host-ceiling.md`](host-ceiling.md)). Three GitHub-hosted `ubuntu-24.04` runners (4 vCPU, headless Chromium, software
decode), one a run, in the regions GitHub picked: westcentralus (TCP RTT 156 ms, `rmem_max` 1 MiB), us-west-2 (198 ms,
4 MiB), westus2 (181 ms, 1 MiB). One series, `dbts_b1-q8-g8` (7.52 MB a fill, the server's count); one session at a time; no
link profile (the LTE form was not run: the host's egress helper is not installed). 2026-12-09 12:53-14:19 UTC.
Never claims: a phone, a radio's loss mix, a path that drops, what either controller does at the cap (each fill meets it for
about a second, which the 1 s path rows cannot resolve), a fill that stays at the cap for seconds, rates above the cap
(corrected 2026-12-09, §Correction).

## Results (**measured**)

| run | checks placed (A, AA, B) | fill median A / AA / B, ms | B-A [95 %] | AA-A [95 %] |
| --- | --- | --- | --- | --- |
| N1, westcentralus, 156 ms | 85, 90, 93 (12 blocks) | 3 434 / 3 432 / 3 208 | **-6.9 %** [-8.3, -5.5] | -0.3 % [-2.1, +0.7] |
| N2, us-west-2, 198 ms | 74, 82, 79 (11 complete blocks) | 4 056 / 4 058 / 3 745 | **-7.5 %** [-8.5, -6.5] | +0.0 % [-0.4, +1.2] |
| P, westus2, 181 ms (not in the rule) | 17, 18, 21 (3 blocks) | 3 888 / 3 795 / 3 459 | -10.5 % [-12.1, -8.5] | -2.4 % [-4.1, +1.5] |

* Frame 0 shown moved with the fill: B-A -8.5 % (N1), -8.6 % (N2). No check failed inside a slot (14 failed in the gaps
  between slots, a server's recreate); no placed check saw the runner's `RcvbufErrors` rise.
* **The server's path rows** (P, 73 sessions over 1 MB: 71 whole fills of 7.52 MB and two AA sessions cut at their slot's
  end, 4.01 and 4.29 MB, whose partial sends are in the packet count): 1 packet lost of 374 191 sent; one congestion event, in
  an A fill. Peak RTT over min RTT, per arm, median 1.016 A, 1.008 AA, 1.003 B, maximum 1.24 A, 1.11 AA, 1.17 B: one A fill
  above the policer reading's 20 %. By the end of its first second B had sent 1.29 MB, A and AA 0.50 MB (medians); between
  that row and the next, 1 s later, each fill sent nearly all the rest, at a median **56.0 Mbit/s for A and AA, 49.7 for B**
  (*derived*, a lower bound: the bytes may leave in less than the second), at or above the about 53 Mbit/s cap. The 1 s rows do
  not show what happens inside that second (corrected 2026-12-09, §Correction).

## Verdict

**BBR gains**, by the rule, in both runs: -6.9 % and -7.5 % on one session's fill, each interval excluding 0 and far outside
the A/A spread. The prediction is **not** what happened, and the policer reading is **not obtained**: not because the fills
stayed below the cap, but because the 1 s path rows cannot resolve the second in which each fill meets it (corrected
2026-12-09, §Correction). On the server every fill sends nearly all its 7.52 MB between its first and second rows, at about
the cap (median 56.0 Mbit/s A and AA, 49.7 B, *derived*, a lower bound); the client's 3.4-4.1 s, about 15-17 Mbit/s averaged
(*derived*), also hold the page, the handshake at 156-198 ms and the decode. Cubic sends above the cap with one packet lost over
all its fills: a buffer absorbs it, or the cap is not a tight policer (*derived*, not resolved). RTT stays near its minimum as a median,
not in every fill (maxima 1.11-1.24). What differs between the arms is the first second: BBR's start sends about 2.6x Cubic's
bytes (*measured*, P), then both run at about the cap, and the fill ends sooner. Why the opening differs is not read here (both
double per round trip in theory; the server's rows are 1 s apart).

Scope: one series, one session, three runner regions, no loss on the path. It does not withdraw the relay's "+2-13 % on
clean cells" for `bbr` (those cells are loss-free too, at other sizes) and does not move the default: T1 stays open on a
phone's radio link, and the policer reading needs finer path rows or a fill that stays at the cap for seconds (corrected
2026-12-09, §Correction).

Rows: `claude/work-ledger:docs/queue/HOST-CC-POLICER/` (`n1-*`, `n2-*`, `p-*`; `analyze.py`, `policer.py`, `paths.py`,
`growth.py`).

## Correction (2026-12-09, the review's blocker B1)

The review (`claude/work-ledger:docs/queue/HOST-CC-POLICER-REVIEW.md`, rows in its folder: `rate-blind.txt`, `paths-blind.txt`)
found the explanation contradicted by this row's own server rows; the numbers and the verdict reproduce and stand. The first
text read, in the Verdict: "these fills never reached the path's cap. A 7.52 MB fill averages about 15-17 Mbit/s over its
3.4-4.1 s (*derived*), below the 53 Mbit/s cap, with no loss and no queue (RTT flat). So the policer was never met and the
policer reading is **not obtained**: nothing here says how either controller behaves at the cap. What was measured is the
opening of a cold session at 156-198 ms: BBR's start sends about 2.6x Cubic's bytes in the first second (*measured*, P) and the
fill ends sooner." and in its scope "T1 stays open on a phone's radio link and on a fill large or long enough to meet the cap";
in the never-claims "rates above about 50 Mbit/s, a larger fill"; in the path rows "(P, 73 fills)", "peak RTT over min RTT
1.00-1.01" and "all three had sent all of it by the second row, 2 s (1 s rows, so the arms' end times are not resolved)"; in the
protocol "amended 11:12 UTC". Withdrawn: the 15-17 Mbit/s is an average over the client's whole fill, page, handshake and decode
included; on the server the bytes leave between the first and second rows at about the cap (the median rates above, *derived*
from P's 1 s rows); RTT is flat only as a median; 73 sessions hold two cut ones; the protocol's amendment is stamped 11:09 UTC
in `claude/work-ledger:docs/queue/HOST-CC-POLICER.md`.
