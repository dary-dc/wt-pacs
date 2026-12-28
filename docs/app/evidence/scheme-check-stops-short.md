# Why the scheme's check fill stops short on the iOS 27.2 simulator

Behaviour only, on GitHub's `xcode-27` runner; no time here is an iPhone's. The stalled visits' logs are read in
the row's page on `claude/work-ledger` (docs/queue/IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE/page.md): in each, the server's frames reached
the relay seconds apart, and on the scheme the page's asks of a new session also reached the relay up to 12.9 s late; the
page closes a session after 3 s without a byte (`client/transport/downloader.js` `watch`), so each such wait costs a
re-dial, and `lab/viewer/hooks.js` judges the check's fill after 60 s.

## Decision

Where the waits are, so the fix lands there (dated 2026-12-28, the row's worker, pushed before the run).

| outcome | read from | leads to |
| --- | --- | --- |
| A. an ask's `up` task starts in the carrier more than 1 s after the page made it, the app's main thread not late | `carrier/<n>.log`: `up, page at` against the line's own time | a fix row: the page's asks reach the app without one scheme request each |
| B. the app's main thread is late (`main late`) across the waits | `carrier/<n>.log` | a fix row: the carrier off the main thread |
| C. the server writes an ask's frame late (its `ask written` seconds after the relay passed the ask on), the runner's CPU near its cores | `host/server.log`, `host/cpu.log`, `host/relay.log` | the runner saturates; no product fix; the check's limit is the lab's |
| D. the server writes on time and the relay gets it late, the path's losses rising | `host/path.jsonl`, `host/udp-*.txt` | a fix row on the loopback path (the relay's socket, the server's sending) |
| E. no visit stops short in 24 | — | the cause stays unsettled at a rate under 2 in 24 on this runner; said so |

**Predictions (*theory*, written before the run).** P1: outcome A on the scheme's ask waits (a request that waits in
WebKit before the handler starts, not in the carrier); refuted if every `up` starts within 1 s of its `page at`. P2:
outcome C on the server's silences: the runner's summed CPU near its cores while the frames are late; refuted if the
server's `ask written` follows the ask within 0.5 s in a silent stretch, or the summed CPU stays under half the cores.

## Protocol

* **Fixtures.** The demo's first series `dbts_a1` (`scripts/demo-series.sh`), the product's viewer page in the shell
  (`lab/viewer-shell/ios/`) at `claude/iphone-named-buffer-link` `3081a97d01`, the series server under `--raw-quic`
  (built with `telemetry`: path samples every 250 ms, `RUST_LOG=series_server=debug` for `ask written`), the loopback
  relay. iOS 27.2 on `xcode-27`, an iPhone 16. Workflow `iphone-scheme-check-stall.yml`, `named-link.sh` with
  `ARMS=scheme-repeat`.
* **Visits.** The scheme's check visit (`check=1&trace=sawtooth`), one arm, again until two stop short or 24 have run;
  each a fresh launch with a non-persistent store.
* **Stamps added for this run only.** The page puts `at=` (its clock, Unix seconds) on its carrier dial and each `up`;
  the shell writes `Documents/carrier.log`: each carrier's start, open, `up` start, its send's completion, each record
  handed to the page, stop and end, and the app's main thread whenever a 100 ms timer fires more than 250 ms late. The
  runner: `ps` each second (`host/cpu.log`, summed and the six busiest), `netstat -s -p udp` before and after each visit.
* **Read.** Per visit that stops short, per session: the page's ask time, the carrier's `up` start, the relay's
  "from the page", the server's `ask written`, the relay's "from the server", the carrier's record; the CPU and the
  path's losses over the same seconds. A visit that answers 56 of 56 is read the same way as a control.

## Results (*measured*, run 52192452484 at `f63dc6a3f`, pushed after the protocol at `ac7176ed6`; behaviour only)

iOS 27.2 on `xcode-27` (macOS 27, 3 cores, 7 GB: `host/sysctl.txt`), an iPhone 16. Rows, logs and stamps:
[`runs/52192452484-f63dc6a3f-ios27/`](scheme-check-stops-short/runs/52192452484-f63dc6a3f-ios27/). Three visits ran: the
first answered 56 of 56 in 51 s, the second **21 of 56**, the third **18 of 56**, none inexact; two short, so the job
stopped as registered. The page's `at=` stamp is taken out again after the run (`client/` as at `3081a97d01`); the
shell's stamps stay, printing `?` for it. `host/server.log` is empty, and `ask written` was not kept, for two reasons (both shown on a cloud
container, 2026-12-28, the server and relay of this branch asked two frames): `series-server`'s own `series_server=info`
directive overrides `RUST_LOG=series_server=debug`, and the server logs to its stdout, `host/server.out`, which the job
did not keep (a miss of the protocol; the path samples stand in for it).

* **The asks were on time** (outcome A not seen). All 182 `up` tasks started in the carrier within 4 ms of the page
  making them, and all 17 dials within 8 ms. The app's main thread was late once a visit, at launch (0.4 to 1.4 s), never
  during a session. The 12.9 s wait of 52171714477's session 16 stays a single observation.
* **The path lost nothing** (outcome D refuted). In all 17 sessions the server's quinn counted 0 lost packets and 0
  congestion events, and `netstat` 0 UDP datagrams dropped for full socket buffers; the congestion window in the slow
  sessions read 0.006 to 2.67 MB (session 13's minimum, session 6's maximum).
* **The runner was as loaded in the control** (P2's load holds, but it does not tell the visits apart). The `ps`
  samples summed 175.4 to 281.2 % of the 3 cores' 300 % in the two short visits (21 samples) and **208.9 to 262.5 % in
  the 56-of-56 control** (12 samples, 1798417311 to 1798417361); in the short visits: the page's WebContent 51 to 148 %, the simulator's `diagnosticd` (two, 40 to 110 % together), `apsd`
  20 to 40 %, widget extensions; the server and relay 5 to 15 % each. The sampler, asked for one line a second, wrote 36
  in 242 s, with gaps of up to 32 s; the server's 250 ms path samples came 0.3 to 2.5 s apart. On loopback the server's
  smoothed RTT was **100 to 260 ms (median), up to 1.2 s** in the slow sessions against 5 ms in the control's long one.
  In the slow sessions (3, 5, 11, 13, 15) the server sent **0.12 to 0.17 MB/s against a cwnd/RTT of 1.9 to 3.5 MB/s**
  (*derived*: the last `sent_bytes` over the session's span; the median cwnd over the median RTT): neither the window
  nor a loss held the sender, so something held its writes or its peer's reads. That the peers are not scheduled is a
  *derivation* the control, as loaded, does not support; the server's `ask written` that would decide it was not logged.
* **Where the fill stops: the relay's whole frames under the page's 3 s rule.** In the slow sessions the server's bytes
  kept moving, about 0.15 to 0.2 MB/s (path 3: 0.11, 0.25, 0.39, 0.60, 0.71, 0.85 MB at 1.3 to 6.4 s), but the relay
  hands the page a frame only once the whole envelope is read (`lab/loopback-relay/src/main.rs` `read_envelope`), and
  a frame is about 1.2 MB. So the page heard no byte for its wait, closed the session with 0.6 to 1.1 MB of its frame
  carried, and asked the frame again on a new session, from its first byte. The wait is 3 s, doubled on each re-dial
  that heard nothing and reset once a byte is heard (`watch`'s `quietMs`): the eight sessions that delivered no frame
  closed 6.0 to 6.5 s after they opened, those that delivered one or two 3.0 to 4.5 s after their last. Second visit: sessions 4 to 7 carried 3.6 MB
  and delivered 2 frames in 33 s; third visit: eight sessions in a row delivered 0 or 1 frame each. Then the check's
  60 s ran out. Sent for each byte the page kept (*derived*, each path session's last `sent_bytes`, summed by the visit
  whose launch precedes the session's start, over the shell's `schemeBytes`): **1.14×** in the second visit (48.53 MB
  for 42.60), **1.19×** in the third (56.68 for 47.47), against **1.04×** in the control (70.27 for 67.81: QUIC's own
  overhead, the baseline).

**Verdict (scope: the iOS 27.2 simulator on one `xcode-27` runner, 3 visits, the loopback relay in front of the
server; behaviour, no iPhone's time).** *Corrected 2026-12-28 by §The relay's rule below: the whole-frame hold is one cause of the closes, not the whole one.
With bytes passed as they land, a visit still stopped short in a saturation episode, because the server's own bytes
fell under one 64 KiB message per 3 s.* The scheme's check stops short when the server's bytes slow to about 0.12 to
0.17 MB/s: the relay holds each frame until it is whole, so a frame slower than 3 s looks like a dead
session to the page, which drops the bytes already carried and starts the frame over, until the 60 s give-up. The
scheme's link to the page is not where it waits. Why the bytes slow is not settled by this run (the control ran at the same
load, 208.9 to 262.5 %, at full speed): §Why the bytes slow reads it from the server's write times. The whole-frame
hold is the relay's, and the app's native part, which the relay stands in for, must not copy it: it is fixed by a row
of its own (the relay hands the page each frame's bytes as they land, one frame at a time on the socket). Likely the
same cause, not read: the ws arm's silences in 52171714477 and the iOS 18.6 fill in `docs/native/evidence/viewer-in-app-shell.md`
that stopped at 51 of 56, both behind the same relay.

## Why the bytes slow (protocol, 2026-12-28, the review's fix row's worker, pushed before the run)

**Decision.** Whether the second cause, the server's bytes at 0.12 to 0.17 MB/s with cwnd/RTT at 1.9 to 3.5 MB/s, is in
the server (it gets its fix row and review, or the reason none is due) or between its write and the relay's read (read
next from the relay's per-read times). Flow control is ruled out by the source: the relay grants 6 MB a stream and 15 MB
the connection (`client/native/src/transport.rs` `Windows`), five frames.

| outcome | read from | leads to |
| --- | --- | --- |
| W. writes late: in slow sessions an ask's `ask written` more than 1 s after the relay passed the ask on, in the control's sessions within 0.1 s | `host/server.out`, `host/relay.log` | the server: its fix row and review, or why none is due |
| S. writes on time, bytes leave slowly: `ask written` within 0.5 s, the path's `sent_bytes` under 0.3 MB/s while cwnd/RTT is over 1 MB/s | `host/path.jsonl`, `host/server.out` | the server's sending after its write (its QUIC task), read with the server's sample gaps; fix row or why none |
| R. writes on time and `sent_bytes` rises at over 1 MB/s, while the relay's head of the frame comes over 1 s after `ask written` or its whole frame later than 1.2 MB at that rate | `host/relay.log` (`head of frame`), `host/path.jsonl` | the relay's reading or the loopback: the relay's per-read times next |
| E. no visit stops short in 24 | — | unsettled at a rate under 2 in 24; said so |

**Predictions (*theory*).** P3: outcome S, the server process scheduled late on a loaded runner: its 250 ms path
samples came 0.3 to 2.5 s apart in the slow sessions (median 0.59 to 1.02 s) against 0.28 s in the control's long one
(*derived*, run 52192452484). Refuted if the slow sessions' samples come within 0.4 s as the control's do, or if W or R
is seen.

**Protocol.** The job of §Protocol, unchanged but for two stamps: the job's log directive
`RUST_LOG=series_server::transport::link=debug` (the more specific target wins over the server's own
`series_server=info`, so `ask written` is logged with its time; the product is not changed; the server logs to its
stdout, which `serve.sh` writes to `host/server.out`, so the job now keeps that file), and the relay's
`head of frame <n>` when it has read a frame's head (`lab/loopback-relay`, a lab tool). Visits until two stop short or
24 run. Read per slow session: the relay's ask, the server's `ask written`, the path's `sent_bytes` over time, the
relay's head and whole frame; the same for the control's sessions; the runner's summed CPU over the same seconds.

## The relay's rule: bytes as they land (protocol, 2026-12-28, the fix row's worker, pushed before the run)

**The rule for the app's native part** (and the relay that stands in for it): each frame's bytes go to the page as they
are read from the server, 64 KiB at a time (the grain `docs/WIRE.md` §The WebSocket mapping gives the server's own
messages), one frame at a time on the page's socket: a frame that begins later waits, whole or not, until the frame
ahead is finished. A stream that ends inside a frame closes the page's socket, since the page cannot resynchronise a
byte stream a frame short. Fixed in `lab/loopback-relay/src/main.rs` (`frames`, `write_to_page`), which drops the
whole-envelope read; a frame queued behind another is still read into memory as before, so its unread bytes do not hold
the connection's receive window. Tests: a frame whose second half is held reaches the page's socket before it is whole;
two frames on two streams never interleave; a frame cut short closes the socket. Mutated: the whole-envelope read put
back fails all three; each 64 KiB queued as its own item fails the second.

**Decision.** Does the relay's rule end the short visits on the saturated runner, so the earlier verdict's cause stands?

| outcome | leads to |
| --- | --- |
| F. without the fix visits stop short and with it none or far fewer do, its sessions no longer closed with a frame in flight | the cause stands; the rule above is the native part's; the earlier "stopped short" lines point here |
| G. both arms stop short alike | the whole-frame hold was not the cause; the verdict is corrected in place and a cause row appended |
| H. neither arm stops short in 24 | the runner did not saturate; the rule stands on its tests alone, said so |

**Prediction (*theory*).** P4: outcome F: with the fix, no session is closed with a frame in flight while the server's
bytes still move, so short visits fall to those of a server truly silent 3 s; refuted if the fix's arm has as many
short visits, or as many sessions closed with a frame in flight, as the other.

**Protocol.** Fixtures as above (the same series, shell, server, runner and simulator), the shell's tree at this
branch. Two relay builds: *with*, this branch; *without*, the same code with the whole-envelope read put back
(`lab/loopback-relay/whole-envelope.patch`, amended before any run from `main.rs` at `94f45a5edf`, which logs a frame
only once whole and so could not be counted alike); the page sees whole frames from it, as from `94f45a5edf`. Visits in pairs, one per arm, each pair's order drawn by seed `20261228 + pair`; the relay
restarted with the visit's build before each visit, its log one file a visit. The scheme's check visit as above,
`ARMS=relay-pair` in `named-link.sh`; stop after the pair in which the fourth short visit lands, or after 24 visits.
Counted per arm (`lab/viewer-shell/ios/relay_pair_table.py`): visits, short visits (under 56 of 56), sessions, and
sessions closed with a frame in flight (the relay logged a frame's head and not its last byte to the page before
the session ended). In this run's logs `from the server: frame` marks the head; merged with §Why the bytes slow, the
relay logs `head of frame` there and `from the server: frame` once the frame is read whole, and the scripts read either). Behaviour only; no iPhone's time.

### Results (*measured*, run 52198496693 at `ea28b7ced`, protocol pushed at `2739a57a5e`; behaviour only)

Same runner kind and simulator as above, 24 visits (12 pairs, all run). Rows, per-visit relay logs, path samples and the
two scripts that derive the figures below: [`runs/52198496693-ea28b7ced-relay-pair/`](scheme-check-stops-short/runs/52198496693-ea28b7ced-relay-pair/).
A first run, 52196300834, ran no visit: macOS's bash 3.2 refused the loop's count (fixed at `ea28b7ced`; a miss).
Not taken this run: the `ps` sampler and `netstat` counters (the `scheme-repeat` mode's only, a miss); the path
samples' loopback RTT stands in for the runner's load.

| arm | visits | short (received of 56) | sessions | closed with a frame in flight | frames over 3 s from head to last byte, delivered |
| --- | --- | --- | --- | --- | --- |
| with (bytes as they land) | 12 | **1** (visit 19: 3) | 24 | 12 | **8** (3.1 to 17.3 s, 7 in visit 19) |
| without (whole envelope) | 12 | **1** (visit 20: 41) | 22 | 10 | **1** (3.5 s) |

* **The two short visits are one episode.** Visits 19 and 20 ran back to back (01:16 to 01:22 UTC). The server's
  smoothed loopback RTT there was 111 and 65 ms (median), up to 2.4 and 3.2 s; in the other 22 visits it was 1 to
  44 ms (median), never over 0.6 s. Every other visit answered 56 of 56 in 22 to 47 s, none inexact.
* **The fix does what it is for.** With it, a frame moving slower than 3 s no longer looks dead: 8 frames took 3.1 to
  17.3 s from head to last byte and finished on a live session. Without it, one did (3.5 s, under a doubled wait).
* **In the episode the server itself went quiet.** In visit 19 (with), 7 of 8 closes came after the server had sent
  6 to 94 kB in the 3 s before the close (`closes.py`, all sessions' `sent_bytes`). That is about one 64 KiB message,
  or under one, the grain at which the relay passes bytes on. In visit 20 (without), 5 of 8 closes followed 0 to
  44 kB. Its other three followed 0.9 to 2.8 MB, sent while the relay held the frame whole: the hold this fix
  removes.
* **Not read:** visit 19's first close came after 276 kB in 3 s with one frame in flight, so its bytes stopped
  somewhere between the relay and the page's count (the shell's carrier, or the page's worker run late).
  Sessions closed at about 3 s with frames in flight in six fast visits of both arms (2, 4, 10, 22; 15, 24), each
  still 56 of 56.
* **Sent for each byte the shell carried** (*derived*: the path samples' `sent_bytes` over the shell's `schemeBytes`):
  1.02 to 1.09× in the full visits, 1.06× in visit 19 (30.9 MB for 29.2), 1.14× in visit 20 (66.0 for 57.9).

**Verdict (scope: the iOS 27.2 simulator on one `xcode-27` runner, 24 paired visits, one saturation episode; behaviour,
no iPhone's time).** Outcome G by the count: one short visit in each arm, so P4 is refuted. The fix does not end the
short visits on this runner. By mechanism the earlier cause is only half right. The relay's whole-frame hold did make
slow frames look dead, and the fix ends that (8 slow frames kept against 1). But in a saturation episode the server's
own bytes fall under about 64 KiB per 3 s, and the page closes the session whatever the relay does. The rule for the
app's native part stands on its tests and on this mechanism: bytes as they land, one frame at a time. What slows the
server's bytes is the open question, and IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE-FIX reads it from the server's write
times. No further row comes from this run.
