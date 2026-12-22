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

## 8 · Results, 2026-12-22 (measured)

**Run.** Run 51159746210 on `ubuntu-24.04` runners at `48002a354` (the change at `92cdcfbb1` and its test-only commits),
every row naming this page at `92cdcfbb1`. Four jobs (two forms × two runs), ten rounds each, three arms × plain and
jump: **240 visits, none VOID, none TIMEOUT, no frame failed, every frame exact.** Rows, verdicts and medians:
[`lab/sent-bytes/once-rows/counted/`](../../../lab/sent-bytes/once-rows/counted/) (`summary.md` from
`lab/htj2k-transports/summary.py … --ref WT0`, `aa_rule.py --confirm --bar 0.05`; `medians.md` from
`lab/sent-bytes/analyse.py`). Two smoke runs before it, one round each, uncounted
([`once-rows/smoke/`](../../../lab/sent-bytes/once-rows/smoke/)): the first, at `9f56f1128`, had WT's share unchanged
(0.235–0.294), which found the re-issue on the asked frame's head (§3's correction); the second, at `c98db352a`, 0.000.
The count check held on every visit. **Saturation:** the busiest core over a visit, median 0.07 (`c40`) and 0.15
(`c150`), at most 0.18; over a second at most 0.50. Nothing is near a full core.

**Medians of 20 visits** (jump visits for the share, BJ, J and JF; plain for F; CPU the server's per jump visit):

| form | arm | unshown share | BJ | J ms | JF ms | F ms | CPU ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c40` | WT0 | 0.294 | 1.343 | 1 794 | 19 763 | 14 461 | 365 |
| | WT0′ | 0.294 | 1.343 | 1 798 | 19 772 | 14 456 | 360 |
| | WT | **0.000** | 1.037 | 1 802 | 15 300 | 14 399 | 285 |
| `c150` | WT0 | 0.235 | 2.605 | 2 985 | 19 465 | 15 018 | 1 495 |
| | WT0′ | 0.265 | 2.686 | 3 018 | 19 911 | 15 028 | 1 505 |
| | WT | **0.000** | 2.125 | 2 969 | 15 889 | 15 045 | 1 185 |

WT's share is 0.000 on every one of its 40 jump visits; WT0's and WT0′'s run 0.235–0.294.

**Verdicts against WT0** (round-paired median ratio, run 1 / run 2, and `aa_rule.py`'s word):

| form | F | J | JF | BJ | F0 (not in the rule) |
| --- | --- | --- | --- | --- | --- |
| `c40` | 1.000 / 0.998 tie | 1.083 / 1.005 not conclusive | **0.774 / 0.776 better** | 0.868 / 0.773 tie | 0.963 / 0.986 not conclusive |
| `c150` | 1.001 / 1.002 tie | 0.818 / 1.043 not conclusive | **0.818 / 0.817 better** | 0.817 / 0.818 better | **1.044 / 1.117 worse** |

**Each prediction (§5):**

* Q1 **held**: 0.000 on both forms, WT0 0.235–0.294.
* Q2 **held in direction, its bound missed at `c40`**: JF `better` on both forms, 4.46 s sooner at `c40` and 3.58 s at
  `c150`; the bound was 4.2 s, so at `c40` the re-issue cost more than its duplicated bytes' link time.
* Q3 **missed by the letter**: J `not conclusive` on both forms, not `tie`; its medians are within 0.5 % of WT0's
  (1 802 against 1 794 ms; 2 969 against 2 985), and WT0′ itself is 1.02–1.11 × WT0 by run.
* Q4 **held**: F `tie` on both forms.
* Q5 **held**: BJ 0.31 lower at `c40` and 0.48 at `c150` (medians); `aa_rule` reads `c40`'s `tie`, `c150`'s `better`.
* Q6 **held**: no failed frame, no timeout, in any arm.

**Not predicted:** the first frame of a plain visit, F0, `worse` at `c150` (1.044 / 1.117; medians 2 406 against
2 197 ms; WT0′ 0.893 / 1.025) and `not conclusive` at `c40`. A plain visit takes the same path in both clients by
reading (no fill ends, no `fill_ended` is sent); what differs is where the page loads the client from. Re-checked in
§8.1: `not conclusive`.

**The verdict.** None of §1's outcomes by the letter: the share is 0.000 and nothing in F, J or JF is `worse`, but J is
`not conclusive` rather than `tie` or `better` on both forms. **What is measured, scoped to these fixtures:** the server
naming what an ended fill did not write removes the second copy of every frame in flight at a jump's ask — 0.24–0.29
of the needed bytes on these two links — and the fill's end on a jump comes 3.6–4.5 s (18–23 %) sooner, with the
server's CPU on a jump 0.78–0.79 of today's and the plain fill unchanged. **Proposed for review, not merged:** the wire
change and the client as built; J's `not conclusive` on both forms named as the cell the review weighs, F0's `worse` at
`c150` not reproduced (§8.1).

**F0's re-check (pre-registered 2026-12-22, before its run).** The same three arms, plain visits only, on `c150`, 20
rounds a run, runs 3 and 4, interleaved as above (`once-plan.json` at the commit after this one); F0 and F by
`aa_rule.py --bar 0.05`, run 3 confirmed by run 4. *Theory:* `tie` (the same path). *Outcomes:* F0 `worse` again →
a fix row reads the cause before the change merges; anything else → the first run's `worse` is read as its spread and
nothing is to be done. Results: §8.1.

### 8.1 · F0's re-check, 2026-12-22 (measured)

Run 51167148428 at `aa195ec14`, rows naming this page at `cea4541e3`: `c150`, plain visits, 20 rounds × runs 3 and 4,
**120 visits, none VOID, none TIMEOUT, no frame failed**; busiest core over a visit median 0.14, at most 0.17. Rows and
`summary-f0.md` in [`once-rows/counted/`](../../../lab/sent-bytes/once-rows/counted/). F0 against WT0: WT **0.994 / 0.972
`not conclusive`** (medians 2 213 against 2 316 ms), WT0′ 0.889 / 1.025; F `tie` (1.000 / 1.001). By the outcome
pre-registered above, the first run's F0 `worse` is read as its spread: **nothing is to be done.**

**For the owner, in plain words.** When the reader jumps while the series is still downloading, our server was sending
the few images already on their way a second time — about a quarter of all the bytes on such a visit — because the
client could no longer tell which of them were coming since asked images began to overtake the download. The server
now tells the client exactly where it stopped, so the client asks again only for what was never sent. On the test
runners at 40 and 150 ms that removed the duplicates entirely and finished the download after a jump about 4 seconds
(about a fifth) sooner; a download without a jump is unchanged. Two readings did not come back as clean as the rule
asks: the time to the jumped-to image is the same to within half a percent but reads "not conclusive" statistically,
and the first image of a plain visit at 150 ms came back slower (about 0.2 s) in the first run; a second run of twice
the size, set up in advance to check exactly that, found no difference. I recommend the change; by the letter of the
rule the jumped-to image's "not conclusive" makes the call yours.
