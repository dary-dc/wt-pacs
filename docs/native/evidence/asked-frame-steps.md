# Why does a frame asked alone arrive in ~30 ms steps at the Rust QUIC client?

Pre-registered 2026-12-26 by the session that builds the counts, before the setup run; fixtures and limits: §Limits.
The steps it explains: [`carrier-ask-wait.md`](carrier-ask-wait.md) §Results and §Verdict (run 51869147039, one
emulator): of a frame asked alone after 300 ms idle, the wait is its bytes arriving after its first (hop 5→6), 17–28
ms decode off, in steps of about 30 ms; the relay behind `ws`, the same Rust client, steps as often (46 of 100 asks
over 25 ms), Chromium's client seldom (5 of 100). The device-wide `RcvbufErrors` there are the fills' and say neither
which socket nor which ask.

## The decision

| outcome | leads to |
| --- | --- |
| the steps are datagrams the Rust client's socket drops, recovered at the server's probe timeout | the simplest change that stops them (the server's sends to a receiver behind first; else the client's read: its batch, its thread), measured by [`ring-fewer-notices.md`](ring-fewer-notices.md)'s protocol |
| they are not | the step named at its source from the server's own counts, and its change |

## What is read: each ask's losses at both ends

Every ask of `lab/link-total-cost/page.js` (20 a visit, each after 300 ms idle) owns the window from its post to the
next ask's post (the last: its receipt and a pause). `lab/link-total-cost/losses.py` reads, inside each window:

* **The server's counts for the visit's connection**: quinn's `lost_packets`, `lost_bytes`, `congestion_events`,
  `sent_packets` and the bytes sent, from the server's path samples (its `telemetry` build, every 50 ms, quinn's floor
  in it: `WTPACS_PATH_TELEMETRY_MS`), the last sample before each edge. The connection is the one that sent most over
  the visit's asks. quinn counts no probe timeout: a tail lost and probed shows as lost packets with no loss before
  the tail (*theory*, quinn-proto 0.11.19's `detect_lost_packets`).
* **The carrier's own socket** (`port`, `shared`, `journal`): its `SO_MEMINFO` drop count carried by each Rust stamp
  (`carrier/src/stamps.rs`), from the ask written (hop 4) to the frame whole (hop 6).
* **Every UDP socket on the device**: `/proc/net/udp`'s per-socket `drops`, read every 50 ms (`android.sh`), classed
  by its addresses and uid: the server's (port 4433), the relay's (the shell's uid), the app's connected to 4433
  (Chromium's QUIC), the app's unconnected (the carrier's).

An ask is **in a step** when its wait is over its decode's fastest tenth, every arm's together, by 15 ms (half the
step); a **visit is in steps** when over half its asks are. Bytes are quoted as sent for each byte needed.

## Predictions (*theory*, before the run)

* P1: of the asks in a step, at least 8 in 10 hold a loss in the server's counts; of the fast asks, at most 2 in 10.
  *Refuted* if fewer stepped asks hold one: the step is then not a loss.
* P2: where P1 holds, the stepped asks' drops are the receiving socket's own: the carrier's (`SO_MEMINFO` and
  `/proc/net/udp` agreeing) in the carrier arms, the relay's in `ws`. *Refuted* if the server loses packets that no
  receiving socket dropped (then the loss is on the server's side or the emulator's).
* P3: `wt` steps less because Chromium's socket drops less in the asks, its buffer the same 256 KiB. *Refuted* if
  `wt`'s asks drop as often as the others' and still step less (then its client recovers sooner).
* P4: a stepped ask sends over 1.05× for each byte needed, a fast one about 1.00×.

## Limits, stated before the runs

One GitHub ubuntu-24.04 runner, its android-36 x86_64 emulator (swiftshader, 4 GiB, `rmem_max` 262 144), the
Chromium snapshot's WebView `ring-fewer-notices.yml` names, the demo's first set `dbts_a1`; server and relay on the
emulator, a loopback between them and the client. The setup run is one round of 256 MiB a visit, every arm:
behaviour and order only. No time here is a phone's, and no loss on this loopback is a Wi-Fi's. The path samples
and the socket reads stay in the build the protocol reruns: a sample each 50 ms a connection, a `getsockopt` a stamp,
a `cat` each 50 ms on the device.
