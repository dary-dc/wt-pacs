# ADR: one shared stream for a session's frames

**Status:** accepted · **Date:** 2026-09-26 — default set 2026-09-11, confirmed natively 2026-09-15
and in Chromium 2026-09-25 (HOL1) · **Closes:** §6 of
[`frame-framing-and-loop-shape.md`](frame-framing-and-loop-shape.md) · **Tags:** transport,
wire · **Superseded 2026-12-02** by [§Asks first](#asks-first-2026-12-02): one stream a frame, every ask
ranked above the fill, is the only shape; `--stream-mode` is removed (the shared stream's last commit:
`5d0d454cc`). *Held out of the 2026-12-04 release by the deep-FIFO timing in §Asks first. **Adopted 2026-12-11** with
`bbr` as the default controller and the downloader's fix ([§Adopted](#adopted-ranked-streams-under-bbr-2026-12-11)):
the release ships ranked streams.*

## Decision (2026-09-26 to 2026-12-02)

* **One shared uni stream per session is the default** (`--stream-mode shared`).
* **`pool:k` is closed.** No cell on either rig recommends it, and it costs where the others tie.
  Retired; code in history at `6e9c126`.
* **`per-frame` stays a flag**, and ranks each stream by ask order — earlier asks outrank later
  ones. It measured level with `shared`, not better, and level is not a reason to change a default.
  **It is kept on purpose (the owner, 2026-10-03):** `shared` is not proven best either. On one
  stream a lost packet holds back every frame behind it (head-of-line blocking), and the cells so far
  only show the two level, not that the blocking never costs.
* **The WebSocket path is one ordered stream by construction**, so the question does not arise
  there.

All three shapes carry the same length-prefixed envelope ([`WIRE.md`](../WIRE.md)); they differ only in
how long a stream lives: one per session, `k` per session dealt round-robin, or one per frame.

## Asks first (2026-12-02)

*Not adopted for the 2026-12-04 release: the deep-FIFO timing below found its fill after a jump slower, with and
without a 6 MiB send window (RELEASE-ASKS-FIRST-FIX). The decision stands as this branch's, for next week's queue.*

**Decision.** The server sends every frame on a uni stream of its own; an ask's stream ranks above every fill
stream, earlier asks above later ones, and fill streams rank by fill order (`server/src/transport/link.rs`). There
is no other shape and no setting. The WebSocket path is unchanged. *Corrected 2026-12-25:* until then an ask waited behind
every fill stream's header still queued at quinn's default rank; a quinn-proto patch now moves a stream when it is ranked
([`../transport/evidence/ask-behind-fill-headers.md`](../transport/evidence/ask-behind-fill-headers.md)). The lab's `--ask-stream-priority` (asks on a second stream beside the shared one, the QS arm of
[`../client/evidence/ask-during-a-fill.md`](../client/evidence/ask-during-a-fill.md)) went with the shared stream.

**Why.** It was #39's lever, `--stream-mode per-frame-asks-first`, a `lab-levers` arm. Measured against the shared
default on one 4-core container, headless Chromium, `dbts_b1` HTJ2K behind the rig's relay
(`claude/page-runs:docs/reviews/page-runs.md` §Transport: results, 14 rounds): "WT-AF is ≤ ×0.8 on both AD forms
(×0.780, ×0.535) with a CR fill of ×0.676 ≤ ×1.05: asks first under a 6 MiB send window is the owner's to adopt; it is
a `lab-levers` flag, so a product build row follows". That row
(`claude/work-ledger:docs/queue-2026-11-30.md`) also times the product page against the parent.

**The timing, pre-registered before the counted rows** (`lab/asks-first/run.mjs`, `summary.mjs`). Arms: **P** the
parent's server (`5d0d454cc`), **AA** the parent again (the noise rule's A/A), **A** this change; the same static
host, page and fixtures, the worker view; Williams-ordered by `lab/order.mjs`, 9 rounds. Links through
`lab/scripts/link_impair.py`, both planes: CLEAN (1 ms, 90 Mbit/s), LTE (19 ms, 50 Mbit/s, 0.1 % loss), LOSS (20 ms,
20 Mbit/s, Gilbert-Elliott 1 %), WINDOW-V0-TIMED's forms. Fixture `dbts_b1-q8-g8` (23.2 MB) with its exact series
`dbts_b1` (107.4 MB). Cells: **J1** a jump to the last frame 300 ms after frame 0 is shown, during the view's fill;
**J3** the same to frame 20; **F** the fill alone; **X** the exact frame on request (`l`) 500 ms after the view
filled, to its paint. Measures: jump, fill, first picture, exact frame (ms). A measure is better or worse past the
noise rule's tolerance, the larger of 30 ms, 5 % and |AA ÷ P − 1|
([`../client/evidence/measurement-noise-floor.md`](../client/evidence/measurement-noise-floor.md)); **any measure worse
on any cell blocks the change** (`claude/work-ledger:docs/queue-2026-11-30.md` §Standing rules). Predictions (*theory*): J1 and J3
better on LTE and LOSS, the ask no longer behind the fill already queued; a tie on CLEAN, where this host's decode
binds; F, first picture and X a tie (one stream or many, the same bytes in the same order). One uncounted pilot
round (LTE, LOSS) read F ×1.09 and ×1.05: the counted rows decide it.

**Results** (*measured*, 2026-12-02, 324 visits, 318 kept, 6 `VOID` by the relay's guard, no error; rows
`lab/asks-first/rows-1202.jsonl`, `summary-1202.txt`). Medians, A ÷ P with a bootstrap 95 % interval; nothing worse
on any cell, so the rule passes.

| link | J1 jump | J3 jump | J1, J3 fill | F fill | first picture | X exact frame |
| --- | --- | --- | --- | --- | --- | --- |
| CLEAN | 798 → 780 ms, ×0.98 tie | 1 740 → 1 567 ms, ×0.90 better | ×0.95, ×1.00 tie | ×0.97 tie | ×0.95–1.02 tie | 307 → 320 ms, ×1.04 tie |
| LTE | 1 599 → 914 ms, **×0.57** | 2 374 → 1 169 ms, **×0.49** | ×0.51, ×0.54 better | ×1.03 tie | ×0.98–1.01 tie | 654 → 661 ms, ×1.01 tie |
| LOSS | 9 972 → 1 463 ms, **×0.15** | 12 419 → 3 213 ms, **×0.26** | ×0.48, ×0.60 better | ×0.97 tie | ×1.00–1.03 tie | 2 707 → 2 538 ms, ×0.94 (interval 0.77–2.53) |

The jump during a fill is where the change acts, as predicted: on LTE and LOSS the asked frame no longer waits
behind the fill already written. On CLEAN this host's decode binds, so the link's order shows only on J3. The fill
alone, the first picture and the exact frame tie, as predicted; the pilot's F ×1.09 did not repeat (×1.03, ×0.97).
The server sent fewer packets on the jump cells (LTE ×0.79–0.82, LOSS ×0.49–0.61; *measured*, not explained: the
rows do not say which bytes the parent sent that this change did not). LOSS's exact frame spreads 0.36–2.66 even
between P and AA, so its ×0.94 is read as a tie.

**Fixtures and limits.** `dbts_b1-q8-g8` and `dbts_b1` only (one DBT volume, 50 frames 2560 × 3328, 10-bit; no
ultrasound clip); one 4-vCPU cloud container, headless Chromium, software decode, decode-bound on CLEAN; the rig's
userspace relay, its three link models *assumed*, not a radio; 9 rounds a cell. No phone, Firefox, Safari or real
link; the WebSocket path is not touched and not timed.

**The deep-FIFO timing, pre-registered before its rows** (2026-12-02, RELEASE-ASKS-FIRST-FIX; the review's B1). The
three forms above have no loss-free deep queue at 100 Mbit/s or more, the cell where the repository has measured the
uncapped shape's fill above `shared`'s: row 211 (`../native/quic-compared.md` §9.7 *Measured*, another rig, Chromium
141, `dbt10_ea1141`, decoding off) read fill 1 589 against 1 432 ms at 103 Mbit/s behind a 360 ms FIFO (+11 %) and
6 493 against 6 386 ms at 18 Mbit/s behind 800 ms (+1.7 %), and row 180 (§9.5) the ask ×1.05 at 103/360. Two more
forms, both planes, no random loss: **DEEP103** (23 ms one way, 103 Mbit/s, `--queue-ms 360`) and **DEEP18** (23 ms,
18 Mbit/s, `--queue-ms 800`). Arms: **P** the release's server (`claude/eval-release` `d5def12b7`), **AA** P again,
**A** this branch merged with it; the page, fixtures, cells J1, J3 and F, measures, 9 Williams rounds and the noise
rule as above. Predictions (*theory*, §9.7: Cubic fills the FIFO in both arms, 4.6 MB at 103/360 and 1.8 MB at
18/800, under Chromium's 6 MiB stream credit that bounds `shared`): F a tie on both forms, though row 211's +11 % at
103/360 is the measured cost this timing looks for; J1 and J3 better or a tie (the ask waits behind the FIFO in both
arms, behind the fill written but unsent only in P); first picture a tie. **Rule:** nothing worse on any cell, then
asks first ships uncapped. Something worse: **A6**, A with `--send-window-bytes 6291456` (page-runs' WT-AF), is timed
against P on every cell of all five forms; nothing worse, and A6 is the change with that window as the default;
anything worse, and asks first stays out of this release. §9.7's side rows measured that cap costing asks first's
fill 31–42 % on shallow queues, so A6 is predicted to fail CLEAN or LOSS's F.

**The deep-FIFO results** (*measured*, 2026-12-02 21:03–22:24 UTC; rows `lab/asks-first/rows-1202-deep.jsonl` and
`rows-1202-a6.jsonl`, summaries beside them; medians of 9 rounds, ratio to P, bootstrap 95 % interval).

| cell | A ÷ P | A6 ÷ P |
| --- | --- | --- |
| DEEP103 J1: jump · fill | ×1.00 tie · **×1.062** [0.98–1.11] worse | ×1.02 tie · ×1.03 tie |
| DEEP103 J3: jump · fill | ×0.89 better · ×0.97 tie | **×1.066** [0.81–1.53] worse · ×0.97 tie |
| DEEP103 F: fill | ×0.97 tie | **×1.100** [1.00–1.21] worse |
| DEEP18 J1: jump · fill | ×0.645 better · **×1.071** [1.07–1.07] worse | ×0.628 better · **×1.120** [1.07–1.12] worse |
| DEEP18 J3: jump · fill | ×0.98 tie · **×1.057** [1.05–1.06] worse | ×0.97 tie · **×1.064** [1.06–1.07] worse |
| DEEP18 F: fill | ×1.00 tie | ×1.00 tie |
| CLEAN J1, J3: jump | (first timing: ×0.98, ×0.90) | **×1.097** [0.93–1.24], **×1.067** [0.89–1.15] worse |
| LTE X: fill | (first timing: tie) | **×1.080** [1.01–1.12] worse |

Every other cell ties or is better for A6, as the first timing found for A (LTE and LOSS jumps ×0.18–0.58, their fills
after a jump ×0.51–0.61). First picture ties everywhere. **By the rule, both fail: asks first stays out of the
2026-12-04 release**; the shared stream stays the product's shape there, and this branch is kept for next week's
queue. The firmest cost is DEEP18's fill after a jump, +6 to +12 % with intervals clear of 1 in both arms; the others
are at the tolerance's edge with wide intervals, and are counted all the same, as pre-registered. At DEEP18 both arms
send the same extra packets after a jump, 8 392 against P's 7 783 (J1) and 10 509 against 9 908 (J3), about 0.87 MB,
near two of the view's frames: *measured*, not explained. One reading (*theory*, untested): fill frames already
written to quinn are still sent after the ask, on their own streams, and then asked again by the client's re-ask;
the send window does not change that count. *Corrected 2026-12-10 (RANKED-DEEP-CAUSE): the first half holds and the
second does not; no frame is asked or sent twice. The stale frames are the opening fill's two written ahead that
the shared stream's credit would have held back, sent though the jump left them unwanted
([§Why ranked streams cost behind a deep queue](#why-ranked-streams-cost-behind-a-deep-queue-2026-12-10)); A6's
equal count is still unexplained.* DEEP103 voided 38 of 189 visits (the relay's 1 ms guard): this host's
relay is at its edge at 103 Mbit/s, and nothing past it is claimed. The F cell fills the view's window, about 7.5 MB
(5 190–5 230 packets), not the 23.2 MB series.

**Tests.** `link.rs`: every ask ranks above every fill frame. `server.rs`
`an_ask_finishes_ahead_of_the_fill_queued_before_it`: with the fill written and the server's datagrams dropped while
the ask comes, the asked frame finishes in the first half; asks at the fill's rank, or the ranks swapped, fail it.

## Why ranked streams cost behind a deep queue (2026-12-10)

*RANKED-DEEP-CAUSE: the cause of §Asks first's firm cost, DEEP18's fill after a jump ×1.06–1.12 with ~0.87 MB more
sent. Theory and rule written before any row (`claude/work-ledger:docs/queue/RANKED-DEEP-CAUSE.md`).*

**The cause: what the opening fill wrote before the jump is sent, wanted or not.** At a session's start the server
hands the opening fill's frames to quinn as fast as quinn takes them, before any ask (all within ~5 ms). A jump ends
the fill (`../WIRE.md` §An ask during a fill), but nothing takes back a frame already written: the server resets no
stream and the client stops none. So every frame written ahead of the jump crosses the link, though the jump moved
the view's window off it. *Corrected 2026-12-10 (RANKED-DEEP-CAUSE-FIX, finding B1 of
`claude/work-ledger:docs/queue/RANKED-DEEP-CAUSE-REVIEW.md`): that holds under Cubic, in P, AA, A and AW, where every
byte written crossed (delivered / written 1.019 in all 80 visits, *measured*), and not in general: under `bbr` (AB) the
same 16 frames are begun and only part of them crosses inside the visit (the readings below). Whether a frame written
ahead crosses depends on how much of it had already left quinn into the queue when the ask came, which Cubic's slow
start fills and BBR keeps short: *theory*, read by no counter here. Nothing here shows that a stream reset would remove
A's cost: under Cubic the stale bytes may already be in flight (not read). *Corrected again 2026-12-10 (RANKED-LEVERS): DEEP18's alone; on LTE and LOSS A and AW send less than P,
the stale frames staying below the asks' ranks until the visit ends (§The levers after a jump).* What bounds the writer is what differs
("written ahead" counts frames whose write began, logged before `write_all_chunks`, not bytes quinn accepted; the bound
column is *theory*: P's 14 frames are 6.45 MB, above a 6 MiB credit, so if the credit is 6 MiB frame 13 was begun, not
accepted):

```
             opening fill written ahead of the jump        bound
P  shared    frames 0-13   6.45 MB                         the one stream's flow-control credit (~6 MiB, Chromium)
A  ranked    frames 0-15   7.38 MB   (+0.93 MB, 2 frames)  the client's own run (its 16-frame window, F's 7.5 MB)
AW ranked    frames 0-8    4.13 MB                         quinn's send window held at cwnd + 2 frames
```

Ranked streams give each frame a stream of its own, so the shared stream's credit no longer holds the writer back,
and two more stale frames cross. Behind an 800 ms FIFO, Cubic's slow start already overflows the queue in every arm;
the extra bytes overflow it further, and their retransmissions add the rest.

**Readings** (*measured*, 2026-12-10 17:13–18:15 UTC; DEEP18, J1 and J3; P = `claude/eval-release` `d5def12b7`, AA = P
again, A = this branch, AB = A under `--congestion bbr`, AW = A under `--send-window-follows-cwnd`, each server built
with [`../../lab/ranked-deep-cause/log.patch`](../../lab/ranked-deep-cause/log.patch); 5 arms Williams-ordered, 10
rounds, 100 visits; rows `lab/ranked-deep-cause/rows-1210.jsonl`, `summary-1210.txt`; medians of 10, server
counters):

| J1 · J3 | written ahead | bytes on the wire | lost bytes | written twice | resets, STOP_SENDING |
| --- | ---: | ---: | ---: | ---: | ---: |
| P | 6.447 · 6.447 MB | 13.674 · 16.793 MB | 2.473 · 2.514 MB | 0 | 0 |
| A | 7.378 · 7.378 | 14.996 · 18.137 | 2.844 · 2.905 | 0 | 0 |
| AB | 7.378 · 7.378 | 8.179 · 11.913 | 0 · 0 | 0 | 0 |
| AW | 4.134 · 4.134 | 9.935 · 13.049 | 1.089 · 1.123 | 0 | 0 |

A sends 1.32 · 1.34 MB more than P, of which 0.95 · 0.95 MB delivered and 0.37 · 0.39 MB lost; the 0.93 MB written
ahead is **98 %** of the delivered extra in both cells, past the pre-registered 75 %: **(f) is the cause.** (In P and A
every byte written was delivered, delivered / written 1.019 in every visit, so this share is read where the stale frames
all crossed.)

**AB, what crossed** (*derived* from the same rows, delivered = `udp_tx_bytes` − `lost_bytes`, against the frame bytes
the log says were written; added 2026-12-10, RANKED-DEEP-CAUSE-FIX):

| AB | delivered / written, median [min–max] | written but not delivered, median [min–max] | frames ahead begun · crossed |
| --- | --- | --- | --- |
| J1 | 0.686 [0.649–0.964] | 3.75 MB [0.43–4.19] | 16 · about 8 |
| J3 | 0.797 [0.716–0.943] | 3.04 MB [0.86–4.24] | 16 · about 9 |

In all 20 AB visits part of what was written never crossed before the session ended; every fill completed, so the
missing bytes are taken as the stale frames' ("crossed" = the 7.38 MB ahead less the bytes not delivered, over 461 KB a
frame: 7.9 J1, 9.4 J3, *derived*). AB's 8.18 MB on the wire (J1) is less than AW's 9.93 MB, which began 7 frames fewer.

The candidates, each settled by a reading:

* **(a) frames sent twice**, the brief's lead (the ended run's frames re-asked and re-sent): **ruled out**, no frame
  index written twice in any of the 100 visits. The re-issued run never names a stale frame: the jump moved the
  window past them (J1 to 40–49, J3 to 16–31).
* **(b) bytes of reset streams**: none; quinn's `reset_stream` and `stop_sending` are 0 in every visit. The stale
  frames are not abandoned on the wire; that is (f).
* **(c) more, smaller packets**: **ruled out**, A's bytes a packet are 0.6 % *above* P's (1 447 against 1 439 J1).
* **(d) retransmissions**: **a consequence of (f), not a cause of its own**: lost bytes follow the bytes written
  ahead (P 6.45 MB ahead, 2.47 lost; A 7.38, 2.84; AW 4.13, 1.09), and with the writer held (AW) they fall below P's.
  *Corrected 2026-12-10 (RANKED-DEEP-CAUSE-FIX, m2): read against the rule's spirit, not its letter. The rule asked A's
  extra lost bytes to fall to P's level (within 10 %) in the arm that removes (f); AW's fall far below P's, because AW
  also begins 5 frames fewer than P.*
* **(e) a cost beyond the bytes**: not needed. The extra 1.32 MB at 18 Mbit/s is ~0.59 s (*derived*), more than
  12-02's +0.40 s. *Corrected 2026-12-10 (RANKED-DEEP-CAUSE-FIX, m3): **not read**, rather than not needed. Its reading
  was A − P's fill delay against the extra bytes' link time, and A's fill cost did not reproduce here (×0.998, ×1.032,
  intervals across 1), so the reading can neither rule (e) in nor out; the sum above is arithmetic, not that reading.*

**The levers** (fill after a jump, kept visits only, × P with a bootstrap 95 % interval):

| | J1 fill | J3 fill | J1 jump | J3 jump |
| --- | --- | --- | --- | --- |
| AA | ×0.977 [0.92–1.07] | ×0.968 [0.88–1.02] | ×0.985 | ×0.985 |
| A | ×0.998 [0.96–1.06] | ×1.032 [0.92–1.10] | ×0.584 | ×0.854 |
| AB, `bbr` | ×0.619 [0.59–0.65] | ×0.704 [0.64–0.78] | ×0.214 | ×0.330 |
| AW, send window at cwnd | ×0.776 [0.74–0.82] | ×0.838 [0.75–1.02] | ×0.516 | ×0.557 |

* **AW removes the cause**: 9 frames written ahead, not 16, 3.24 MB fewer than A; fill not worse than P (better).
* **AB does not remove it** (16 frames ahead, as A) **but removes its cost**: BBR keeps the FIFO from overflowing, so
  nothing is lost and the stale frames cost only their own link time; fill and jump the best of all arms. How much of
  that is BBR's against Cubic's in any deep FIFO, ranked or shared, is not read: no P under `bbr` was run.
  *Corrected 2026-12-10 (RANKED-DEEP-CAUSE-FIX, B1): AB begins the same 16 frames as A, but they do not cost "their own
  link time": about 8 (J1) and 9 (J3) frames' bytes of them crossed (§AB, what crossed); the rest were not sent inside
  the fill, the asked frames overtaking them and the visit ending first. AB's gain is that the stale frames mostly
  stay out of the fill, not that they cross cheaply.*
* The fill cost itself did not reproduce firmly here: A ×0.998 and ×1.032 with intervals across 1, while AA/P spans
  0.88–1.07. The bytes are exact to the frame in every visit; the timing is at this container's noise.
  *Corrected 2026-12-10 (RANKED-LEVERS): reproduced firmly there, A / P ×1.074 [1.062–1.094] (J1), ×1.081
  [1.057–1.094] (J3), 5 rounds, no visit of A or P voided (§The levers after a jump).*

**§1's earlier gaps do not share it** (*theory*, no reading): the misplaced `await` was a serial wait on `finish()`;
equal-priority sharing (P ×0.75–0.90 of S) and the Q level were measured with `--mode saturate`, no jump, so no
frame was ever stale; retransmit deferral was a loss mechanism, gone with ranks. None writes frames the client has
stopped wanting.

**Not explained**: why 12-02's A6 (a 6 MiB send window) sent the same extra as A. A fixed 6 MiB window should hold
the writer near P's 14 frames; untested here (no A6 arm, no log in 12-02).

**Fixtures and limits.** `dbts_b1-q8-g8` (23.2 MB) with `dbts_b1` (107.4 MB), one DBT volume, 50 frames of ~460 KB,
no ultrasound clip; DEEP18 only (18 Mbit/s, 23 ms one way, an 800 ms FIFO, no random loss), not DEEP103; one 4-vCPU
cloud container, headless Chromium, software decode; the rig's userspace relay. The relay's guard voided 42 of the
100 visits (p99 lateness 1.1–9 ms against 12-02's none at DEEP18); bytes are read from every visit, timings from
the 58 kept, as decided before the later rounds (*corrected 2026-12-10, RANKED-DEEP-CAUSE-FIX, m3*: decided after
round 0, which voided 7 of 10; it touches timings only and leaves the bytes untouched). No phone, no real link, no Firefox or Safari.

## The levers after a jump, on the five relay forms (2026-12-10)

*RANKED-LEVERS: §Why ranked streams cost's proposal tested on every form, P under `bbr` added. Theory, predictions and
rule written before any row (`claude/work-ledger:docs/queue/RANKED-LEVERS.md` §Theory); rows
`../../lab/ranked-deep-cause/rows-levers-1210.jsonl`, read by `../../lab/ranked-deep-cause/levers.py` into
`levers-1210.txt`.*

**Two queues decide a jump's wait** (*theory*, consistent with every reading below). The server's own send buffer:
quinn takes what the writer begins until its send window (default `8 * STREAM_RWND`, 10 MB, *derived* from quinn-proto
0.11.18's `TransportConfig::default`) or the client's credit stops it. The router's queue: Cubic grows its window until
the queue overflows; BBR paces to the bottleneck rate and keeps it short (quinn-proto: "Aims for reduced buffer bloat
and improved performance over high bandwidth-delay product networks", marked "Experimental! Use at your own risk.").
**Ranks let the jump's frames skip the first queue; `bbr` shortens the second; W shortens the first.** With one
shared stream (P) the jump's frames wait behind everything already written to it, so shortening the router's queue
alone does little: **PB / P on DEEP18 fill ×0.978 and ×0.989 (tie), while AB / A is ×0.593 and ×0.658** (*measured*).
The prediction written before the rows, PB / P near AB / A, is refuted: the two levers pay together, not apart.

Each lever from its own pair, ratio of medians and verdict by the rule (fill after the jump / the jump; K is the
window's own case, `?window=v0`, a jump to the last frame while the keep part runs, its fill timed from the jump):

| form | cell | ranks A/P | `bbr` on P, PB/P | `bbr` on A, AB/A | W, AW/A | W under `bbr`, AWB/AB | AB/P |
| --- | --- | --- | --- | --- | --- | --- | --- |
| LTE | J1 | 0.65 / 0.56 helps | 0.77 helps / tie | tie / tie | tie / tie | tie? / tie? | 0.63 / 0.69 helps |
| LTE | J3 | tie / 0.57 helps | tie / tie | 0.78? / tie? | tie / tie | tie? / tie? | 0.50? / 0.73? helps |
| LTE | K | 0.69 / 0.34 helps | 0.28 / 0.37 helps | 0.37 / 0.64 helps | tie / tie | tie / tie | 0.26 / 0.22 helps |
| LOSS | J1 | 0.45 / 0.15 helps | 0.29 / 0.26 helps | 0.42 helps / tie | tie / **1.23 costs** | tie / tie | 0.19 / 0.09 helps |
| LOSS | J3 | tie / 0.26 helps | 0.28 / 0.26 helps | 0.34 / 0.45 helps | tie / tie | tie? / tie? | 0.24 / 0.12 helps |
| LOSS | K | 0.51 / 0.22 helps | 0.25 / 0.31 helps | 0.31 / 0.52 helps | **1.27 / 2.06 costs** | tie / **1.68 costs** | 0.16 / 0.12 helps |
| DEEP18 | J1 | **1.074 costs** / 0.64 helps | tie / 0.78 helps | 0.59 / 0.35 helps | 0.76 / 0.85 helps | **1.075 / 1.37 costs** | 0.64 / 0.22 helps |
| DEEP18 | J3 | **1.081 costs** / tie | tie / 0.90 helps | 0.66 / 0.39 helps | 0.79 / 0.64 helps | **1.052 / 1.18 costs** | 0.71 / 0.38 helps |
| DEEP18 | K | tie / tie | **1.060 costs** / 0.87 helps | 0.67 / 0.27 helps | tie / tie | **1.099 / 1.30 costs** | 0.65 / 0.28 helps |
| CLEAN, DEEP103 | all | tie | tie | tie but one (CLEAN J3 jump 0.91?) | tie but one (DEEP103 K jump 0.87) | tie but one (CLEAN K jump **1.16 costs**) | tie |

(`?`: fewer than 4 kept visits in an arm, provisional. Intervals and the bytes in `levers-1210.txt`.)

* **The rule that follows the link** (against P, fill and jump, 30 readings an arm): **AB, ranked streams under `bbr`,
  costs nowhere and helps in 18** (4 of its readings provisional); AW costs nowhere, helps in 14; AWB helps in 18 but
  costs once; A costs twice (DEEP18's fill, §Asks first's cost, now firm: ×1.074 [1.062–1.094], ×1.081 [1.057–1.094]);
  PB costs once (DEEP18 K's fill).
* **W, the send window held at the congestion window, is not the rule that follows the link**: it helps A only behind
  the 800 ms FIFO (DEEP18 J1, J3), costs under bursty loss (LOSS K ×1.27 fill, ×2.06 jump; LOSS J1 jump ×1.23: each
  loss shrinks cwnd and with it what the writer may begin, *theory*), and costs on top of `bbr` in all three DEEP18
  cells (predicted a tie: refuted; why is unread, a held writer starving BBR's bandwidth probe is a *theory*).
* **Bytes**: `bbr` loses nothing behind the deep FIFOs and sheds most stale frames (AB DEEP18 J1 7.72 MB on the wire
  against P's 13.69), but **overflows the shallow lossy queue**: LOSS J3 AB 25.9 MB sent, 11.1 MB lost (P 14.4, 0.16);
  LOSS K PB 6.3 MB lost (*measured*, medians). What that costs other flows on a shared link is not read. On LTE and LOSS,
  under Cubic, the ranked arms A and AW send less than P in every cell (LOSS J1 A 5.64 MB, P 11.31): P's stale frames on
  its one stream must cross before the jump's, A's stay below the asks' ranks and the visit ends first; so §Why ranked streams cost's "under Cubic every
  byte written crossed" is DEEP18's alone. Bytes count to the session's end, which comes when the jump's fill is held:
  what a longer session sends later is not read.
* **A failure only ranked streams show**: 7 visits failed "frame N of its group did not decode", all on LTE or LOSS
  (random loss) and all in ranked arms (A 1, AB 2, AWB 4 of the 120 ranked visits there; P, AA, PB 0 of 90). Left out
  of the medians; the cause is not read here. *Added 2026-12-11 (DECODE-FAIL-RANKED): read, a client bug that one stream
  never meets; §Decode failures under ranked streams.*
* **Where the container saturates**: CLEAN (90 Mbit/s) and DEEP103 (103 Mbit/s) give the same fills within noise
  (J1 3.2–4.0 s for 12–13 MB, about 30 Mbit/s, *derived*) and every lever ties there: the client (software decode, three
  CPUs) bounds them, not the link. Nothing is claimed for fast links.
* **A stream reset** of frames that left the want: not built. Theory gives it a chance under Cubic behind a deep FIFO
  (the stale frames rank lowest, so most are still in quinn at the ask), but the server learns the want only as
  `StreamFrames` ranges and `RequestFrame`s, so which streams to reset is a design of its own.

**Fixtures and limits.** `dbts_b1-q8-g8` (23.2 MB, 50 frames in groups of 8; a memory window of 15 frames, held as two groups, 16 frames) with
`dbts_b1`, one DBT volume; the rig's userspace relay on five forms (`run.mjs` FORMS); one 4-vCPU cloud container,
headless Chromium, software decode; 5 rounds, Williams order, 525 visits, 31 voided by the relay's guard (timings from
the kept, bytes from all), 7 failed (above). The rig now leaves the page before closing the browser, so a session ends at
once and not at the idle timeout (every arm alike; its counters no longer carry the idle tail's probes). No phone, no
real link, no radio, no hardware decode, not the lab host.

## Frame size and ranked streams (2026-12-11)

*FRAME-SIZE-SCALE: does a stream a frame with priority fit large frames as well as small? Theory, setup checks and rule
written before any row (`claude/work-ledger:docs/queue/FRAME-SIZE-SCALE.md` §Theory); rows
`../../lab/frame-size-scale/rows-1211.jsonl`, read by `../../lab/frame-size-scale/scale.py` into `scale-1211.txt`. The
arm is RANKED-LEVERS' candidate AB (ranked streams under `bbr`), adopted by no one yet; P the release, AA P again.*

**What is counted in frames** (*read* in the code; what large frames do to it *derived*):

| quantity | in frames | as frames grow | a byte or time form |
| --- | --- | --- | --- |
| the memory window (`controller.js` `memoryWindow`, `nearestGroups`; the store's `max(budget, 2g)`) | 256 MiB of decoded frames, at least two groups | the two-group floor overrides the budget: `dbts_b_max` (27.3 MB a decoded frame) holds 16 frames, 436 MB | the floor in bytes (smaller groups, or one) |
| the ask depth (`downloader.js` `askDepth: 4`) | 4 frames asked above the fill | 4 × 7 KB is under a round trip's bytes on any path; 4 × 600 KB is several | asks until one cwnd of bytes, at least one frame |
| W's margin (lab, `lab_levers.rs`) | cwnd + 2 largest frames | ~1.2 MB over cwnd: no hold on a slow path | cwnd + rate × one RTT |
| what the writer begins before a jump | P: ~6.5 MB (the stream's credit, bytes); AB: the want (16 frames here) up to the 10 MB send window (bytes) | measured: P 64, 14, 11 frames; AB 64, 16, 16 | already bytes |
| the keep part's horizon (`serveKeep`; *removed 2026-12-31* with *wider* and *whole series*, [`../client/evidence/keep-ahead-depth.md`](../client/evidence/keep-ahead-depth.md)) | goodput × 10 s / frame bytes | already time | — |

**Readings** (*measured*, 2026-12-11 00:15–01:15 UTC; 3 fixtures × 2 forms × J1, J3 × P, AA, AB, Williams order, 5 rounds,
180 visits; AB / P, ratio of medians, bootstrap 95 %, the rule of RANKED-LEVERS):

| fixture (view frame) | LOSS fill / jump | LONG fill / jump |
| --- | --- | --- |
| `usb_cine-q8-g8` (7 KB) J1 · J3 | 0.44 / 0.002 · 0.43 / 0.03 helps | tie (1.10 [0.75–1.13]) / 0.74 helps · 0.86 / 0.003 helps |
| `dbts_b1-q8-g8` (460 KB) J1 · J3 | 0.19 / 0.08 · 0.29 / 0.15 helps | 0.32 / 0.12? · 0.20 / 0.16? helps, **5 of 10 AB visits failed** |
| `dbts_b_max-q8-g8` (615 KB) J1 · J3 | 0.25 / 0.18 · 0.24 / 0.11 helps | 0.22 / 0.18 · 0.19 / 0.16 helps |

LOSS is `run.mjs`'s (20 Mbit/s, 20 ms one way, 200 packets, Gilbert-Elliott 1 %); **LONG** is new (50 Mbit/s, 150 ms
one way, a 300 ms queue, 0.1 % random loss). `?`: under 4 kept visits.

* **AB costs in none of 24 readings and helps in 23**; by the timings it fits large frames as small ones. **But on
  `dbts_b1` over LONG, 5 of its 10 visits failed** "frame 2 of its group did not decode" (J1 2, J3 3), against 0 of the
  50 other AB visits and 0 of the 120 of the release: the ranked-only failure RANKED-LEVERS saw (7 of 120, on LTE and
  LOSS) is here at half the visits of one cell. It does not follow frame size (`dbts_b_max` 0 of 10); its cause is
  unread. *Added 2026-12-11 (DECODE-FAIL-RANKED): read and fixed in the client; §Decode failures under ranked streams.* A failed view is worse than any delay, so this, not the timings, is what holds AB back.
* **The gain does not grow with frame size**, against the prediction (§Theory items 1, 2): AB / P on the jump is
  ×0.08–0.16 on `dbts_b1` and ×0.11–0.18 on `dbts_b_max`; the release's jump waits 6.8–14.3 s on both, behind the 6.5 MB
  its one stream holds, whatever the frame. On the US clip the jump is a different event: under AB the whole 0.47 MB
  clip is across before the jump (no ask written in 3 of 4 cells, the jump 1–2 ms); under P it is still crossing.
* **Most of the gain is the controller here, not the frame's stream** (*derived*, no PB arm run): the release's cwnd at
  the first ask stays at 44 KB on LOSS and 331 KB on LONG (about 8 Mbit/s on both, against 20 and 50) with almost no
  loss on LONG (0.02 MB), while AB's is 340–770 KB and 1.3–2.6 MB. RANKED-LEVERS' PB / P on LOSS (fill ×0.25–0.29) is of
  the same size as AB / P here. The US fill's gain (×0.43 LOSS), predicted a tie, is likely that: one 0.47 MB clip at
  P's ~8 Mbit/s.
  *Corrected 2026-12-11 (FRAME-SIZE-SCALE-FIX, finding B1 of
  `claude/work-ledger:docs/queue/FRAME-SIZE-SCALE-REVIEW.md`): the release's window is neither held nor capped. 44 KB and
  331 KB are one reading at the first ask, about 300 ms after frame 0, an early slow-start point (329–331 KB in nearly
  every LONG visit). At the session's end the release's cwnd is 112 KB (`dbts_b1`) and 87 KB (`dbts_b_max`) on LONG, about
  3.0 and 2.3 Mbit/s at 302 ms, after 11.5 and 15.5 congestion events a visit, and 37 and 23 KB on DBT LOSS after 52.5
  and 75 (medians, *measured*: `claude/work-ledger:docs/queue/FRAME-SIZE-SCALE-REVIEW/path-end.txt`); over the visit it
  sends 2.5–3.0 Mbit/s on LONG and 4.3–4.5 on LOSS (bytes sent / (ask + fill), *derived*). LONG's 0.02 MB lost is still
  11–15 losses a visit. The mechanism is Cubic backing off at each random loss and regaining its window slowly over a
  long round trip, which BBR does not do (*theory*, consistent with the event counts). The controller's share of AB's gain
  is *measured* on LOSS only, through RANKED-LEVERS' PB / P (fill ×0.25–0.29, `dbts_b1`, another run); on LONG no PB arm
  ran, so there it is *theory*.*
* **Frames in flight** (cwnd at the first ask / mean frame, read from the server): the release US 2.7 · 8.5, `dbts_b1`
  0.10 · 0.72, `dbts_b_max` 0.07 · 0.54 (LOSS · LONG); AB `dbts_b1` 0.9 · 2.9, `dbts_b_max` 0.6–1.3 · 4.1. The order
  holds (US > `dbts_b1` > `dbts_b_max`, LONG > LOSS), and "above and below one" holds for AB's DBT cells only: the
  release never reaches one DBT frame in flight on either form, because its cwnd never reaches the path's BDP
  (~1.9 MB on LONG, *derived*). *Noted 2026-12-11 (FRAME-SIZE-SCALE-FIX, n1): the divisor is the mean frame written
  (`scale.py` `frame_bytes`, frames sent twice included), where §Theory said the median frame; immaterial for these
  near-uniform frames.*
* **Setup checks**: round trips read 42–44 ms (LOSS) and 301–315 ms (LONG) ✓; written ahead P 6.45 · 6.64 MB (14, 11
  frames), AB the want, 16 frames, 7.38 · 9.71 MB ✓; the check "AB's lost bytes near zero on LONG" **failed**: AB loses
  0.7–3.1 MB on LONG (P 0.02) and 11–15 MB in three of four DBT LOSS cells (P 0.1–0.2), the arm shown as `bbr` by its
  cwnd instead. BBR's loss into a shallow queue (RANKED-LEVERS-REVIEW M2) holds on every fixture with large frames.
  *Corrected 2026-12-11 (FRAME-SIZE-SCALE-FIX, m3): the cwnd check was chosen after the rows. The arm is `bbr` by what
  launched it (`../../lab/ranked-deep-cause/run.mjs` `ARGS.afbbr`, `--congestion bbr`), and the failed check's premise,
  that `bbr` loses nothing behind a deep queue (DEEP18), is refuted under LONG's 0.1 % random loss; the arm is not in
  question.*
* **Bytes** are each visit's first session's (`run.mjs` reads one): a session the client left after a stall shows in
  the servers' logs in 8 of 120 release visits and 2 of 60 AB visits (`../../lab/frame-size-scale/sessions.py`, by
  time, so approximate); those visits undercount.

**Fixtures and limits.** `usb_cine-q8-g8` (breast US cine, 64 × 512×512, 8-bit, 0.47 MB), `dbts_b1-q8-g8` (50 ×
2560×3328, 10-bit, 23.2 MB), `dbts_b_max-q8-g8` (53 × 3328×4096, 10-bit, 32.8 MB), each with its exact series; the
largest fixture's view frames are only 1.3× `dbts_b1`'s; the product's largest frames are the exact ones (3.9 MB a
frame for `dbts_b_max`), which no cell here asks. The rig's userspace relay; one 4-vCPU cloud container, headless
Chromium, software decode (LONG's 50 Mbit/s partly bound by it); 5 rounds, the round-3 `dbts_b_max` block run again
after a container restart; no PB arm, no K cell (the US clip fits its window). No phone, no real link, not the lab host.
*Added 2026-12-11 (FRAME-SIZE-SCALE-FIX, n2): the "Williams order" over 5 rounds uses 5 of the 6 orders of three arms
(`AA, P, AB` never), so the arms' positions are not balanced (AB first twice, last twice).*

## Decode failures under ranked streams (2026-12-11)

*DECODE-FAIL-RANKED: the cause of "frame N of its group did not decode", seen only with ranked streams. Theory and its
six candidates written before the rows: `claude/work-ledger:docs/queue/DECODE-FAIL-RANKED.md` §Theory.*

**The rows** (*read*): 14 failed visits in three rows, every one on a ranked arm and in a jump cell (J1, J3):
RANKED-LEVERS 7 (A 1, AB 2, AWB 4; LTE 6, LOSS 1), FRAME-SIZE-SCALE 5 (AB, `dbts_b1` over LONG), HOST-ASK-QUEUE-L 2
(R, the lab host under `lte-40`); 0 on P, AA and PB in the same rows. In each of the 12 relay visits the frame N named
is a frame of the opening fill (0-15) that the server wrote before the jump's first ask (its `written` list); the
host's two carry no server list. Every one is the first failure of its visit, so none follows a named failure.

**The cause** (*read* in the code, *reproduced* in `client/transport/downloader.test.mjs`
`aFrameOvertakenWhenTheRunEndsStillDecodes`). The message has one source, `pump()`: a queued frame whose predecessor has
no record and is no decoder's next. A jump's ask ends the running fill; when the ask's frame lands, `forgetEnded()`
deleted every record of the ended run still on the wire. On one stream (P) the fill's frames land in order, so no frame
after a wire frame is ever in hand. With ranked streams each fill frame has its own stream; a lost packet holds only
its stream, so frame N + 1 can be whole while frame N waits for its retransmit, and the ask's stream outranks both.
Frame N's record was forgotten, frame N + 1 failed, and frame N, still delivered, was dropped as a late frame. Loss and
a long path put more frames in flight and more retransmits behind the ask (*theory*; it fits the counts above).

**The fix** (`claude/decode-fail-ranked`): `forgetEnded()` keeps an ended frame's record while a later frame of its
group is in hand (`waitedOn`). It lands: `Media::send` (`server/src/transport/link.rs`) writes a fill's frames in index
order, each whole before the next stream opens, and finishes every stream it wrote, never resetting one (*read*).
~~A session lost on the way fails the wire records as lost, as for any owed frame.~~ *Corrected 2026-12-11
(DECODE-FAIL-RANKED-REVIEW B1, DECODE-FAIL-RANKED-FIX)*: that held only once the re-dials ran out. A session resumed or
recycled re-asks only owed asks, and the kept record was a fill frame, neither owed nor wanted, so its group was neither
shown nor failed and held its decoder. The kept record is now owed as an ask: a resumed or recycled session asks it
again, the stall watch counts it, and ~~re-dials that run out fail it as lost~~ it is dialled for until it comes
(*changed 2026-12-26*, [`ARCHITECTURE.md`](../ARCHITECTURE.md) §Re-dial and re-issue). The price (*theory*, not measured): while
it is on the wire it counts against the ask depth and defers the next run, for the time one frame already written takes
to land. Tests: `aFrameKeptForItsSuccessorIsAskedAfterAResume` (the review's probe; one and three decoders),
`anEndedFrameNothingWaitsOnIsAskedAgain` (the forgetting branch). Nothing changes on one stream: there no later frame is
in hand. The test fails on three mutants (the check removed; only a frame being decoded counted; the next
frame skipped) and its in-order control passes either way.

**The intervention on the relay** (*measured*, `../../lab/decode-fail-ranked/`: `run.sh`, `rows-on.jsonl`,
`rows-off.jsonl`): arm AB (ranked streams, `bbr`; A = `83d56fb8c` with `log.patch`) on `dbts_b1-q8-g8` over LONG, J1
and J3, 15 rounds, the client before the fix (`f4590fb47`, cause on) and after it (cause off) alternating first each
round. Cause on: **5 of 30 visits failed**, each "frame 2 of its group did not decode", frame 2 written before the jump's
first ask; cause off: **0 of 30** (one-sided Fisher p 0.026). The kept visits' medians differ by 2 % or less (J1 jump 1000
against 1012 ms, J3 1562 against 1549 ms), read, not a timing verdict. Fixtures and limits: one DBT volume, one form, one
arm; the rig's userspace relay, one 4-vCPU cloud container, headless Chromium, software decode; no phone, no real link,
not the lab host. The rate here (1 in 6) is below FRAME-SIZE-SCALE's 5 of 10 in the same cell, another container.

## Adopted: ranked streams under BBR (2026-12-11)

*RANKED-ADOPT, `claude/ranked-adopt` from `claude/release-v0`: the brief is `claude/work-ledger:docs/queue-2026-12-09.md`,
the check's rule in `claude/work-ledger:docs/queue/RANKED-ADOPT.md`, written before its rows.*

**What the release now does.** Every frame on a uni stream of its own, every ask ranked above the fill (§Asks first,
`claude/release-asks-first` merged whole: `--stream-mode` and the lab's `--ask-stream-priority` are gone); `bbr` the
default `--congestion` (`server/src/transport/tuning.rs`), `cubic-restart` kept as a flag; the downloader keeps a frame its
successor waits on and owes it as an ask (§Decode failures). The send window held at the congestion window
(`--send-window-follows-cwnd`) stays a lab lever: its rows do not favour it (§The levers after a jump, W).
With `bbr` the first round trip may carry quinn's BBR initial window, 240 000 bytes (`BbrConfig::default`, 200 x 1 200;
`../transport/transport-conclusions.md` §1), where `cubic-restart` started at 12 000: every arm under `bbr` measured so far
carried it.

**Why, the chain.** §Asks first: ranked streams cut LTE and LOSS jumps to 0.15-0.57 of the shared stream's, but cost
DEEP18's fill after a jump +6 to +12 %. §Why ranked streams cost: what the opening fill wrote ahead crosses the link
anyway. §The levers after a jump: under `bbr` the pair costs in none of 30 readings on the five relay forms and helps in
18 (RANKED-LEVERS, re-derived by its review). §Decode failures: the ranked-only failures were the client's, fixed and
re-measured, 13 of 30 failed visits before the fix, 0 of 30 after (DECODE-FAIL-RANKED-FIX-REVIEW).

**What the adoption pays** (*measured* on the relay, from the rows above, not new):

* `bbr` overflows a shallow lossy queue: on LOSS 14 of 30 `bbr` visits lost 4.2 to 17.4 MB, the shared stream under
  `cubic-restart` 0.1 to 0.7 MB in all 15 (RANKED-LEVERS-REVIEW M2). The bytes are the link's, not the reader's time.
* quinn-proto 0.11.18 `src/congestion/bbr/mod.rs`: "Experimental! Use at your own risk." (verbatim).
* What `cubic-restart` was chosen for is not re-measured under `bbr`: the fill after a dropped blink (−4.6 to −6.6 s against
  Cubic, `../transport/transport-conclusions.md` §3 *After a blink*), and the +2 to +13 % `bbr` cost on some clean and jitter
  cells (§1 *Through the whole product, on a lossy link*). Neither cell is in the relay's five forms.

**The check against the release** (*measured*, 2026-12-11 05:23-06:00 UTC, the rule committed before the rows;
`../../lab/ranked-adopt/`: `build-rig.sh`, `rows.jsonl`, `verdict.txt` from `../../lab/ranked-deep-cause/levers.py`,
`check.txt` from `check.py`). Arms: **P** the release's server (`62a084283`: shared stream, `cubic-restart`), **AA** P
again, **A** this branch's server with no flag; both with `log.patch`, one client tree (this branch's). The five relay
forms, cells J1, J3, K and X, 5 Williams rounds, 300 visits, 4 void. The firm differences read first: P's banner
`stream_mode=shared`, `congestion=cubic-restart`, A's `congestion=bbr` and no mode; on DEEP18 P lost 2.5 MB a visit
in ~1 100 congestion events, A none (median). **The rule passes**: A costs in none of 30 readings and helps in 18 (LTE,
LOSS, DEEP18; jump ×0.08-0.48, fill ×0.16-0.70); CLEAN and DEEP103 tie, as predicted; **0 of 300 visits failed** (P, AA
and A 0 of 100 each); the exact frame on request painted in 25 of 25 X visits of A. Read beside the rule, not in it:
X on CLEAN ×1.19 [0.91-1.37], a tie by the floor but 3 of A's 5 above every P visit (401-458 against 321-350 ms), and
LOSS K, where A sent 28.8 MB and lost 13.6 MB against P's 14.4 and 0.16 (median), as RANKED-LEVERS-REVIEW M2 found.
Fixtures and limits: `dbts_b1-q8-g8` with `dbts_b1` (one DBT volume, 50 frames); the rig's userspace relay, five forms;
one 4-vCPU cloud container, headless Chromium, software decode (it binds CLEAN and DEEP103); n = 5 a cell; no phone, no
real link, not the lab host, no blink and no jitter cell.

## Context

The textbook argument is that one stream holds every later frame behind one lost packet, and one
stream per frame confines a loss to its own frame. It was pre-registered as H4, and it lost.

**The validity condition, before any number.** The variants are byte-identical when one frame is in
flight: at depth 1 all three send one frame on one stream. A cell measures stream shape only where
`D_min > 1` ([`client-window-depth.md`](client-window-depth.md)) — 32 KB to 250 KB on a
10 Mbit link. **Nothing here transfers to mammography and tomosynthesis sizes**, where `Tf ≫ RTT`
puts `D_min` at 1. And the family's value is exactly zero on a lossless link, so a lossless run
says nothing for or against independent delivery.

## 1 · Why per-frame lost, and why it no longer does

**A misplaced `await` first.** Per-frame streams read a flat 7.00 Mbps at `D` = 1–8 against 8.50
shared, because `wtransport`'s `finish()` waits for the peer's ack (~272 ms) and was awaited on the
serial loop ([`frame-framing-and-loop-shape.md`](frame-framing-and-loop-shape.md) §1). With
it moved into a `JoinSet`, per-frame at 250 KB, `D` = 4, 10 Mbit / 60 ms reads **8.0 Mbps** (X1,
2026-08-28), clear of the old `Tf/(Tf+RTT)` ceiling.

**Then fair sharing.** With `D` equal-priority streams open, QUIC shares the link across all of them
and every frame finishes late; one ordered stream sends frame 1 whole, then frame 2, so the frame
the reader waits for lands first. For ordered demand that ordering is alignment, not a defect. The
cloud rig measured it lossless (2026-08-29, 432 rows, 5 s dwell, 3 repeats, `--mode saturate`),
three variants — **S** shared, **P** per-frame FIFO, **Q** per-frame with ask-order priority:

| `frames_32k` | S | P | Q |
| --- | ---: | ---: | ---: |
| 60 ms, `D` = 12 | **7.920** Mbps | 7.032 | **7.920** |
| 150 ms, `D` = 12 | **7.408** | 6.350 | **7.374** |
| 150 ms, `D` = 8 | 6.520 | 5.052 | 5.991 |

P trails S by 10–25 % across the grid; Q ties S and never beats it. At `D` = 1 the variants agree
(250 KB spread 0.133 Mbps, 32 KB 0.034), and divergence starts at `D` = 2, the first depth with two
streams to share — the predicted onset. It accounts for X2's lossless 18 % gap at 150 ms, and is
consistent with X2's `D_min` of 8 for per-frame against 2 for shared (Q's own `D_min` was not
reported). Two anomalies are recorded, not explained: Q at 32 KB / 150 ms / `D` = 16 reads 5.701
against 7.374 at `D` = 12, and S at 250 KB / 60 ms falls 7.200 → 3.867 → 2.933 from `D` = 8 to 16,
where a shared stream should hold flat past saturation.

**Then retransmit deferral — why FIFO per-frame loses under loss.** quinn's `retransmit()` re-queues
a lost stream with `push_pending`, behind every stream already queued. One stream sends its
recovery ahead of its own newer data; per-frame FIFO sends it behind the other frames' whole
backlogs. The penalty is absolute (a wait behind `D − 1` frames), and it reproduced across rigs:

| p95 | shared | per-frame, FIFO | ratio |
| --- | ---: | ---: | ---: |
| netsim, 64 KB | 182.2 ms | 637.1 ms | 3.5× |
| netsim, 250 KB | 372.7 ms | 3 159.5 ms | 8.5× |
| real path, 64 KB | — | — | not a result: realisation noise 4.32× |
| **real path, 250 KB** | **594.7 ms** | **3 426.2 ms** | **5.76×**, 3/3 |

The absolute penalty is 2 787 ms on netsim and 2 832 ms on the real path, **1.6 % apart**. The
real-path cell was pre-registered as the decider — flip the default if `shared` separates with
the stranding gate passing — and it did (10.8–29.0 MB stranded, zero censoring). **That set the
default, 2026-09-11.** Until then the binary defaulted to per-frame. `send_fairness(true)` was
worse than FIFO in every cell tried, a scheduling penalty rather than a head-of-line one; it is
gone from the product.

**Ask-order priority removes the deferral**: a retransmit of an earlier frame now outranks newer
frames' data. `ask_priority(seq) = −seq` gives every frame its own level. quinn warns that many
levels per connection may cost performance; that concerns streams *concurrently pending*, which is
only `D` of them, so it stands. It is also the rule
[`reject-server-ordering.md`](reject-server-ordering.md) settled — the client's ask order is
the priority — expressed at the transport. Before the campaign below it had been measured only at
32 KB, inside noise at the decision cell (pooled CI [−7.3, +26.3] % at 0.5 % loss; the one tight
cell +1.5 %, CI [+0.6, +5.1]).

## 2 · The three-variant campaign, native, 2026-09-15

`shared`, `pool:2` (frames dealt round-robin over two long-lived streams, each ranked by the frame
last dealt to it) and `per-frame` with priority. 250 KB, depth 2, 10 Mbit / 60 ms under netns
netem, six repeats, variants interleaved with the order reversed every repeat, one warm-up pass per variant
discarded; the bursty cell (Gilbert–Elliott, `p 0.07 % r 14 %`: 0.5 % mean, bursts of ~7 packets)
re-run at eighteen. p95 over **every step, zeros included**, so each variant brings the same samples
(486 per six repeats); against `shared` in the same cell:

| cell | `per-frame` | `pool:2` |
| --- | --- | --- |
| no loss | +0.1 % | **+74.9 %** |
| 0.5 % iid | −7.0 %, CI [−23.8, +2.9] | **+69.2 %**, CI [+34.1, +85.1] |
| bursty, 18 repeats | −21.7 %, CI [−45.2, +79.8] | **+88.1 %**, CI [+73.9, +294.3] |

**`per-frame` and `shared` are indistinguishable at every loss level tested.** No interval excludes
zero, and in the bursty cell the two per-run p95 distributions overlay: ten quiet runs at 64–65 ms
each, eight a burst reached, **median of per-run p95 65 ms for both**. Two defensible estimators
reading a dead heat and −21.7 % is not a finding.

**`pool:2` is decisively worse, on four independent signals.** It costs ~75 % of tail with no loss
at all — two equal frames interleave where one stream would finish the first early — so it is the
variant's own cost, not a loss effect. It strands 24–29 frames of 49 in every repeat against 2–13. In
the bursty cell its mean wait is 197–217 ms against 27–49, and it sat at exactly 483 ms in fifteen
runs and **collapsed to 26 s in two of eighteen**.

**Throughput separates nothing.** Six 10 s saturation probes per variant per loss level: 4.30 / 4.10 /
4.30 frames/s (`shared` / `pool:2` / `per-frame`) at 0 %, 4.30 / 4.00 / 4.35 at 0.5 %, 2.65 / 1.95 /
2.05 at 2 %. At 2 % each variant's probes span ~3× and the ranges overlap almost entirely.

**Bursts cost more than the variants do.** From the same baselines, bursty loss at 0.5 % mean degrades
`shared`'s tail by 38 % (18 repeats; 46 % at six) where scattered loss of the same mean costs 9 %,
and neither stream variant changes that. That points at the congestion controller
([`transport/transport-conclusions.md`](../transport/transport-conclusions.md) §1), not at the streams.

## HOL1 — in Chromium, through the relay (2026-09-25)

Queue row 78 of the closed [`../cloud-queue.md`](../cloud-queue.md) (cq 78; not the AV1 queue's row 78, HTJ2KMT). The same question asked of a browser, for a client deciding whether to move from
one shared stream to K persistent ones — so the pool at `k` = 2, 4, 8 is the variant that matters. `lab/stream-shape/` ([README](../../lab/stream-shape/README.md)); rows in history at
`d184333`.

**The rig.** 20 Mbit, 40 ms each way, a 200-packet queue (`lab/scripts/link_impair.py`), Cubic,
128 KB frames, the raw TS client in headless Chromium. Per run: a fresh release server and relay, a
fill of 40 frames, then 30 asks with the variant's `D_min` outstanding. Variants `shared`, `per-frame`,
`pool:2`, `pool:4`, `pool:8`, rotated every round, 7 rounds. Cells 0 %, 1 %, 3 % iid, and
Gilbert–Elliott at the relay's default (0.5 % mean, bursts of ~7 packets). The pool's priority is
exact only while a stream holds one unsent frame: a stream still sending frame `n` takes frame
`n + k`'s rank when it is dealt.

**The rule, pushed before the first run:**

1. `D_min` per variant from a lossless sweep of depths 1–6: the smallest within 95 % of the variant's best.
2. Metrics: all received; the fill's gap (frame `i` shows once `0..i` have landed), 7 × 39 = 273
   samples; an ask's latency, 7 × 30 = 210. Nearest-rank p95 — about the 14th and 11th largest.
3. Control: at 0 % every variant receives everything and `per-frame` sits within 15 % of `shared` on
   both p95s, or no loss cell is read. A pool outside 15 % at 0 % is read against its own control.
4. Per lossy cell and variant: *worth it* if pooled p95 is ≥ 20 % under `shared`'s and the run's own p95
   is under `shared`'s in ≥ 5 of 7 rounds, everything received; *costs* the other way; otherwise
   *no separation*.
5. K persistent streams are worth moving to if some `pool:k` is *worth it* on either metric in at
   least two of the three lossy cells, and passes its control or stays worth it against its own.

**Results.** Every variant received everything in every cell: 280 of 280 fill frames, 210 of 210 asks.
`D_min` is 3 for every variant (6.1 / 12.7 / 15.2 asks/s at depths 1 / 2 / 3, flat after). The control
passes: `per-frame` −2.1 % on the fill's gap and +0.3 % on asks.

| pooled p95 vs `shared` | `shared` gap / ask | `per-frame` | `pool:2` | `pool:4` | `pool:8` |
| --- | --- | --- | --- | --- | --- |
| 0 % | 221 / 190 ms | −2 % / +0 % | −8 % / +0 % | **+141 %** / +0 % | **+34 %** / −0 % |
| burst (0.5 %) | 213 / 605 ms | −4 % / −1 % | −16 % / +13 % | **+151 %** / −3 % | **+39 %** / −19 % |
| 1 % | 1 013 / 2 822 ms | +4 % / −0 % | +4 % / **+23 %** | **+475 %** / −3 % | **+268 %** / −4 % |
| 3 % | 1 667 / 4 413 ms | −6 % / −2 % | −1 % / **+23 %** | **+583 %** / +2 % | **+271 %** / −1 % |

**Verdicts, by the rule.** `per-frame`: *no separation* in every lossy cell, the largest −5.5 % (3 %,
fill, 5 of 7 rounds). `pool:2`: *costs* on asks at 1 % and 3 % (0 of 7 rounds won in both). `pool:4`
and `pool:8`: *cost* on the fill at 1 % and 3 % even against their own control — ×2.4 → ×5.8 and
×6.8 for `pool:4`, ×1.3 → ×3.7 for `pool:8`; `pool:8`'s burst ask (−19 %, 5 of 7) came closest to
*worth it* and is under the bar. **The owner's question: no** — no `pool:k` is worth it in any lossy
cell.

**Two mechanisms, both in the rows.** *Independent delivery has nothing to rescue here:* under random
loss Cubic's window is the limit — ~1.7 Mbit of frames at 1 %, where Mathis' 1.22·MSS/(RTT·√p) gives
1.5 at 80 ms — so an ask waits ~2 s and one lost packet's round trip is a few percent of it.
*K persistent streams cannot keep ask order:* QUIC ranks streams, not frames, so frames behind a
re-ranked pool stream jump the queue. That bites the fill (bunches of `k`, gap p50 0 ms) and the
asks only where 3 asks share 2 streams. Without priority the pool round-robins; with it, it reorders.
Either way it is the shape, not the build.

**What HOL1 does not say.** One link, 128 KB frames, Cubic, one host through a userspace relay
([`rig-limits.md`](../rig-limits.md) §3). Under BBR the controller stops being the limit, and
independent delivery may then have something to rescue; that cell was not run.

## Corrections on record

Each was published or specified, then found wrong. Kept so none is re-derived.

* **The X3 campaign (2026-08-28) is invalid, and its "chosen: shared" retracted.** It ran both variants
  at `D` = 4 where their `D_min` were 2 and 8; its 0 % control showed per-frame 92 % worse and was not
  treated as a stop; X2's > 10 % stop gate was overridden; its p95 rested on ~4 tail samples. Shared
  won later on other evidence; X3 is cited in neither direction.
* **"Per-frame is worse under loss" was never a finding.** Per-frame *without priority* is worse for
  ordered demand at any loss, because concurrent streams share fairly.
* **X3's `mild_cell` timeout was a harness defect**, not a stall: asks wrapped modulo the series's
  80 frames while the waits did not, so from step 81 the harness waited for a frame never asked.
  Fixed in `lab/window-harness/src/client.rs`; the 80-step trace X3 swapped in was the workaround.
* **The v2 control was specified at the wrong depth.** "All variants close at 20 ms" was checked at
  `D` = 16, where concurrency is the effect under test; at `D` = 1 it passes. The same campaign
  carried no loss and, in saturate mode, no p95, so it could not evaluate its own decision rule.
* **A 3.5× throughput claim, retracted within the hour.** One 4 s probe at 2 % loss read `shared`
  1.00 frames/s against `per-frame` 3.50; three 10 s probes read 1.90 against 1.70, ranges 1.5–2.7
  and 1.5–2.4. Quantisation cannot make a 3.5× gap; one sample of a high-variance quantity can.
* **Per-frame's 0.5 % "win" is not established.** Miss-only it read −8.5 %, CI [−34.5, −0.1]; with
  every step, CI [−23.8, +2.9] spans zero.
* **`pool:2`'s bursty "win" was an estimator artifact.** Pooling positive waits only set `shared`'s
  worst 47 samples against `pool:2`'s typical 289; miss-only −16.4 % is +73.5 % with every step. The
  pooler now prints both and warns when miss counts differ by more than 2×. The miss-only reading of
  the null cell is `pool:2` +17.1 %, CI [+16.9, +41.5]; an earlier summary printed that CI beside
  the all-step +74.9 %, which it does not bound.
* **The bursty-cell prediction was not falsified.** Six repeats read per-frame +2.0 % and this was
  called falsification; eighteen read −21.7 %, the predicted direction. Neither interval excludes
  zero: the prediction is untested.
* **Median of per-run p95 inverted a slope** on the same rows in the 32 KB priority lane; the pooled
  estimator replaced it.
* **A first 0.5 % cell pooled two cache regimes.** Its first repeat was a cold page cache (hit rate
  0.28–0.30 against 0.70–0.84), making `shared` 50× the worst variant with it and the best without.
* **A first 2 % cell over-demanded ~2×**: the step interval came from the link label while Cubic
  carried 2.5–4.3 of 10 Mbit, and every variant censored 5–33 % of waits.
* **Shared was not "worst under loss".** [`frame-framing-and-loop-shape.md`](frame-framing-and-loop-shape.md)
  §4 ranked it so by argument; measured against per-frame with priority, it is level.

## How a stream-shape cell is read

What the corrections above cost to learn, and what the cell drivers enforced (retired with
`pool:k`; in history at `6e9c126`):

* **An open-loop reader.** A closed-loop reader cannot produce head-of-line blocking (0.00 MB
  stranded); no result from `--reader-mode closed`, still the harness default, is admissible.
* **Each variant at its own `D_min`**, and a zero-loss control where `per-frame` and `shared` must sit
  within 15 %, or the gap is the instrument. A pool's own zero-loss cost is divided out, not a stop.
* **Equal samples per variant** — every step, not positive waits only — and a bootstrap CI.
* **One discarded warm-up pass per variant**; a cache-hit spread above 0.25 within a variant voids the cell.
* **The step interval measured**, from a saturate probe on the reference variant, one interval for every
  variant — so the cell adapts to loss, rate and controller.
* **VOID is a verdict**: fewer than 20 reference-variant misses, a reader that never met its schedule, or
  service from cache. Fix the cell; do not raise the repeats.
* **A bursty cell needs two to three times an iid cell's repeats**: bursts damage fewer frames at the
  same mean loss (47 pooled misses against 106).
* **Real netem only.** The harness's `--rtt-ms` delays the return path and is inert in shared mode;
  `--read-bps 0` whenever `tc` shapes, or the software pacer fights it.
* **State first what result the cell cannot produce.** A cell where "no signal" is possible for
  reasons unrelated to the hypothesis is void before it runs.

## Consequences

* **The server.** `server/src/transport/link.rs`: `Media` opens a uni per frame, an ask's above every
  fill's, finishes it off the loop and reaps finished acks as it sends. *Corrected 2026-12-02:* this
  named `Shared`, one uni opened at session start, and `PerFrame` beside it, until §Asks first made
  one shape. The acks were held to session end before 2026-09-06 (RSS 30.8 MB after 35 k frames,
  12.5 MB flat after). **Corrected 2026-10-04:** this said `Pool` stays so the recorded cells
  reproduce; it was retired with `pool:k` (§Decision).
* **Priority under `shared`** cannot raise a new ask above frames already committed to the stream.
  The planner does it instead: an ask ends a fill and is served next ([`WIRE.md`](../WIRE.md)). Since
  §Asks first the ask's stream also outranks the fill frames already written.
* **A truncated frame is reported the same in both modes**; the client cannot tell them apart, and
  narrowing per-frame's report would need a wire field for a mode the default does not use
  ([`CLIENTS.md`](../CLIENTS.md)).
* **The WebSocket path** (`series-server --websocket`) carries the shared stream's bytes as binary
  messages on one TCP stream, which the session's refusals share. It gives up independent streams
  and per-stream loss recovery; the contract clauses that need them are not applicable there.
  Its tail under loss is not measured.

## What would reopen it

* **Progressive delivery.** Once a frame's viewable prefix goes out beside the next frame's and the
  server abandons the tail, per-frame is required: `RESET_STREAM_AT` abandons a tail per stream
  ([`transport/transport-conclusions.md`](../transport/transport-conclusions.md) §4). The per-frame flag
  is kept for this.
* **BBR, or any controller that is not the limit under loss.** Independent delivery may then have
  something to rescue. HOL1's cells under BBR; `lab/stream-shape/run.mjs` would take `--congestion`
  in one line. Not run. *Derived since (row 193, [`../native/quic-compared.md`](../native/quic-compared.md) §9.6):*
  under CUBIC a loss holds under one frame at every rate from 1 to 1 000 Mbit/s, so per-frame cannot gain; under a
  loss-blind controller it gains up to a loaded RTT a frame above ~100 Mbit/s, and a whole fill where one stream's
  credit runs out during repairs. Predictions for a phone: [`../devices.md`](../devices.md) D3.
* **A cell with `D_min > 1` where `per-frame` beats `shared` by more than 15 % (native rule) or 20 %
  (browser rule)** with an interval excluding zero and a passing control. None has, on either rig.

Not a reopener: a pool of any size. Its cost is structural — interleaving without priority,
reordering with it — and it grew, not shrank, from `k` = 2 to `k` = 4 in the browser.

## References

* [`transport/transport-conclusions.md`](../transport/transport-conclusions.md) §2 — the summary this
  ADR details
* [`frame-framing-and-loop-shape.md`](frame-framing-and-loop-shape.md) — the options and the
  `finish()` retraction
* [`client-window-depth.md`](client-window-depth.md) — `D_min`
* [`reject-server-ordering.md`](reject-server-ordering.md) — ask order is the priority
* `lab/stream-shape/` — the browser instrument; the harness cell drivers are in history at `6e9c126`,
  raw rows under `docs/measurements/`
