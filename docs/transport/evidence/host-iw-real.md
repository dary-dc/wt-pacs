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
  session. Readings: `firstShownMs`, frame 0 shown on the page's clock from navigation, and `fillMs`. `assign.py` places a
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

RUNS_TABLE

## Verdict

VERDICT

## What did not go as planned

* Run U lost 8 of its 12 blocks: a check that began while the servers were being recreated got "Opening handshake failed",
  and `jump.mjs` kept waiting 180 s for a frame, five times. Fixed before the next runs (a page error now ends the visit:
  2 s on a local page throwing that error, against a hang before); U's 4 complete blocks are kept and U2 reran the series.
* Run D (`dbts_b1-q8-g8`, with the server's path rows) passed the job's 1 MiB of results and was withheld whole, its switch
  log with it, so none of its 403 checks could be placed; D2 reran it without path rows. Run U's path rows are the only ones.

Raw rows: `claude/work-ledger:docs/queue/HOST-IW-REAL/` (`*-rows.txt` from `read.sh`, `*-host/` the host's answers,
`*-placed.jsonl` from `assign.py`, `analyze.py`, `paths.py`); the host's answers also under
`lab-host/results:results/20261209-0923-iw-real-u/`, `-1041-iw-real-d2/`, `-1118-iw-real-u2/`.
