# Does `bbr` cost or gain against `cubic-restart` on the lab host's real path? (2026-12-09)

The question (T1, the part a path can give): on the real, rate-capped path between a GitHub-hosted runner and the lab host,
is one session's fill slower or faster under `bbr` than under the default `cubic-restart`? It informs whether `bbr` stays
opt-in; it never withdraws it or moves the default alone (T1 needs a phone on a radio link).

## Protocol

Written 2026-12-09 10:22 UTC, amended 11:12 UTC, both before any row, by the session that ran it, in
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
Never claims: a phone, a radio's loss mix, a path that drops, rates above about 50 Mbit/s, a larger fill.

## Results (**measured**)

| run | checks placed (A, AA, B) | fill median A / AA / B, ms | B-A [95 %] | AA-A [95 %] |
| --- | --- | --- | --- | --- |
| N1, westcentralus, 156 ms | 85, 90, 93 (12 blocks) | 3 434 / 3 432 / 3 208 | **-6.9 %** [-8.3, -5.5] | -0.3 % [-2.1, +0.7] |
| N2, us-west-2, 198 ms | 74, 82, 79 (11 complete blocks) | 4 056 / 4 058 / 3 745 | **-7.5 %** [-8.5, -6.5] | +0.0 % [-0.4, +1.2] |
| P, westus2, 181 ms (not in the rule) | 17, 18, 21 (3 blocks) | 3 888 / 3 795 / 3 459 | -10.5 % [-12.1, -8.5] | -2.4 % [-4.1, +1.5] |

* Frame 0 shown moved with the fill: B-A -8.5 % (N1), -8.6 % (N2). No check failed inside a slot (14 failed in the gaps
  between slots, a server's recreate); no placed check saw the runner's `RcvbufErrors` rise.
* **The server's path rows** (P, 73 fills): 1 packet lost of 374 191 sent; one congestion event, in an A fill; peak RTT over
  min RTT 1.00-1.01. Each fill is 7.52 MB; by the end of its first second B had sent 1.29 MB, A and AA 0.50 MB (medians); all
  three had sent all of it by the second row, 2 s (1 s rows, so the arms' end times are not resolved).

## Verdict

**BBR gains**, by the rule, in both runs: -6.9 % and -7.5 % on one session's fill, each interval excluding 0 and far outside
the A/A spread. The prediction is **not** what happened, and for a reason that limits the verdict: these fills never reached
the path's cap. A 7.52 MB fill averages about 15-17 Mbit/s over its 3.4-4.1 s (*derived*), below the 53 Mbit/s cap, with no
loss and no queue (RTT flat). So the policer was never met and the policer reading is **not obtained**: nothing here says how
either controller behaves at the cap. What was measured is the opening of a cold session at 156-198 ms: BBR's start sends
about 2.6x Cubic's bytes in the first second (*measured*, P) and the fill ends sooner. Why the opening differs is not read
here (both double per round trip in theory; the server's rows are 1 s apart).

Scope: one series, one session, three runner regions, no loss on the path. It does not withdraw the relay's "+2-13 % on
clean cells" for `bbr` (those cells are loss-free too, at other sizes) and does not move the default: T1 stays open on a
phone's radio link and on a fill large or long enough to meet the cap.

Rows: `claude/work-ledger:docs/queue/HOST-CC-POLICER/` (`n1-*`, `n2-*`, `p-*`; `analyze.py`, `policer.py`, `paths.py`,
`growth.py`).
