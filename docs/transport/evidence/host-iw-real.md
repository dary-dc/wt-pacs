# The initial window at a real RTT, with the opening ask (2026-12-09)

The question (T2): should the server's initial congestion window stay at 12 000 B (quinn's default) or move to 38 400 B
(32 packets), on a real internet path at 140-200 ms, with the opening ask on as the product ships it?

## Theory (**sourced**, then **derived**)

* RFC 9002 §7.3.1: "While a sender is in slow start, the congestion window increases by the number of bytes acknowledged
  when each acknowledgment is processed." So the window about doubles a round trip, and a window 3.2 times larger reaches
  a given size about log2(3.2) = 1.7 round trips sooner (**derived**), on a transfer larger than both windows and while the
  path's queue does not drop.
* **Prediction** (written before any row, `claude/work-ledger:docs/queue/TRANSPORT-HOST-PROGRAM.md` §Program rank 1): with the
  opening ask, the first exact picture 0 to −5 % and never better than one RTT; the fill within ±3 %; or a cost on larger
  asks if the path's policer acts as a shallow queue.

## Protocol

Written 2026-12-09 09:17 UTC by the session that ran it, before any row, and narrowed after two probes before any measured
row (`claude/work-ledger:docs/queue/HOST-IW-REAL.md` §Protocol and §Protocol amended).

* **Arms**, server flags switched on the lab host's clock inside one runner run (`lab/host/arms.sh`, three arms, `lab/order.mjs`'s
  Williams square and its mirrors, 12 blocks of 45 s slots): **A** the incumbent, 12 000 B; **AA** the incumbent again;
  **B** `--initial-window-bytes 38400`. AA beside A is the noise floor, interleaved through the whole run.
* **The check**: `lab/net-client/jump.mjs --cell F` from a GitHub-hosted runner against the deployed page (the product's
  `ts` client, the opening ask as shipped), back to back for the run's length; each check a fresh browser and a fresh
  session. Readings: `firstShownMs`, frame 0 shown on the page's clock from navigation, and `fillMs`, on the view worker's clock from the fill's issue (`client/view/controller.js`, `now() - this.issuedAt`): the two start at different moments, so the table sets them side by side, not one inside the other. `assign.py` places a
  check in the arm whose slot holds it whole, 1 000 ms clear of both ends, and drops the rest.
* **Rule** (the program's, with its noise-floor correction): adopt B only if, in both series, B−A's median over blocks of the
  per-block medians is −2 % or lower on the first picture, its 95 % bootstrap interval (10 000 resamples of blocks, seed 1)
  excludes 0, and its size exceeds the upper end of |AA−A|'s interval; and in neither series is B−A's fill median above +2 %
  with an interval excluding 0. Else a tie, and a tie keeps A.

## Fixtures and limits

* **Host**: the lab host (2 vCPU, about 1 GB), deployed at `claude/release-v0` `621caeaa5` in `host` mode with the `-stats`
  image (`telemetry lab-levers`); its path carries about 53 Mbit/s each way, capped outside both machines
  ([`host-ceiling.md`](host-ceiling.md)). Every claim here is under that cap and on that one path.
* **Clients**: one GitHub-hosted `ubuntu-24.04` runner a run (4 vCPU, headless Chromium on SwiftShader, software decode),
  in the region GitHub picked; `RcvbufErrors` never rose in any placed check (client-bound: no).
* **Series**: `usb_cine` (64 frames, 8-bit, lossless HTJ2K: frame 0 shown is the first exact picture) and `dbts_b1-q8-g8`
  (the DBT view, AV1: frame 0 shown is the view's first picture, **not exact**: the `host` deploy runs no exact server, and
  the viewer's own check fails on this series there, probe 1).
* **Not covered**: an ask behind a queue (the relay's +12 to +25 % cost on a 250 KB ask behind a 10-packet queue is not
  tested here; that is T3's rig, HOST-ASK-QUEUE), a cellular loaded RTT, a phone's handshake, rates above the cap, any second
  path or provider. Cell F checks no pixels.

## Results (**measured**)

Medians of per-block medians; B−A and AA−A as a fraction of A, with their 95 % bootstrap intervals over blocks.

| run | series | runner region, TCP RTT | blocks | checks placed (A, AA, B) | A first picture | B−A first picture | AA−A first picture | A fill | B−A fill | AA−A fill |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U | `usb_cine` | us-west-2, 197 ms | 4 of 12 | 49, 47, 45 | 3 043 ms | −9.5 % [−9.6, −8.9] | +0.4 % [−0.2, +0.7] | 2 989 ms | −11.4 % [−13.0, −8.7] | −0.1 % [−1.3, +1.1] |
| D2 | `dbts_b1-q8-g8` | centralus, 143 ms | 12 of 12 | 106, 107, 108 | 3 036 ms | −8.4 % [−9.6, −6.5] | +0.5 % [−1.1, +1.0] | 2 914 ms | −6.6 % [−8.1, −6.3] | +1.7 % [+1.0, +2.6] |
| U2 | `usb_cine` | us-west-2, 197 ms | 11 of 12 | 84, 95, 101 | 3 074 ms | −9.9 % [−10.2, −9.3] | −0.1 % [−0.8, +0.6] | 3 011 ms | −11.0 % [−12.0, −9.4] | −0.5 % [−0.9, +0.0] |

* **In time** (**derived** from the all-check medians): B shows the first picture 223 ms sooner at 143 ms (D2) and 290 to
  309 ms sooner at 197 ms (U, U2): **1.5 to 1.6 round trips**, near the theory's 1.7.
* **No check failed inside a slot** in any arm (A, AA, B: 0 of 239, 249, 254 placed); the runner's `RcvbufErrors` never rose.
* **The server's path rows** (run U only, `usb_cine`, every fill of more than 1 000 packets): A 63 fills, 0.02 % of packets
  lost, congestion events in 5; AA 56, 0.03 %, 2; B 54, 0.01 %, 2; min RTT median 196 ms in each. The larger first window
  raised no loss on this path.
* **D2's fill A/A**: +1.7 %, its interval excluding 0, so on that reading the noise floor is about 2.6 %; B's −6.6 % clears it.

## Verdict

**38 400 B wins within these cells** by the rule written before the rows: in both series B−A on the first picture is −8.4 to
−9.9 %, each interval excludes 0 and clears the first picture's A/A floor (at most 1.1 %; the fill's A/A reaches +1.7 %
[+1.0, +2.6] in D2), and the fill is lower, not higher (−6.6 to −11.4 %). It met the rule in all three runs, U on 4 blocks only.

**The default does not move on this result.** 12 000 B is the owner's call of 2026-10-13, with 38 400 B opt-in
([`../link-conditions.md`](../link-conditions.md) item 3), and its one measured cost is a case these cells cannot reach: a
250 KB ask behind a 10-packet queue, +11.8 % on the relay ([`../transport-conclusions.md`](../transport-conclusions.md) §3).
The standard leans the other way too: "Endpoints SHOULD use an initial congestion window of ten times the maximum datagram
size (max_datagram_size), while limiting the window to the larger of 14,720 bytes or twice the maximum datagram size"
(RFC 9002 §7.2); 38 400 B is 32 packets. So the change is a trade-off for the owner's word, or waits for the queued case run
on the host with a 38 400 B arm.

*Corrected 2026-12-09 (its review): the verdict read "**Adopt 38 400 B** by the rule written before the rows: … clears the
A/A floor (at most 1.1 %) …", and the scope ended "The change of the server's default is a build, owed."; the rule's win is
kept, the adoption is not, and the A/A floor is scoped to the first picture.*

The prediction was wrong in size: it said 0 to −5 % and never more than one RTT, from the relay; the host shows 1.5 to 1.6
RTT, what slow start's arithmetic gives when the window, not the opening ask, is what the first picture waits on.

**Scope**: a fresh session's first picture and fill, one viewer at a time, the opening ask on, on one path at 143 to 199 ms
under a 53 Mbit/s cap with no loss at rest, two series, three runner runs in two regions: `usb_cine` twice in us-west-2,
`dbts_b1-q8-g8` once in centralus (the protocol asked two runs a series; run D was withheld whole). **Not decided here**: an ask behind
a queue, where the relay measured +12 to +25 % for 38 400 B (T3's rig, HOST-ASK-QUEUE, can run B beside its arms); a
cellular loaded RTT; a phone.

## What did not go as planned

* Run U lost 8 of its 12 blocks: a check that began while the servers were being recreated got "Opening handshake failed",
  and `jump.mjs` kept waiting 180 s for a frame, five times. Fixed before the next runs (a page error now ends the visit:
  2 s on a local page throwing that error, against a hang before); U's 4 complete blocks are kept and U2 reran the series.
* Run D (`dbts_b1-q8-g8`, with the server's path rows) passed the job's 1 MiB of results and was withheld whole, its switch
  log with it, so none of its 403 checks could be placed; D2 reran it without path rows. Run U's path rows are the only ones.

Raw rows: `claude/work-ledger:docs/queue/HOST-IW-REAL/` (`*-rows.txt` from `read.sh`, `*-host/` the host's answers,
`*-placed.jsonl` from `assign.py`, `analyze.py`, `paths.py`); the host's answers also under
`lab-host/results:results/20261209-0923-iw-real-u/`, `-1041-iw-real-d2/`, `-1118-iw-real-u2/`.
