# Where does a frame asked alone wait in the app's carrier?

Pre-registered 2026-12-25 by the session that builds the stamps, before the setup run; fixtures and limits: §Limits.
The wait it explains: [`ring-fewer-notices.md`](ring-fewer-notices.md) §Results (run 51858124745, decode off): a frame
asked alone after a 300 ms pause waits a median 55 ms (`port`), 71 (`shared`), 67 (`journal`) against 24 over the
local socket (`ws`) and 20 over the page's own WebTransport (`wt`). The relay behind `ws` runs the same Rust QUIC
stack as the carrier (`native-client`), so the extra is in the carrier or its hand-overs (*derived*).

## The decision

| outcome | leads to |
| --- | --- |
| through the carrier, the asked frame comes no later than over the socket (that page's rule: the median over rounds of each visit's median wait at most `ws`'s × 1.10, or + 1 ms where that is more) | `journal` meets both halves of that page's rule and its verdict loses *provisional* |
| it does not | the hop that holds it named at its source and counted, and that verdict stays the second outcome |

## What is read: one ask's hops

Every ask of `lab/link-total-cost/page.js` (20 a visit, each after 300 ms idle) records its start on the page's clock
(`performance.timeOrigin + now()`, epoch ms). The shell keeps the latest 4096 stamps of its own hops and of the
carrier's, each the epoch's microseconds (`Stamps.kt`, `lab/viewer-shell/android/carrier/src/stamps.rs`), and gives them with the visit's
result. `lab/link-total-cost/stamps.py` takes, inside each ask's own window, the first stamp of each hop after the hop
before:

| # | hop | stamped where |
| --- | --- | --- |
| 0 | the page's post | `page.js`, the main thread's `requestFrame`; the hop to the downloader's worker is in hop 1 and in every arm |
| 1 | the shell's `onMessage` | `Carrier.kt`, the session port's callback, before `Native.send` |
| 2 | `Native.send` | `Session::send`, entered |
| 3 | heard | the session's task takes the ask off its channel |
| 4 | written | the control stream's `write_all` returned |
| 5 | first byte | the envelope's head read off its stream |
| 6 | whole told | the last notice or record queued for the shell, or the envelope's bytes |
| 7 | next | `Native.next` returned, the carrier thread |
| 8 | posted | `port.postMessage` returned |
| 9 | the page's receipt | `page.js`, the ask resolved |

The hops telescope, so they sum to the wait (*derived*); a post the page did not need (`journal`'s reader awake when
the end is recorded) leaves 7 and 8 out. Hops 0→1 and 8→9 pair the page's clock with the epoch's read once against
the monotonic one (`Stamps.kt`): their split carries that pairing's error, their sum does not.

## Candidates and what rules each in or out (*theory*, before the run)

* C1, the ask delivered on the app's UI thread (`setWebMessageCallback` with no handler): in if 0→1 is over 2 ms.
* C2, `Native.next`'s `block_on` on the two-thread runtime: in if 6→7 is over 2 ms.
* C3, QUIC's window after the idle: in if 4→6, the server and the wire, is over `ws`'s whole wait less 2 ms.
* C4, Chromium's UI-thread hop of each post: in if 7→9 is over 2 ms.
* Any other hop over 2 ms is named as found. The median over the asks of each visit, then over the visits.

## Limits, stated before the runs

One GitHub ubuntu-24.04 runner, its android-36 x86_64 emulator (swiftshader, 4 GiB), the Chromium snapshot's WebView
`ring-fewer-notices.yml` names, the demo's first set `dbts_a1`; server and relay on the emulator. The setup run is one
round of 256 MiB a visit, every arm (`wt`, `shared` beside the brief's `ws`, `port`, `journal`): behaviour and order
only. No time here is a phone's. The stamps stay in the build the protocol reruns: a clock read and a store a hop.

## Setup run 1 (behaviour and order only)

Run 51866275263 at `2670fd05b`: one round, 256 MiB a visit, every arm, 20 asks each, every ask stamped through the
carrier, every ask's hops summing to its wait, none out of order. Hop 6 was stamped there after its message was
queued, so 6→7 is short by that send; fixed for the next run. Rows:
[`run-51866275263-2670fd05b/`](carrier-ask-wait/run-51866275263-2670fd05b/) (`stamps.jsonl`, `stamps-verdict.json`).

Decode off, medians of 20 asks, ms (*measured*, one visit an arm):

| arm | wait | 0→1 | 1→4 | 4→5 | 5→6 first byte to whole | 6→9 |
| --- | --- | --- | --- | --- | --- | --- |
| `wt` | 16.0 | | | | | |
| `ws` | 42.9 | | | | | |
| `port` | 41.8 | 0.9 | 0.08 | 1.5 | 30.2 | 4.5 |
| `shared` | 58.1 | 1.0 | 0.13 | 1.9 | 50.3 | 4.0 |
| `journal` | 64.2 | 0.9 | 0.09 | 0.8 | 59.4 | 2.0 |

C1 and C2 are out (0→1 under 1 ms; 6→7 under 1 ms). C4 is in by its rule, small: 7→9 is 2–5 ms with decode off.
The wait is in 5→6, the frame's bytes arriving after its first. Each arm's waits fall in steps of about 30 ms (`port`: 8.6, 19, 30–42, 57–74, 87–101;
`ws` the same steps; `wt` 10–20 with two of 20 at 28 and 44), which is the step of QUIC's probe timeout on a
loopback (*theory*): "PTO = smoothed_rtt + max(4*rttvar, kGranularity) + max_ack_delay" (RFC 9002 §6.2.1), and
for `max_ack_delay` "If this value is absent, a default of 25 milliseconds is assumed" (RFC 9000 §18.2). *Hypothesis, to be
counted next:* datagrams dropped at a full receive buffer, recovered a probe timeout later. Both Rust endpoints, the
carrier's and the relay's, bind their sockets with the kernel's default buffer; Chromium asks for 1 MiB
([`../../rig-limits.md`](../../rig-limits.md)). Setup run 2 counts the kernel's `RcvbufErrors` around each visit.

## The change (this branch's)

The simplest form that removes the hop if the hypothesis holds: one way to make a client endpoint,
`native_client::transport::endpoint`, binding its socket with Chromium's 1 MiB receive buffer (`RECEIVE_BUFFER`; the
kernel caps it at `net.core.rmem_max`), used by native-client's own dial, the carrier and the relay. It removes the
two copies of `Endpoint::client` that took the kernel's default. The relay is changed with the carrier on purpose: the
two then run one stack, so what is left between `ws` and the carrier arms is their hand-overs. *Tested:* the socket
reads back twice the buffer asked, capped (`the_client_socket_holds_what_chromium_s_does`); with the default buffer
asked it fails (mutant caught).

## Predictions for the rerun (*theory*, pushed with the change, before the counted run)

* Q1: the drops a visit (`RcvbufErrors`) of the carrier arms and `ws` fall to under a tenth of setup run 2's.
  *Refuted* if not.
* Q2: 5→6 falls under 5 ms (median of each visit's median), and no arm's waits keep the ~30 ms steps. *Refuted* if not.
* Q3: `journal`'s asked frame meets the rule of `ring-fewer-notices.md` against `ws`, decode off and on. *Refuted*
  if later.
* Q4: the processor time a GiB moves under 5 % in any arm (the buffer is memory, not work). *Refuted* if more.

The counted run is `ring-fewer-notices.md`'s protocol as written: five arms interleaved by its seed, five rounds,
1 GiB a visit, decode off then on, `ring-fewer-notices.yml` on a push without `[setup]`.

## Setup run 2 (behaviour and order only)

Run 51868796163 at `f4e4b720f`, as run 1 with the drops read and hop 6 stamped as the last byte lands; every ask
stamped, every sum its wait, none out of order. Rows:
[`run-51868796163-f4e4b720f/`](carrier-ask-wait/run-51868796163-f4e4b720f/).

* *Measured:* the emulator's `net.core.rmem_default` is 229 376 and `rmem_max` 262 144. Chromium's 1 MiB and this
  branch's are both capped at 256 KiB there: the change above gives the Rust sockets 14 % more buffer on this
  emulator, not four times. Q1 and Q2 are expected refuted on this fixture (*derived*, before the counted run).
* *Measured:* `RcvbufErrors` a visit of 256 MiB, every socket on the device: `wt` 184 880 and 30 868 (decode off, on),
  `ws` 12 216 and 10 923, `port` 29 276 and 30 556, `shared` 20 432 and 29 026, `journal` 23 443 and 26 425. They are
  the fills' more than the asks'; counted over the whole device they do not say which socket, nor which ask.
* *Measured:* the steps are every arm's, `wt`'s too this time (median 29.5 ms, decode off; 10 of 20 asks over 25 ms,
  against 3 of 20 in run 1). Asks over 50 ms, decode off, runs 1 and 2: `wt` 0 and 2 of 20, `ws` 8 and 8, `port` 9
  and 12, `shared` 12 and 11, `journal` 11 and 14.

So the wait is not the carrier's alone: the asked frame's bytes arrive in steps through every receiver on this
emulator, Chromium's fewest, the carrier's most. Theory names the step a loss recovered at the server's probe timeout;
what is not yet counted is which socket drops in the asks, and the server's count of lost packets and timeouts there.

## Results, 2026-12-26 (*measured*: the counted run, arms interleaved on one runner)

Run 51869147039 at `5f37b515c` (the change in; its predictions pushed with it): `ring-fewer-notices.md`'s protocol as
written, five arms, five rounds, 1 GiB a visit, 50 visits, **no miss**, all 600 carrier asks stamped, every sum its
wait, none out of order. Fixtures as §Limits, WebView 162.0.8232.0, `rmem_max` 262 144. Rows:
[`../ring-fewer-notices/run-51869147039-5f37b515c/`](ring-fewer-notices/run-51869147039-5f37b515c/) (`stamps.jsonl`,
`stamps-verdict.json` beside `wakes.jsonl`). This runner was about twice as fast as run 51858124745's (`ws` 6.3 s a
GiB against 12.1): no time here is compared with that run's.

Each visit's median of its 20 asks, then the median over the five visits, ms:

| arm, decode | wait | 0→1 | 1→4 | 4→5 | 5→6 | 6→7 | 6→9 | asks over 25 ms, of 100 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `wt` off | 9.3 [8.4–9.6] | | | | | | | 5 |
| `ws` off | 10.8 [9.0–34.8] | | | | | | | 46 |
| `port` off | 21.3 [8.2–35.2] | 0.73 | 0.06 | 0.73 | 17.2 | 0.49 | 2.8 | 52 |
| `shared` off | 31.7 [6.7–40.5] | 0.67 | 0.07 | 0.68 | 28.5 | 0.03 | 1.1 | 55 |
| `journal` off | 24.2 [5.5–33.5] | 0.69 | 0.07 | 0.73 | 21.4 | 0.02 | 1.0 | 44 |
| `wt` on | 21.5 [19.4–49.0] | | | | | | | 31 |
| `ws` on | 21.5 [18.0–23.4] | | | | | | | 35 |
| `port` on | 23.1 [20.4–51.6] | 0.77 | 0.07 | 0.81 | 2.8 | 0.52 | 14.0 | 53 |
| `shared` on | 21.7 [18.5–42.0] | 0.76 | 0.07 | 0.88 | 4.6 | 0.04 | 11.9 | 45 |
| `journal` on | 32.3 [20.9–44.0] | 0.73 | 0.07 | 0.80 | 17.1 | 0.01 | 11.4 | 49 |

[range] is the five visits'. A visit's asks mostly keep one mode: fast (5–10 ms decode off) or in ~30 ms steps, so its
median falls on one or the other (`ws` decode off: 9.0, 9.2, 10.8, 33.5, 34.8; `journal`: 5.5, 6.0, 24.2, 32.3, 33.5).
With decode on, 6→9 holds the decode, which the page does before the ask resolves, in every arm.

Candidates: **C1 out** (0→1 0.7 ms), **C2 out** (6→7 under 0.6 ms), **C4 in, small** (6→9 2.8 ms for `port` with
decode off, 1 ms for the journal), **C3 in with decode off**: 5→6 is the wait, 17–28 ms in
every carrier arm against `ws`'s whole wait less 2 ms (8.8); with decode on it is not in by the rule (2.8–17.1
against 19.5), the decode then taking its share. Every other hop is under 1 ms.

Predictions: **Q1 refuted** (`RcvbufErrors` 50–80 thousand a 1 GiB visit in the carrier arms, 23–38 thousand in `ws`,
40–380 thousand in `wt`; none fell). **Q2 refuted** (5→6 17–28 ms decode off; the steps stay). **Q3 refuted**:
`journal` 24.2 ms against the bound 11.8 decode off, 32.3 against 23.7 on. **Q4 not judged**: the run before ran on a
slower runner, so no interleaved arm without the change exists.

## Verdict (one emulator, WebView 162; one runner)

The second outcome. The hop that holds the asked frame is 5→6: the frame's bytes arriving, after its first, at the
Rust QUIC client, in steps of about 30 ms. It is not the carrier's hand-overs: the page to the shell, the shell to
Rust, the control stream's write, and the way back to the page are each under 1 ms, but for the post back to the page
(2.8 ms on the port). The relay behind the local socket runs the same client and shows the same steps (46 of 100 asks
over 25 ms against the carrier arms' 44–55); Chromium's own client shows them far less (5 of 100). Which visit falls
into steps decides most of an arm's median, so five visits do not separate `ws` from the carrier arms by the rule's
10 %. The source of the step is not yet counted: *theory* names a loss at a full receive buffer recovered at the
server's probe timeout; the device-wide drops are the fills' and say neither which socket nor which ask. The 1 MiB
buffer, Chromium's, is capped at 256 KiB here and did not remove it. The follow-up row counts the loss per ask at
both ends and takes the simplest change that stops it. *Counted 2026-12-26* ([`asked-frame-steps.md`](asked-frame-steps.md)):
every loss is the receiving socket's drop, sent too fast by the server's `bbr`; its loss bound removes the steps.

## In plain words, for the owner

We timed one frame asked on its own at every step of its way through the app. The app's own steps (the page handing
the request to the app, the app handing it to the network part, and the frame handed back) take under a millisecond
each, so the app's plumbing is not what makes the frame late. The time goes in the network part receiving the frame's
bytes: some frames arrive in a few milliseconds, others wait about 30, 60 or 90 ms, in steps. The same happens behind
the local socket, which uses the same network code, and much less in the browser's own network code. Giving the
network part the browser's larger receive buffer did not help, because this test phone caps the buffer. The next row
finds where the bytes are lost and the smallest change that stops it; until then the shared-memory recommendation
stays provisional.
