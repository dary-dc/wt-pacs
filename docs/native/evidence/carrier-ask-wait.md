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
carrier's, each the epoch's microseconds (`Stamps.kt`, `carrier/src/stamps.rs`), and gives them with the visit's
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

C1, C2 and C4 are out (0→1 under 1 ms; 6→7 under 1 ms; 7→9 2–5 ms with decode off). The wait is in 5→6, the frame's
bytes arriving after its first. Each arm's waits fall in steps of about 30 ms (`port`: 8.6, 19, 30–42, 57–74, 87–101;
`ws` the same steps; `wt` 10–20 with two of 20 at 28 and 44), which is the step of QUIC's probe timeout on a
loopback, its 25 ms largest acknowledgement delay and a little more (*theory*: RFC 9002 §6.2.1). *Hypothesis, to be
counted next:* datagrams dropped at a full receive buffer, recovered a probe timeout later. Both Rust endpoints, the
carrier's and the relay's, bind their sockets with the kernel's default buffer; Chromium asks for 1 MiB
([`../../rig-limits.md`](../../rig-limits.md)). Setup run 2 counts the kernel's `RcvbufErrors` around each visit.
