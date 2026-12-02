# RELEASE-ASKS-FIRST-REVIEW: findings on PR 473

PR 473, `claude/release-asks-first` `0db4c658f` into `claude/eval-release`, opened by this review on 2026-12-02
(the writing session's permissions refused it). The reviewing session wrote none of the PR. Read: the whole diff
from the merge base, the stream-shape ADR, `WIRE.md`, `docs/native/quic-compared.md` §9.5 and §9.7,
`claude/page-runs:docs/reviews/page-runs.md` §Transport, and the rows. Gate and mutants: §Checks.

## Blockers

**B1. The timing skipped the cells where this repository has already measured the shipped shape slower, and the
evidence the ADR cites is for another arm.**

* What ships is asks first **uncapped**: every frame on its own stream, under quinn's default send window
  (`docs/defaults.md`: `--send-window-bytes`, "quinn's default"; no default changed by the PR).
* The adoption evidence the ADR quotes is page-runs' **WT-AF**, which is `--stream-mode per-frame-asks-first
  --send-window-bytes 6291456`, verbatim from `claude/page-runs:docs/reviews/page-runs.md`: "**WT-AF**
  (`--stream-mode per-frame-asks-first --send-window-bytes 6291456`: #39's lever as row 211 measured it, asks first
  under a 6 MiB send window". The ADR's quote keeps "asks first under a 6 MiB send window" but the PR ships it without
  the cap.
* The repository's own measurements of the **uncapped** shape behind deep loss-free FIFOs, `quic-compared.md` §9.7
  *Measured* (row 211, Chromium 141, another rig and fixture, decoding off): fill **1 589 against `shared`'s 1 432 ms
  at 103 Mbit/s behind a 360 ms FIFO (+11 %, above `shared`'s max)** and 6 493 against 6 386 ms at 18 Mbit/s behind
  800 ms (+1.7 %, above `shared`'s max); row 180 (§9.5): the ask ×1.05 of `shared` at 103 Mbit/s behind 360 ms.
  §9.7's theory (*derived*) gives the uncapped ask ×1.35–1.52 of `shared`'s at 103 Mbit/s and up behind deep FIFOs,
  where the 6 MiB cap gives ×1.00.
* The PR's timing (*measured*) covered CLEAN (90 Mbit/s, a 300-packet queue, about 40 ms), LTE (50 Mbit/s, 3 300
  packets, about 0.8 s, but 0.1 % random loss, which holds Cubic's window near 38 packets, page-runs' own
  derivation) and LOSS (20 Mbit/s, 1 % Gilbert-Elliott). **No cell is a deep FIFO without random loss at 100 Mbit/s
  or more**, the cell where the earlier rows measured and the theory predicts a cost. A home Wi-Fi link with a
  bloated buffer, the demo's link, is that cell.
* The ADR §Asks first mentions neither row 211's fill cost nor §9.7's prediction. `CLAUDE.md` §Measurement: "Say
  where the host saturates and claim nothing past it"; the queue's standing rule: "every product change is timed
  interleaved against its parent on the cells its change could move, and a slowdown blocks it".

*Fix:* add to `lab/asks-first/run.mjs` the loss-free deep-FIFO forms row 211 found the cost in, at least
**103 Mbit/s, 46 ms, a 360 ms FIFO** and **18 Mbit/s, 46 ms, an 800 ms FIFO** (the relay's `--queue-pkts` sized to
the queue), pre-register them in the ADR before the rows, and time P, AA, A interleaved on J1, J3 and F as before.
No measure worse: the ADR records them and the PR merges. A measure worse: either time **A with
`--send-window-bytes 6291456` as the default** (the arm the evidence adopted; §9.7: never behind `shared` under the
cap) on every cell, CLEAN, LTE and LOSS included, against P, or leave asks first out of this release; both are the
fix's call by the rule, not the owner's. The ADR names row 211's and row 180's numbers either way.

**B2. Docs that still state the removed shape as today's** (`CLAUDE.md` §Docs: corrected in place).

* `docs/WIRE.md` §(intro), line 10: the banner "prints ... `stream_mode=`"; `banner.rs` no longer prints it.
* `docs/WIRE.md` §An ask during a fill: "So a fill and an ask never share the connection, and there is nothing for a
  stream priority to order ... Ask-order priority (`per-frame`) does not shorten that: the fill frames already
  written were asked first, so they outrank the ask's frame." Under asks first the ask's stream outranks them; that
  is the change itself. Mark it as the shared stream's, to 2026-12-02, and point to §Media streams.
* `docs/WIRE.md` "Candidate 2, asks ranked above fill at the transport (`--stream-mode per-frame-asks-first`, lab
  only)": now the product's shape; one dated clause.
* `docs/transport/transport-conclusions.md`, *The tree as it builds*: "`--stream-mode` defaults to `shared`".
* `docs/adr/telemetry-server-pipeline.md`: "The summary carries `stream_mode`, `series` and `series_frames`";
  `RunMeta.stream_mode` is removed by the PR.

## Minor (not blocking)

* m1. `lab/devices/arms.json` keeps the arm name `shared` for what is now asks first (devices.md says so in an
  italic note); `lab/client-telemetry` still labels a record `stream_mode: "shared"` by default. Lab labels only;
  rename when next touched.
* m2. `lab/scripts/server_ab.sh` writes `stream_mode per-frame` into its header; the server has no mode now, so
  the line can go.
* m3. The ADR's "The server sent fewer packets on the jump cells ... not explained" is honest; the fix's deep-FIFO
  rows (B1) are where that would show as a cost if it is one.

## What holds

* The server's one shape: `link.rs` `Media` is a plain struct, asks ranked by `take_ask_priority`, the fill by
  `take_priority`; `stream_mode.rs`, `--stream-mode`, `StreamMode` and `--ask-stream-priority` gone, the default
  build's refusal test updated. Simpler than the parent: −380 +981 lines, of which 632 are the lab's rows and rig.
* Tests rewritten for one frame a stream: order checks a client cannot observe across streams became set checks,
  each frame still checked whole (`Frames::whole`); the stall test reads one whole and one cut stream left open;
  the stopped-stream test now claims the session goes on, which is what a per-frame stream means. No claim weakened
  beyond what a client can observe.
* The timing: `node lab/asks-first/summary.mjs lab/asks-first/rows-1202.jsonl` reproduces `summary-1202.txt` byte
  for byte; the pre-registration (`ad7af8b57`, 16:48:48 UTC) predates the first counted row (16:49:14 UTC), the
  pilot sentence included. Within its three cells, nothing is worse.

## Checks

* **Gate, full, on the PR merged with the tip** (`6fe34cf6b`: `0db4c658f` + `claude/eval-release` `f939a78bf`, a clean
  merge): every step green; the decoders' rebuild was refused by Docker Hub (429) and passed with the same digest
  read from `mirror.gcr.io` (a local, reverted `pins.sh` edit), then the three absence checks green. Skips are the
  gate's own: the cross-codec viewer arm and Firefox, the two ingests compared, DICOM to `.sbnd`, the stacks end to
  end, optimal quality, the native decode, painter and window (no ingest build, no lavapipe), nginx. `gate.txt`.
* **Mutants** (`mut.sh`, `mutants.txt`), `an_ask_finishes_ahead_of_the_fill_queued_before_it` run three times each:
  asks at the fill's rank fails 3 of 3; ranks swapped fails 3 of 3; unmutated passes 3 of 3.

## Fixtures and limits

The PR's: `dbts_b1-q8-g8` (23.2 MB) and `dbts_b1` (107.4 MB exact), one DBT volume, no ultrasound clip; one 4-vCPU
container, headless Chromium, software decode; the relay's link models assumed. Row 211's: `dbt10_ea1141` (24
frames, 13.6 MB HTJ2K), Chromium 141, decoding off, another rig. This review timed nothing.

## For the owner

The change is the right idea and its code and tests are sound: each frame gets its own stream and a frame you jump to
is sent first, and on the three simulated links it was timed on, a jump during the download came two to seven times
faster with nothing slower. It is not merged yet for one reason. The evidence it cites for adopting asks first was
measured with the server holding at most 6 MiB of unacknowledged data; the change ships without that limit. Without
it, earlier runs in this repository found the download about 11 % slower on a fast link whose router keeps a deep
queue (103 Mbit/s behind 360 ms of buffering), and the theory in `quic-compared.md` §9.7 predicts the same. Home
Wi-Fi often has such a buffer, and none of the three links timed here has one. The fix row times that link too; if
it is slower there, it tries the 6 MiB limit as the default, which the theory says can never be behind today's
server. The other blocker is wording: five doc passages still describe the old one-stream server as today's.
