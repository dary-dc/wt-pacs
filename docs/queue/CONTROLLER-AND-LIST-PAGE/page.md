# The controller, the links and the list: what the night of 2026-12-25 to 12-26 settled, in plain words

Written 2026-12-26 by CONTROLLER-AND-LIST-PAGE for a reader who has read none of the rows. **Nothing here is new**: every
number is copied from a reviewed page, named beside it, with its label as that page gives it:

* **measured**: run on our lab's machines (never a phone; a cloud container or a userspace relay unless named);
* **derived**: arithmetic from a source or a measurement, shown on the page named;
* **theory**: argued from a specification or from code read, not run.

What was reviewed when this page started (11:43 UTC) is the ground. What was not reviewed yet is marked **not reviewed**.

Two words used throughout. The **controller** (congestion controller) is the part of the server's network library that
decides how fast to send; it never sees the network, only the acknowledgements that come back. The **list** is a proposed
message from the page to the server, "these are the frames I want, in this order", in place of today's single **asks**.

## 1 · The links, what we need, and what each controller does with them

### The links (theory and sources: `docs/transport/links-and-needs.md`, PR 950, reviewed ready to merge at `7aa2cd56f`)

Mobile first: a phone's link is judged first.

* **A phone's mobile link keeps a deep queue that is the reader's own.** The tower holds packets for each phone rather than
  drop them, so sending too fast makes packets wait instead of losing them: a loaded round trip of 405 · 825 · 1 879 ms on
  cellular (p10 · p50 · p90) and 116 · 251 · 526 ms on Wi-Fi (sources, in `link-conditions.md`).
* **Random loss at IP is rare.** The radio resends below IP to a target the standard sets at a packet error rate of 10⁻⁶
  for ordinary traffic ([3GPP TS 23.501](https://www.3gpp.org/DynaReport/23501.htm), 5QI 8 and 9). Measured by others:
  mostly ≤ 0.1 %, tails near 1 % (sources).
* **The speed can fall with no packet lost**: 5G to 4G about 8.8× slower (source).
* **A policer** (a box that throws away whatever exceeds a set speed) is the one place heavy loss is common: 20–28 % on the
  flows it polices (source: Flach et al., SIGCOMM 2016).
* **A handover** between towers stops data for ~99 ms on average on 5G NSA (derived from Hassan et al., SIGCOMM 2022), under
  the 156–309 ms after which QUIC gives up its speed ([RFC 9002](https://www.rfc-editor.org/rfc/rfc9002) §7.6, derived);
  only a long tail may reach it. Some 5G moves may run to ~130–216 ms (derived; left open by the review, a minor).
* **The radio's sleep** after ~11.5 s of quiet costs the next request ~260 ms on LTE (source, a 2012 measurement). That wait
  is on the phone before the request leaves, so no controller sees it: a wake signal or a keep-alive takes it off
  (measured earlier, `transport-conclusions.md` §3).

### What we need (the same page, §2), each a number a controller is scored on

N1 a jump not kept waiting (the queue in ms) · N2 the opening download near the link's speed · N3 a steady scroll keeps up ·
N4 the first request after a pause is quick · N5 few bytes wasted (bytes sent ÷ bytes needed) · N6 fair to the reader's
other traffic · N7 many readers per server.

### What each controller does there, by its specification (theory, the same page §3)

Sources: [RFC 9002](https://www.rfc-editor.org/rfc/rfc9002) (QUIC's NewReno), [RFC 9438](https://www.rfc-editor.org/rfc/rfc9438) (CUBIC),
[RFC 9406](https://www.rfc-editor.org/rfc/rfc9406) (HyStart++), [draft-ietf-ccwg-bbr-07](https://datatracker.ietf.org/doc/html/draft-ietf-ccwg-bbr-07) (BBR),
[Copa, NSDI 2018](https://www.usenix.org/conference/nsdi18/presentation/arun), [RFC 9330](https://www.rfc-editor.org/rfc/rfc9330) (L4S, Prague).

| on the link | loss-based: NewReno, CUBIC | BBRv1 | BBRv3 | Copa |
| --- | --- | --- | --- | --- |
| a deep queue, nothing lost | fills it to the top, then saws below it | up to 1 BDP when its window binds | ~0 between probes | a few ms |
| the speed falls, nothing lost | notices only when the queue overflows | keeps the old rate ~10 rounds | keeps the old rate 2–6 s | cuts within a round trip |
| random loss under 1 % | slows on every loss | ignores it | gives up the loss, with a 2 % bound | ignores it |
| a policer | saws at its rate | sends past it, heavy loss | the draft's goal, not a result | climbs into the drops |

Prague is CUBIC unless the bottleneck marks packets. **No controller of the six has all five properties** the page asks
for (a queue bounded by its own estimate; a loss answered by no more than the loss, with a bound; pacing; a fall found
without loss in bounded time; a rate kept through a quiet read) (theory). Three facts only a phone's real link gives decide
which comes closest: how much loss is random; how often and how far the speed falls; how noisy a radio's delay is when we
send little (not measured).

### One drawn example: a queue and a jump (derived, `docs/transport/controllers.md`, PR 941, reviewed ready to merge at `ac59e1f0f`)

The reader jumps to frame 40 (2.1 MB) while the opening download runs, at the page's cellular median link. The jump is
ranked first at the server, but the tower's queue is first-in, first-out: it waits behind what is already queued there.

```
loss-based, its window at the buffer's top (after 23–24 s of sending):
  server ─► [ tower queue: 500–725 ms of earlier frames ███████████████ ] [ frame 40 ] ─► phone
            the jump lands after  914 ms

loss-based, CUBIC during the opening download (HyStart++ ends its start near the link's size):
  server ─► [ 66–157 ms ████ ] [ frame 40 ] ─► phone
            the jump lands after  255–346 ms

model-based (BBR, Copa), sending at the rate it measured:
  server ─► [ ~0 ] [ frame 40 ] ─► phone
            the jump lands after  189 ms
```

### What the release should start with, and what is proposed after

* **Start with `cubic-restart`** (CUBIC that restarts after a silence, first window 12 000 B) **in place of `bbr`**:
  CONTROLLER-DECISION's first line, upheld by two blind reviews; PR 959 makes the change and is reviewed **ready to merge**
  at `50aacdd88`, CI's full gate green. The reason is a defect in code, not CUBIC winning everywhere: the BBR in quinn
  0.11.19 keeps its all-time fastest sample forever, measures the rate from one packet, has a pacer that never reads its
  rate, and ignores loss (theory, code read: `docs/transport/controllers-in-code.md`, PR 939, ready to merge at
  `212c61e99`). Its maintainers call it "deprecated" (source,
  [quinn PR 2481](https://github.com/quinn-rs/quinn/pull/2481)); the upstream repairs,
  [PR 3101](https://github.com/quinn-rs/quinn/pull/3101) and [PR 3102](https://github.com/quinn-rs/quinn/pull/3102),
  conflict and leave the pacer and the loss response as they are (read by that row; not reopened here).
  Going back is one flag, `--congestion bbr`.
* **What gets worse with it** (from PR 959's own list): a jump at 1 % random loss ~3.1 s (derived); behind a very deep
  buffer (our lab's 800 ms queue) `bbr`'s jump was 0.27–0.39 and its download after it 0.59–0.67 of `cubic-restart`'s, so
  going back to CUBIC costs ~2.6–3.7× on the jump and ~1.5–1.7× on that download there (measured on a relay, derived as
  inverses); `bbr` was ahead in 8 of 12 random-loss readings, one provisional (measured); ranked streams under CUBIC
  ×1.06–1.08 on that download (measured).
* **Proposed after, in the lab only**: `cubic-classify-bound`, CUBIC that skips its slow-down on a loss that met no queue,
  unless a round lost over 2 % (built, PR 963, reviewed ready to merge at `75e913092` once a flaky port test elsewhere passes). At 1 in 1 000 lost it ran about
  twice today's speed; at 1 in 100 it gained nothing, because its 2 % bound trips on a single lost packet (measured, lab).
  Tests K1–K4 decide it against `cubic-restart`. BBRv3 waits for a pacer that reads its rate (quinn's `main`, or a move).
* **Not reviewed**: RUST-CLIENT-UNDER-CUBIC (does the Rust client wait in 30 ms steps under `cubic-restart`) has not run.

## 2 · The list, gesture by gesture, against today

Model only, order of frames on the page's real code, nothing timed: `docs/design/evidence/list-every-gesture.md`, PR 951,
reviewed **ready to merge** at `f3e08467f`. Fixtures: a series of 120 frames, a window of 24, groups of 1, a round trip of
0.25 and of 4 frame-times (Tf, the time one frame takes on the link), no loss, one viewer. "Today" (what ships) is the page
asking for at most four frames at a time.

The wait at the gesture's stop, in Tf, at a round trip of 0.25 · 4 (model):

| gesture | today | whole list | only what is new | the list less what is arriving |
| --- | --- | --- | --- | --- |
| opening at 10 | 1.25 · 5 | 1.25 · 5 | 1.25 · 5 | 1.25 · 5 |
| scrolling slowly or at pace | 0 · 0 | 0 · 0 | 0 · 0 | 0 · 0 |
| scrolling fast, stop at 70 | 4.75 · 5.5 | 1.5 · 5.25 | 12.75 · 16.5 | 1.25 · 5.25 |
| run from 10 to 19 | 4.25 · 6 | 1.5 · 5.25 | 27.25 · 31 | 1.75 · 5.25 |
| short jump ahead | 4.25 · 7 | 1.25 · 5 | 20.25 · 24 | 1.25 · 5 |
| far jump | 1.25 · 5 | 1.25 · 5 | 1.25 · 5 | 1.25 · 5 |
| jumps in a row | 4.25 · 6 | 1.25 · 5 | 1.25 · 5 | 1.25 · 5 |
| return | 1.25 · 7 | 1.25 · 5 | 1.25 · 5 | 1.25 · 5 |
| a short burst back | **0 · 3** | 0.25 · 4 | 0 · 3 | 22.25 · 4 |
| a finger's rate | 4.75 · 5.5 | 1.5 · 5.25 | 14.75 · 18.5 | 1.5 · 5.25 |

**Where the whole list loses**: only the short burst back, by a quarter frame at a short round trip and a frame at a long
one, because the server moves a frame it has begun behind newer asks the reader has already left (model). Either of two
server rules removes it: leave a begun frame where it was (takes code out) or always finish it (adds code) (model). It also
costs bytes up: about 77 kbit/s at 60 Hz for a 24-frame window; on a 256 kbit/s upstream beside 4 Mbit/s down that is 30 %,
beside the acknowledgements' 32 % (derived);
on the WebSocket at a long round trip it ties rather than wins (model). **Only what is new** fails every fast gesture and
leaves frames owed that no message names again: rejected, as the owner said. **The list less what is arriving** ties the
whole list only if a begun frame is always finished; the whole list is still the simpler one (model).

**Measured, not reviewed** (LIST-BOUNDED-TRIAL; its review was running at 11:43): on one 4-core container, a 20 Mbit/s
relay, no loss, padded frames, the list was refuted by its pre-registered rule on the long-link jump (0.950 against the
0.90 bar; every arm ties that cell at about 1.0 s); it won a burst's slowest step (0.38× and 0.68× today's best) and the
refill of small frames (5 ms against 32–128); return and scroll tied. Outcome by its rules: today's messages stay.
**Not run**: LIST-GESTURES-TRIAL (the five cells of the model page's §7), LIST-PROPOSAL, LIST-IN-THE-PRODUCT-BRANCH.

## 3 · What was said before and is now corrected

Each was corrected in place, dated, on the page named; both numbers given.

| what | said | now | where |
| --- | --- | --- | --- |
| loss-based queue at the cellular median | 463 ms | 500–725 ms (CUBIC), 350–725 (NewReno) (derived) | `controllers.md`: the release can hold ~10 MB in flight, not one stream's 6 MiB |
| a 2.1 MB jump behind that queue | 652 ms | 914 ms, against 189 with no queue (derived) | the same |
| Wi-Fi queue | 221 ms | 165–240 ms (derived) | the same |
| queue CUBIC's careful start leaves | ~4 ms | 66–157 ms; the top after 23–24 s of sending (derived) | the same |
| BBRv3's probes cut at 1 % random loss | 7–9 % of rounds | 33–41 % of probes, 22–28 % in one round (derived, simulated) | the same |
| BBRv3's speed lost at 1 % | "at most 5–6 %" | not derived: between ~0 and ~40 %; a rough model 20–25 % (theory) | the same, after two reviews |
| a handover and QUIC's give-up period | a 167 ms handover inside it; ≥ 2.5 s | the data stops ~99 ms on average, under the 156 ms floor; 2.48 s (derived) | `links-and-needs.md` |
| the radio's wake | a threat to the controller | the phone's, before the request leaves: a wake's or keep-alive's | the same |
| a jump at 1 % random loss under CUBIC | ~9.8 s | ~3.1 s (derived: 16.8 Mb ÷ 5.5 Mbit/s) | CONTROLLER-DECISION's page |
| CUBIC "better on every measured cell" | yes | no: behind an 800 ms queue `bbr` was faster (above, §1) | the same, and PR 959 |
| ranked streams' cost under CUBIC | ×1.06–1.12 | ×1.06–1.08 (×1.12 was an arm not shipped) (measured) | the same |
| loss in the PR 2481 shaped-lab run | 25.5 % at the queue | 25.5 % in the network, ≈24.5 % at the queue | the same |
| BBR's ProbeRTT interval | 5 s | up to once every 10 s (draft-07; 5 s was draft-06) | `transport-conclusions.md` §1 |
| why the ranked-ask test failed under `cubic-restart` | the relay's buffer | the test's relay had no speed limit; paced, it passes (measured, behaviour) | PR 959 |
| the list on the short link's jump | halves it | a tie: A 901 / 1 038 ms, the list 899–901 (measured; the "half" was dropped packets) | `list-with-a-bound.md` |
| the bound's counter | written − sent datagrams | quinn's own unsent bytes; the old one drifted after a few MB | the same |
| the list less what is arriving | rejected | rejected only if a begun frame may pause | `list-every-gesture.md` |
| where the whole list loses | one case, the long round trip | the burst back, at both round trips | the same |

## 4 · The decisions waiting

1. **Merge PR 959 into `claude/release-v0`** (the default goes to `cubic-restart`). *Recommended: merge* (two reviews, CI
   green), and remove the automatic footer from its body. *If nothing is chosen:* the release keeps quinn's `bbr` with the
   defects of §1, and the rows that assume `cubic-restart` (RUST-CLIENT-UNDER-CUBIC) measure a default not shipped.
2. **Merge the controller pages**: PR 941 (`controllers.md`), then PR 950 and PR 955 into it, PR 939 (`controllers-in-code.md`);
   and PR 972 then PR 975 (the controller studies gathered), closing the single PRs it gathers. *Recommended: merge.*
   *If nothing:* the release's design cites these pages by PR and branch only, and the corrections of §3 stay outside it.
3. **Loosen the lab candidate's 2 % bound** (for example a floor of one packet). A new design, the owner's to ask for.
   *Recommended: not yet*: it pays only under random loss, whose share on a phone is the first unmeasured fact of §1.
   *If nothing:* the candidate stays as built, gaining nothing at 1 in 100 lost.
4. **May a frame the server has begun pause behind a newer want?** The model says it should not: leaving it where it was
   ties today and takes code out; finishing it ties too and adds code. *Recommended: leave a begun frame where it was*,
   provisional until LIST-GESTURES-TRIAL's cell 3 runs the three rules. *If nothing:* the trial runs all three and the
   question stays open; the product is unchanged.
5. **Take the list into the product, or keep today's messages.** *Recommended: keep today's messages for now* (the trial's
   pre-registered outcome), and decide after LIST-BOUNDED-TRIAL's review and LIST-GESTURES-TRIAL. *If nothing:* today's
   messages stay, which is that same outcome.

## For the owner, in plain words

The server's sender (the controller) decides how fast to send. On a phone the danger is not lost packets, which the radio
mostly hides, but a deep queue at the tower: a sender that fills it makes a jump wait up to about 0.9 s instead of 0.2 s,
and a sudden slowdown that nothing warns about. No controller handles everything. The release should go back to CUBIC
(restarted after a silence), because the BBR in our network library is broken in its code: it remembers its fastest
moment forever and ignores its own pacing. That costs something behind very deep queues and on lossy links, written in the
change; going back is one setting. Several numbers from earlier pages were wrong and are corrected, mostly upward for
CUBIC's queue and less flattering for BBRv3. For the list: sending the page's whole wanted list each time beats today's
asks on every gesture modelled but one short burst, which a small server rule fixes; sending only what is new fails, as
you said. The lab trial of the list, not yet reviewed, kept today's messages by its own rule. Five decisions are yours,
above; the first is merging PR 959.
