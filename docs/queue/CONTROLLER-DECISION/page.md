# The congestion controller: what the release starts with, and what the product needs after

**First line. The release should start with `cubic-restart` (quinn's Cubic, slow start restarted after a silence, its
12 000 B first window), in place of `bbr`, from the evidence already on file and before any new test.** `bbr` stays
selectable for the lab and demos only; `bbr-bound` stays opt-in and is no candidate (it is quinn's BBR underneath). The
change itself waits for the owner (CONTROLLER-RELEASE-DEFAULT makes it, never merged by a session). *Corrected
2026-12-26 (CONTROLLER-DECISION-FIX), the line kept by its review:* behind an 800 ms FIFO with ranked streams, `bbr`'s
jump took 0.27–0.39 and its fill after the jump 0.59–0.67 of `cubic-restart`'s (M, relay, §3); "better on every measured
cell" was false there, and the owner weighs that cell beside the rest.

*2026-12-26, CONTROLLER-DECISION. Theory and sources; nothing built, run or timed here. Labels as the pages it reads:
**(S)** a source's own words or figure; **(D)** arithmetic on sourced figures, shown; **(M)** a measurement on file, whose
and on what said; **theory** a consequence no source here measured. It reads the three pages and their reviews:
`docs/transport/links-and-needs.md` (PR 950, `7aa2cd56f`, the frame: links §1, needs N1–N7 §2, the least set §3),
`controllers.md` (PR 941, `ac59e1f0f`, each controller by its specification), `controllers-in-code.md` (PR 939,
`212c61e99`, what quinn and seven stacks implement), and `server-quic-stack.md` (PR 935, `1a1f5c5be`). New here: the
shaped-lab run posted on quinn's PR 2481 on 2026-12-09 and its linked tables, and draft-07's words on
application-limited traffic (both now in `controllers.md` §Measured beside the specifications, on
`claude/controller-decision` at `b7ebe7a2f`, its reviewed tip (*corrected 2026-12-26*: was `a00a8d076`), draft PR 955 into `claude/controllers-by-spec`).*

## 1 · The question, and the owner's rule

Two questions apart. **The release now:** the default a deployment starts with, chosen among what is built and measured
here. **The product after:** what controller the product should have, and the fewest tests that settle what theory
cannot. The rule (the owner): good for the common case and safe for the rest; no trade for a gain we do not know; no
picture at all is the worst loss. The owner's word of 2026-12-26: quinn's BBR as it is now is not acceptable outside a
demo and is no candidate for the product; nothing is presumed for BBRv3; a default need not be the best controller to be
better than this one.

## 2 · The frame: each option against each need on each kind of link

Needs as `links-and-needs.md` §2 (N1 a jump's queue, N2 the fill, N3 scroll, N4 after a pause, N5 bytes per byte needed,
N6 fairness, N7 many sessions). Links as its §1. ✔ meets the need there, ~ partly or at a stated cost, ✘ fails it,
? not known. Each cell carries its label and points to its evidence.

| option | home Wi-Fi, congestive loss (N1, N2) | cellular deep buffer, no random loss (N1, N5) | random-loss tail, 0.1–1 % (N2) | policer (N5, N2) | after a quiet read (N4, N3) | a fall of the rate, no loss (N1) | our shared uplink (N7) | built, in reach |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **`bbr`** (quinn 0.11.19's) | ✘ 9 of 10 pairs slower than `cubic-restart`, both failures under it (M, one phone, `design.md` T1) | ✘ window from the lifetime's largest inter-ACK burst: queue grows with the session's age (S, code page §1, §3); 56 of 80 sessions overflowed a 100 ms queue from their first second, a far jump ×2 (M, relay, `far-jump-two-modes.md`); 2.1× the bytes at 150 ms (M, runners, `sent-bytes.md` §9); *but* behind an 800 ms FIFO with ranked streams its jump 0.27–0.39 and fill after it 0.59–0.67 of `cubic-restart`'s (M, relay DEEP18, `stream-shape.md` §The levers after a jump; *added 2026-12-26*) | ✔ fill 0.11–0.12 of Cubic's time at 1 % (M, relay); 98.9 Mbit/s of 100 at 1 %, **but 25.5 % of its packets lost in the network**, ≈24.5 % at the queue (M, 2481 run, §3 below) | ✘ 50.6 % of its packets dropped, ~2× sent per byte, 95–100 % of the rate kept (M, 2481 run) | ~ window kept at its overestimate, sent at 1.25 × window ÷ srtt: the ask lands in the queue at once (theory, code page §3) | ✘ the lifetime maximum never forgets: the old rate for the session's life (S, code page §1) | ✘ paces nothing at its rate (S) | built; **excluded by the owner** |
| **`bbr-bound`** | ? not measured on a phone | ~ ratio 1.12–1.13 at 150 ms (M, runners); quinn's lifetime filter underneath | ~ its 2 % bound; +375 ms on an ask at 4 % against +73 (M, `transport-conclusions.md` §1 *The bound, measured*) | ~ bounded at 2 % a round (theory) | as `bbr` (theory) | as `bbr` | as `bbr` | built; **no candidate**: quinn's lifetime filter stays under its bound (S); its failed rule (M) predates the first-round floor fix on `claude/bbr-bound-first-round`, not rerun |
| **quinn BBR + PRs 3101, 3102** | ? | ~ the estimators repaired; pacer still ignores the rate (S, code page §4) | ✔ as `bbr` (theory) | ✘ no loss response beyond a round (S) | ✘ no restart from idle (S) | ~ a windowed filter: ~10 rounds (theory) | ✘ pacer at the window | not built; +401/−95 hand merge, no upstream review; **not for the release** (a gain not known) |
| **`cubic-restart`** | ✔ faster in 9 of 10 pairs (M, one phone) | ~ HyStart++'s CSS leaves 66–157 ms during a fill, a jump then 255–346 ms against 189 alone; the buffer's 725 ms top only after 23–24 s of window-limited sending (D, `controllers.md` §Our traffic); no far-jump overflow in 80 sessions (M, relay) | ✘ fill 5.0 · 15.9 · 50.1 s at 0.01 · 0.1 · 1 % against 2.7 (D, cellular median); 2.9 Mbit/s of 100 at 1 % (M, 2481 run, Cubic) | ✔ 0.23 % lost, 95–100 % of the rate (M, 2481 run, Cubic) | ✔ the restart: −4.6 to −6.6 s a fill after a dropped blink, a tie otherwise (M, `transport-conclusions.md` §3) | ✘ no cut until overflow (theory, RFC 9438 §5.9) | ~ fills its own queue behind a per-flow queue (theory) | **built, the default 2026-10-02 to 12-11** |
| **`cubic`** (quinn's stock) | ~ as Cubic, without the restart | as above | as above | as above | ~ a cut after a dropped blink (M) | as above | as above | built |
| **BBRv3, quinn PR 2481** | ? | ✔ ~0 queue between probes (theory); 19.8 / 33.4 ms p50/p95 for a 1 KiB request beside it on a shallow shaper, against Cubic's 112.8 / 130.1 (M, 2481 run) | ~ **19.0 Mbit/s of 100 at 1 %, 14.1 at 2 %** (M, 2481 run): 6.5× Cubic, a fifth of the link | ~ 17.0 % lost at 50 Mbit/s, 5.9 % at 200 (M, 2481 run) | ✔ restart from idle (S, code page §2.4) | ~ 2–6 s (theory, `controllers.md` §BBRv3) | ✔ paces at its rate (S) | a draft on quinn `main` only; our server is on 0.11 |
| **BBRv3, noq** | ? | as 2481, Startup unpaced (S) | ? | ~ a loss episode per image (theory, code page §2.4) | ✔ | as 2481 | ✔ | noq's own BBRv3 "experimental" (S, `server-quic-stack.md` §1); a stack change |
| **Cubic that skips the cut on a loss met by no queue, bounded** (`cubic-classify` + a 2 % bound; §5) | as Cubic (theory) | as Cubic (theory) | ✔ by design under the bound (theory, unmeasured) | ✔ over 2 % it is Cubic again (theory) | as `cubic-restart` | ✘ as Cubic | as Cubic | `cubic-classify` built, lab only, unmeasured; the bound not built |
| **Copa** | ? | ✔ a few ms (theory) | ✔ ignores it (theory) | ✘ climbs into the drops (theory) | ? not specified | ✔ within a round trip (theory) | ✔ | no implementation for quinn in reach |

*NewReno* (RFC 9002) is no row: on our links Cubic runs at NewReno's rate (`controllers.md` §CUBIC), overflows the buffer as
it does (350–725 ms at the cellular median, D) and has no restart, so `cubic-restart` dominates it (theory).

## 3 · The evidence on file the release turns on

* **What `bbr` costs on every link, not a tail:** a window set by the largest inter-ACK burst of the connection's life,
  a pacer that never reads its rate, and no forgetting (S, `controllers-in-code.md` §1, every claim confirmed at
  0.11.19). Measured beside it: 56 of 80 sessions overflowed from their first second, a far jump ×2 (M, ours, relay);
  2.1× the bytes at 150 ms, 2.4–3.4× the server's CPU (M, ours, runners); 4.2–17.4 MB lost in 14 of 30 LOSS visits
  (M, ours, `stream-shape.md` §Adopted); on the phone's Wi-Fi both failures were under it (M, one phone).
* **What `bbr` gains:** the fill under random loss: 0.11–0.12 of Cubic's time at 1 % (M, ours, relay, iid loss) and
  98.9 against 2.9 Mbit/s at 100 Mbit/s, 50 ms, 1 % (M, the 2481 run). The same run shows the price: **25.5 % of its
  packets lost in the network**, ≈24.5 % at its 1.2 MB queue (D: less the 1 % random), under random loss of 1 %, ~1.34 sent per byte delivered (D: 1 ÷ (1 − 0.255)); 50.6 %
  behind a policer. Its gain is the loss-blindness that is also its waste (`controllers-in-code.md` §6 item 3).
* **The 2481 run** (S, the post and its linked tables, read 2026-12-26): "I ran this PR (head `0ebaf7e2`) against main
  (`620e559d`) in a shaped lab"; "Single upload stream with `quinn-perf`, tc in a router netns, 5 runs per case,
  medians below"; "four variants ran in parallel in separate netns on a shared host, so ranges are wider than on an
  idle machine"; "I used an AI assistant to help run these measurements and draft this comment. I checked the numbers
  myself." Its "main BBR" is the deprecated BBR on quinn `main`, the code of 0.11.19's with a fixed send cap
  (`controllers-in-code.md` §1). *Its limits:* one shared host, iid netem loss, a bulk upload, not our traffic, not a
  radio; read through a page fetch (the API refused this session), so each figure is to be re-read at source by the
  review.
* **Cubic's cost at random loss is its Reno-friendly rate, and it is checked:** at 100 Mbit/s, 50 ms, 1 % the Mathis rate
  is 2.83 Mbit/s (D: 1.22 × 1 452 B × 8 ÷ (0.05 s × √0.01)), the run measured 2.9; at 2 %, 2.0 against 1.9 (D, M). So
  `controllers.md`'s fills (5.0 · 15.9 · 50.1 s, D) stand. A jump's 2.1 MB frame in a steady state at 0.1 % on the
  cellular median takes ~1.0 s against 0.19 (D: 17.2 Mbit/s); at 1 %, ~3.1 s (D: 16.8 Mb ÷ 5.5 Mbit/s, `controllers.md`
  §NewReno; *corrected 2026-12-26*: was ~9.8 s at 1.72 Mbit/s, a tenth of 0.1 %'s rate where the rate scales by √10). How often a reader's
  path has 0.1 % or more of random loss: mostly ≤ 0.1 % residual, tails near 1 % (S, `controllers.md` §The links): the
  tail, not the common case.
* **Cubic's cost in the queue a jump waits behind:** during the opening fill at the cellular median a jump waits
  255–346 ms against 189 with no queue (D, CSS's 66–157 ms of queue); the buffer's full 725 ms comes only after
  23–24 s of window-limited sending (D), longer than our 2.7 s fill, so during a reading session with fills and quiet
  reads it is rarely reached (theory). Measured beside it, ours: no far-jump overflow under `cubic-restart` in 80
  sessions (M, relay, 100 ms queue). `bbr`'s queue, by contrast, grows with the session's age and is there between fills.
* **What ranked streams cost under Cubic, the release's shape** (*added 2026-12-26*). Behind an 800 ms FIFO (DEEP18:
  18 Mbit/s, 23 ms one way, no random loss) ranked streams made the fill after a jump ×1.071 (J1) and ×1.057 (J3) the
  shared stream's under Cubic (M, 2026-12-02), reproduced ×1.074 [1.062–1.094] and ×1.081 [1.057–1.094] (M, 2026-12-10),
  ×1.12 with a 6 MiB send window: the cost that kept them out of the 12-04 release; they were adopted 12-11 *with* `bbr`,
  under which they cost in none of 30 readings (`stream-shape.md` §Asks first, §Adopted). Against `bbr` directly, both
  ranked (AB/A, M, 2026-12-10, §The levers after a jump): on DEEP18 `bbr`'s jump 0.35 · 0.39 · 0.27 and its fill after
  it 0.59 · 0.66 · 0.67 of `cubic-restart`'s (J1 · J3 · K); with random loss (LTE 0.1 %, LOSS Gilbert-Elliott 1 %) `bbr`
  helps in 8 of 12 readings (one provisional), ties in the rest; CLEAN and DEEP103 tie, bounded by the container's client. So returning to
  `cubic-restart` under ranked streams makes a jump behind a deep FIFO ~2.6–3.7× and the fill after it ~1.5–1.7×
  slower (D: the inverses), where the 100 ms queue's far jump goes the other way, ×2 for `bbr` (M, 56 of 80). Which
  queue a reader's path has decides between them; the cellular median's derived buffer, 725 ms at its top
  (`controllers.md` §NewReno, D), is nearer DEEP18's. *Fixtures and limits:* `dbts_b1-q8-g8` (23.2 MB, 50 frames),
  the rig's userspace relay on constant-rate forms, one 4-vCPU container, headless Chromium, software decode, 5 rounds;
  sessions of seconds, so `bbr`'s queue growing with a session's age is not in them; no phone, no radio.

**Judged by the rule.** *Common case* (low random loss, a deep buffer, a quiet read between gestures): `cubic-restart`
is better on the Wi-Fi pairs, the far jump behind a 100 ms queue, the bytes and the CPU, `bbr` worse by a defect in its
code; behind an 800 ms FIFO with ranked streams `bbr` was the faster, a jump ~2.6–3.7× and the fill after it ~1.5–1.7×
(M, relay; *corrected 2026-12-26*: "on every measured cell" was false there). So a deep buffer does not carry this line
(§3 puts the cellular median's derived buffer nearer DEEP18's): the owner's exclusion of quinn's BBR and its lifetime
filter's defect do (*added 2026-12-26*, on the fix's review).
*The rest:* behind a policer Cubic is the best of all measured (0.23 % lost); under a random-loss tail Cubic is slow
(~1 s for a jump at 0.1 %, ~3.1 s at 1 %, D; *corrected 2026-12-26*, was ~10 s) but the picture comes, asks ranked first; `bbr` there keeps the rate and pays
a quarter of its packets. *No picture at all:* neither option produced it in any run on file; `bbr`'s two failures on the
phone's Wi-Fi are the nearest (M). *A gain not known:* none of the repairs is built or measured, so none is traded for.
**So `cubic-restart`, now.** What gets worse, and how to go back, are CONTROLLER-RELEASE-DEFAULT's first lines; from
here: (1) the fill under random loss, by the factors above; (2) the first flight on a fresh session, 240 kB under `bbr`
against 12 000 B (`bbr`'s 240 kB start beat a warm nginx by 39 % on a 120 ms namespace rig, M,
`short-transfers-against-http3.md`; the 32-packet window stays an opt-in proposal, `design.md` §Decided); (3) behind a
deep FIFO with ranked streams, a jump ~2.6–3.7× and the fill after it ~1.5–1.7× slower than under `bbr`, and ranked
streams' own cost there under Cubic, ×1.06–1.08 the shared stream's fill after a jump (M, relay DEEP18, above); back:
`--congestion bbr`.

**Settings right only under `bbr`**, for CONTROLLER-RELEASE-DEFAULT: its 240 kB initial window is `BbrConfig`'s own and
leaves with it (`tuning.rs:28–41`; Cubic's comes from `CubicConfig`); `docs/defaults.md`'s `--congestion` row and its
reason; `docs/transport/design.md` §Decided's controller line and T1; `stream-shape.md` §Adopted's under-`bbr` reading
stays as history. Whether any other default was tuned only under `bbr` (the GSO cap, the opening ask): not found in
`defaults.md`'s rows; that row checks each.

## 4 · What theory decides, and what it leaves

**Decided by theory and sources, no test needed:**

1. quinn 0.11.19's BBR is not BBRv1 as specified (S, `controllers-in-code.md` §6): out, by the owner's word.
2. `bbr-bound` keeps every defect of item 1 under its bound (S): no candidate.
3. Any BBR worth its name on quinn needs a pacer that reads the controller's rate; 0.11 has none and no PR on 0.11 adds
   one; PR 2481 rewrites the pacer on `main` only (S, code page §4). A BBRv3 on our server is a stack move (quinn's next
   major or noq) or a pacer patch we carry (`server-quic-stack.md` §6): not the release.
4. draft-07's loss bound is armed only when "the flow is not application limited" (S, §5.5.10.2) and its max filter
   discards app-limited samples unless larger (S, §5.5.4); our reading is mostly app-limited (`links-and-needs.md` N3,
   N4). So on our traffic a BBRv3's 2 % cut can fire during the fill but not between gestures (theory), and its rate
   between gestures is the last fill's: the specification says it "does not deal well with persistently application
   limited traffic" (S, §3.8).
5. Cubic's weakness is one cell: random loss under the bound. Its strengths (policer, queue during a fill, after a
   quiet) are the release's measured cells. A controller that keeps Cubic and removes that one cell changes the least.

**Left open, each for a measurement:** whether a reader's paths carry enough random loss to make item 5 matter (the loss
mix, T1); whether the rate falls during a read often and far enough for a fall-detecting controller to pay
(`links-and-needs.md` §Only a measurement, 2); whether a classifier can tell a radio's random loss from a queue's under a
real radio's delay noise (3); and whether a BBRv3 on our traffic, once it can be paced, beats Cubic on N1 enough to pay
for 19 % of a link at 1 % random loss (M, the 2481 run) and 17 % lost behind a policer.

## 5 · The product after

**The candidate for the lab (CONTROLLER-CANDIDATE-IN-LAB): Cubic that skips the cut on a loss met by no queue, under
a 2 % bound a round.** `cubic-restart` underneath; a loss whose round trip sits near the minimum (no queue met) does not
cut, unless that round's loss exceeds 2 %, past which every loss cuts as Cubic. Built half: `cubic-classify`
(`lab/cc-classify`, lab only, unmeasured) is the classifier; the bound is the new part. Why this one: it attacks the one
cell where Cubic fails the rule (random loss) and keeps every measured cell where it passes (§4 item 5); it runs over
quinn 0.11's `Controller` trait with no pacer patch; with the bound, a policer's loss (no queue, over 2 %) is Cubic's
again, not `bbr`'s blindness. Its risks (theory): a CoDel queue's drops arrive with ~5 ms of queue and may read as "no
queue", bounded by the 2 %; a radio's delay noise may misread a random loss as a queue's, which falls back to Cubic, the
safe side; a fall of the rate is still unseen (✘ above). Loss-differentiating TCP variants exist in the literature; none
was read for this page, and none is cited.

**Not the candidate now, and what would change that:** a BBRv3 (2481 or noq) once the server's stack paces at a
controller's rate (`server-quic-stack.md` §6's trigger), measured as an arm against the candidate by the tests below;
Copa, when an implementation for our stack exists. Nothing is presumed for BBRv3: its measured random-loss cell (19 % of
the link at 1 %) is worse than its specification's floor estimate (`controllers.md` §BBRv3, "between nothing and 40 %
or more") and its queue cell better than Cubic's.

## 6 · The fewest tests (CONTROLLER-TESTS, no phone)

On LINKS-FROM-RECORDINGS' links (steady, a fall, a rise, a handover's gap, idle to active), never a constant link alone;
arms `cubic-restart`, the candidate, and `bbr` as the measured reference only; interleaved in a seeded order; per arm:
the jump's wait during a fill and after a pause, the fill, bytes sent ÷ bytes needed, the bottleneck's queue; the host's
own limit named.

* **K1, the release's start holds on shaped links.** *Predicts (theory):* on every recorded link with no added random
  loss whose queue is no deeper than ~100 ms at its rate, `cubic-restart`'s jump wait during the fill ≤ `bbr`'s, and its
  bytes ÷ needed ≤ 1.05 where `bbr`'s ≥ 1.3. *Refuted by:* such a link where `cubic-restart`'s median jump wait exceeds
  `bbr`'s by > 25 %. *Added 2026-12-26:* DEEP18 (an 800 ms FIFO), both under ranked streams, the fill after a jump and
  the jump. *Predicts (M, AB/A on file):* `cubic-restart` slower, fill after the jump ×1.5–1.7 and the jump ×2.6–3.7
  `bbr`'s. *Refuted by:* a fill ratio under ×1.2 (the deep-FIFO cost would be ranked streams' own ×1.06–1.08 only) or
  above ×2.0. The jump is predicted but not bounded; a bound written after K1's run would not be registered (the run's
  DEEP18 jump C/B was 2.86–2.99 a round, `docs/transport/evidence/controller-tests.md`), so it stays read, not tested
  (*added 2026-12-26*). On each recorded link with a deep buffer, the same pair is read and named. Refuted or not, the owner sees
  K1 before the default changes.
* **K2, Cubic's random-loss cost is Reno-friendly.** iid 0.01 · 0.1 · 1 % on the cellular median, `cubic-restart`.
  *Predicts (D):* fill 5.0 · 15.9 · 50.1 s within ±25 %. *Refuted by:* any cell outside it (the cost would then be
  unknown, and the first line provisional).
* **K3, the candidate removes the cell and keeps the rest.** iid 0.1 and 1 %, a 50 Mbit/s policer, and K1's links.
  *Predicts (theory):* under iid ≤ 1 % its fill ≤ 1.5 × the line rate's time; behind the policer loss ≤ 3 % (Cubic's
  0.23 % beside it); on K1's links its jump wait ≤ `cubic-restart`'s + 10 %. *Refuted by:* any of the three missed.
  An arm that loses is checked once for losing to its build.
* **K4, a queue's drop read as random.** The candidate behind an FQ-CoDel bottleneck (5 ms target, no random loss).
  *Predicts (theory):* its share against one Cubic flow 0.4–0.6, queue within CoDel's target. *Refuted by:* a share
  > 0.6 (it ignores CoDel's drops).

REORDERING-ON-QUINN's run, if it runs, covers reordering for every arm; it is not repeated here.

## 7 · Sitting C, restated

Sitting C's decision changes: not "`bbr`, `cubic-restart` or `bbr-bound`", but **whether the candidate replaces
`cubic-restart` on a phone, and the three facts** (`links-and-needs.md` §Only a measurement). **Arms:** `cubic-restart`
and the candidate, only once K3 holds; `bbr` and `bbr-bound` withdrawn (their outcome no longer decides anything). If
K3 fails or is not done by the sitting, sitting C runs `cubic-restart` alone as a reading of the three facts (the
server's round trip at each loss, the rate's falls, the delay noise while app-limited), with no comparison. Its pairs,
seeds and blocks stay as written, for two arms; P1 and P2 are rewritten by PHONE-SITTING-C-RESTATED against the
candidate.

## 8 · Not covered

Nothing here is measured by this row. The 2481 run is one person's, on one shared host, iid loss, bulk upload, read
through a page fetch; it is not our traffic or a radio. No phone measured any arm but the one 2026-11 evening (Wi-Fi and
a tether). The candidate's classifier is unmeasured. Hospital Wi-Fi is unmeasured anywhere (`links-and-needs.md` §1).

## For the owner, in plain words

The release now sends with quinn's BBR, and we now know from its code that it misjudges the network: it remembers the
fastest burst it ever saw and keeps that much data in flight for the whole session. On our own tests that made a jump
wait twice as long in most sessions and sent about twice the bytes needed; on your phone's Wi-Fi it was the slower one.
Behind a very deep buffer, though, it was the faster one in our lab: there a jump under Cubic took about three times
as long and the download after it about one and a half times, and our per-frame streams made that download 6–8 %
slower under Cubic. That cost is why we adopted those streams only together with BBR.
Its one strength, ignoring random packet loss, is the same habit that makes it throw away a quarter to a half of its
packets on some networks.

So my recommendation, from what we already have and before any new test, is to go back to the controller we used
before: Cubic with our restart after a silence. It was faster on your phone's Wi-Fi, it does not build the queue that
delays jumps between downloads, and on networks that cap a speed it wastes almost nothing. What gets worse: on a network
that randomly loses one packet in a thousand, the opening download becomes about six times slower (16 s instead of 2.7 on
a typical mobile link) and a jump takes about a second; such loss is in the tail of real links, not the norm, and the
picture still comes. At one lost packet in a hundred a jump takes about 3 seconds. A brand-new session also starts
sending more gently. Going back is one setting.

For the product after, the next step is the smallest change that fixes Cubic's one weak spot: ignore a loss that came
with no queue, unless losses pile up past 2 %, where it behaves as Cubic again. A few tests on recorded real-world links
check it before your phone does. BBRv3 is not presumed: one independent test found it keeps only a fifth of the speed
at 1 % random loss, and our server cannot pace it until quinn's next version or a move.
