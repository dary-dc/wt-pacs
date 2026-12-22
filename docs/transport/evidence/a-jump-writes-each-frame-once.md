# A jump during a fill: does the server write each frame once when it names what the ended fill did not write?

*Pre-registered 2026-12-22 by the session that builds and runs it. **The protocol; what is measured is in §8 alone.**
Every prediction is **theory** (arithmetic marked **derived**); a number from a run cites its file. This page is pushed
before the first counted row, and every row names the commit that holds it (`page`).*

## 1 · The decision

[`the-window-from-the-delivered-rate.md`](the-window-from-the-delivered-rate.md) §9 measured that on a jump during a
fill the server writes the frames in flight at the ask twice: frames written ÷ needed 1.24–1.29 on every QUIC arm and
form, 1.00 over the WebSocket. The change ([`../../WIRE.md`](../../WIRE.md) §Proposed: the server names what an ended
fill did not write, built at `5d8867ba5`, its ask path at the commit the counted rows name) has the server answer a message that ends a fill with `fill_ended {next, to}`
and the downloader keep the ended run's other frames owed until they land. Decided here: **whether that removes the
second copy without slowing the reader**, and so whether the wire change is proposed for the release.

| outcome | what it leads to |
| --- | --- |
| **A.** The jump's unshown share falls under 0.02 on both forms, and F, J and JF are each `tie` or `better` | the change is proposed for review and the release; the wire text moves from *Proposed* to the section's body |
| **P.** The share falls under 0.02, but one of F, J, JF is `worse` | the trade shown to the owner with its cells; nothing proposed |
| **R.** The share stays over 0.02 on a form | §3's cause is not the whole one: the frames written twice are read from the server's per-frame counts before anything else |

**The rule:** the unshown share (§2) of WT, median over the jump visits of both runs, under 0.02 on `c40` and `c150`; F,
J and JF each `tie` or `better` against WT0 by `aa_rule.py --bar 0.05`, run 1 confirmed by run 2, WT0′ the A/A arm.

## 2 · The metric

On a jump visit ([`../../../lab/htj2k-transports/checks.mjs`](../../../lab/htj2k-transports/checks.mjs) `sentBytes`): the
**unshown share**, frame bytes the server wrote past those the reader needed ÷ the bytes needed (`unshown / needed`, the
needed being frames 0–15 and 40, 36 400 919 B); **BJ**, the bytes offered to the link ÷ needed. Times as the rig defines
them: **F** the plain fill's last frame from the dial, **J** the jump's frame from its ask, **JF** the jump visit's last fill
frame from the dial. CPU and the count check as [`sent-bytes.md`](sent-bytes.md) §2.

## 3 · Theory

**Today (read, `client/transport/downloader.js` at `56e6a4ddd`).** The rig's jump is an ask: the page asks frame 40
(`requestFrame`) while its want stays 0–15 (`lab/htj2k-transports/page.js`). The ask ends the fill on the server between
two frames; the frames the fill had written and the network still held keep coming. On the asked frame's envelope head
the downloader re-issues the rest of the run as one `stream_frames` from its first frame not yet in hand ("the remainder
is re-issued on the asked frame's envelope head"), and that names the frames still in flight, so the server writes them
again. A want that moves (the rig's `move` kind) reaches the same end by another path: the downloader forgets the ended
run's frames when the asked frame lands ("what the run wrote is here by then") and asks them again. On the shared stream
the asked frame came behind everything the fill had written, so its head meant they were here; with its stream ranked
first (since 2026-12-11) it overtakes them. **Measured** there: 0.24–0.29 of the needed bytes, about 4–5 frames of
2.14 MB (**derived**: 0.24 × 36.4 MB ÷ 2.14 MB = 4.1). *Corrected 2026-12-22, before any counted row:* this paragraph
named only the forgetting on the asked frame's landing; the smoke run (`9f56f1128`, one round) showed the jump kind
unchanged by a client that fixed that alone, which led to the re-issue on the head.

**With the change.** Nothing is re-issued on the asked frame's head or its landing. When the server names `next..=to`
unwritten, the run's frames before `next` stay owed and their late copies are kept; those from `next` are asked again.
The second copy of a frame in flight goes. Predicted share: **0** but for a frame both the run and an ask carried; frame
40 lies outside the fill (0–15), so no such frame on this visit. **JF**: the duplicated bytes no longer queue in front of
the fill's rest; **derived** at 20 Mbit/s, 0.24–0.29 × 36.4 MB ≈ 8.7–10.6 MB is 3.5–4.2 s of link time, so JF earlier by
up to that, less what the re-ask's round trip cost today. **J**: the ask leaves at the same moment and its stream ranks
first in both arms, so a tie. **F**: a plain visit ends no fill, the server sends no `fill_ended`, the clients take the same
path: a tie. **BJ**: falls with the share, by about its 0.24–0.29 × (offered ÷ written).

**What differs besides (read).** Today the rest of the fill is re-issued as one `stream_frames` on 40's head; with the
change the frames named unwritten are asked four at a time (`askDepth`) while the run's late frames are owed, and the
asks are topped up as each lands. Theory says that holds the link as full (four 2.14 MB frames against a path that holds
375 kB at 150 ms, **derived**), so it costs JF nothing; the run says.

## 4 · Arms and forms

Interleaved in a Williams order each round, one server build (`--congestion bbr`, the release's default) for every arm:

* **WT0**: today's client, `client/` at `56e6a4ddd` (this change's parent), unpacked by the workflow and loaded by the page
  as the rig's `earlier(".base")`. It ignores `fill_ended`, an op it does not know (`frame-session.ts` `onControl`).
* **WT0′**: WT0 again, the A/A arm.
* **WT**: the change's client.

Forms `c40` and `c150` ([`../../../lab/htj2k-transports/checks.mjs`](../../../lab/htj2k-transports/checks.mjs) `FORMS`):
20 Mbit/s through the userspace relay at 40 and 150 ms, tail drop. Kinds plain and jump, ten rounds a run, runs 1 and 2,
each a separate job. Visit timeouts `lab/sent-bytes/fix-timeouts.json`, from the same rig and server default.

## 5 · Predictions (theory), and what refutes each

* **Q1** WT's unshown share on a jump under 0.02 on both forms; WT0's 0.20–0.30. Refuted by WT ≥ 0.02 on either.
* **Q2** JF `better` or `tie` on both forms, WT's median earlier by at most 4.2 s. Refuted by `worse`.
* **Q3** J `tie` on both forms. Refuted by `worse`; `better` is not predicted and is reported as a miss.
* **Q4** F `tie` on both forms. Refuted by anything else.
* **Q5** BJ lower for WT than WT0 on both forms by 0.15 or more. Refuted by less.
* **Q6** No visit of WT fails a frame or times out where WT0 does not. Refuted by one.

## 6 · Checks and VOID

The rig's own (`checks.mjs` `judge`): every frame exact by digest, the count check, a visit over its timeout TIMEOUT. A
VOID or TIMEOUT is counted and reported per arm, never dropped.

## 7 · Fixtures and limits

`dbts_b1`, HTJ2K, frames 0–15 and 40 (the rig's fixture); GitHub's `ubuntu-24.04` runners, headless Chrome, the
userspace relay, not a radio and not a phone. One server build for all arms: today's server never sent `fill_ended`, so
WT0 runs beside one control message of about 40 bytes a jump that it ignores. Times are compared only between arms interleaved on
the same runner. `c40` and `c150` only; deep queues, random loss and the kernel qdisc are not run here.

## 8 · Results

*Not yet run.*
