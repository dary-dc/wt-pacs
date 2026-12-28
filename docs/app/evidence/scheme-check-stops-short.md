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
  whose launch precedes the session's start, over the shell's `schemeBytes`, the bytes the page took, which counts a
  frame passed twice twice; not over the series' 67.81 MB, which a visit stopped short never reached): **1.14×** in the second visit (48.53 MB
  for 42.60), **1.19×** in the third (56.68 for 47.47), against **1.04×** in the control (70.27 for 67.81: QUIC's own
  overhead, the baseline).

**Verdict (scope: the iOS 27.2 simulator on one `xcode-27` runner, 3 visits, the loopback relay in front of the
server; behaviour, no iPhone's time).** *Corrected 2026-12-28 by §The relay's rule below: the whole-frame hold is one cause of the closes, not the whole one.
With bytes passed as they land, a visit still stopped short in a saturation episode, because the server's own bytes
fell under one 64 KiB message per 3 s.* The scheme's check stops short when the server's bytes slow to about 0.12 to
0.17 MB/s: the relay holds each frame until it is whole, so a frame slower than 3 s looks like a dead
session to the page, which drops the bytes already carried and starts the frame over, until the 60 s give-up. The
scheme's link to the page is not where it waits. Why the bytes slow is not settled by this run (the control ran at the same
load, 208.9 to 262.5 %, at full speed): §Why the bytes slow reads it from the server's write times, and §Slow sessions by the server's write times: results finds the runner's stalls (provisional). The whole-frame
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

## Why the bytes slow: results (*measured*, run 52200230052 at `524dc72cf`, after the protocol at `e8d1e4ba84`; behaviour only)

Fixtures as §Protocol: `dbts_a1`, iOS 27.2 on one `xcode-27` runner (3 cores), the loopback relay; the page as at
`3081a97d01`. Rows, logs and stamps: [`runs/52200230052-524dc72cf-ios27/`](scheme-check-stops-short/runs/52200230052-524dc72cf-ios27/),
the server's log in `host/server.out` (1 258 `ask written`).

* **Outcome E: no visit stopped short in 24.** Every visit answered 56 of 56, none inexact, in 30 to 79 s. The runner
  was as loaded as in the short visits: the `ps` samples summed 100 to 306 % (median 225 %, 282 samples).
* ~~**No slow session to read.**~~ *Corrected 2026-12-28 (the review's second fix row): visit 9 holds one, read below.*
  The 25 path sessions that carried frames ran at 1.5 to 3.8 MB/s over their whole span (*derived*, last
  `sent_bytes` over the span), which hides a slow stretch; one more carried a single frame and idled. The server's
  path samples came a median ~~259 to 336 ms~~ **259 to 525 ms** apart (525 ms in visit 9's path session 8, 259 to
  336 ms in the others), against 0.59 to 1.02 s in 52192452484's slow sessions.
* **Visit 9's stall, read per the protocol** (*measured* from `host/relay.log`, `host/path.jsonl`, `host/server.out`,
  `host/cpu.log`; times are the logs' Unix seconds, 1798421xxx). Path session 8, the relay's session 9:
  * the relay passed the fill's frames 0 to 6 to the page by 415.780 and frame 7 at 416.348, then **nothing for
    3.05 s** until the page closed the session at 419.403 (its 3 s rule); the page redialled (relay sessions 10 and
    11, "opening ask none") and the visit ended whole, 56 of 56;
  * the page asked frames 6, 7, 8, 9 at 416.130 and 17, 15 by 416.473. Frame 6 had reached the page at 415.780,
    0.35 s before its ask. The server's `ask written frame=6` came at 416.644, **0.51 s** after the ask; no `ask
    written` for 7, 8, 9, 15 or 17 before the close. The relay read frame 8's head (the fill's) at 416.349 and frame
    6's again at 417.115; neither frame was whole at the close;
  * `sent_bytes` rose 11.28 to 12.14 MB from t = 1.52 s to 4.62 s: **0.28 MB/s for 3.1 s**, 0.86 MB, under one
    frame's 1.21 MB (the series' 67.81 MB over 56), against 9.46 MB by t = 0.63 s; the session's whole-span rate is
    2.63 MB/s. Inside the window cwnd 0.31 to 0.40 MB at RTT 45 to 249 ms, cwnd/RTT **1.2 to 6.8 MB/s**; 0 packets
    lost, 0 congestion events;
  * the server's 250 ms samples inside the window came **1.13, 0.59 and 1.38 s** apart, against 0.25, 0.46 and
    0.42 s in the session's first second;
  * the runner's `ps` took no sample inside the window: the last two before it (at 413 and 414) summed 179.4 and
    194.6 %, the next came at 441. The runner's CPU over the stall is not read.

  Against the table (*derived*): ~~not W (0.51 s, under its 1 s); **S at its edge** (writes begun 0.51 s after the ask,
  against S's 0.5 s; bytes at 0.28 MB/s while cwnd/RTT is over 1 MB/s)~~ **W** (*corrected 2026-12-28, B1:* frame 6's
  0.51 s aside, the asks for 7, 8, 9, 15 and 17 were not written in the 2.9 to 3.3 s to the close, over W's 1 s); not R (the bytes did not rise at over 1 MB/s).
  P3's signature is there (the window's samples over 0.5 s apart while the session's first second kept 0.25 to
  0.46 s); P3 is not refuted. **n = 1: not a verdict.** W's premise that the control's writes begin within 0.1 s
  does not hold in this run: ~~over all 1 260 asks matched to their first `ask written`, a median 0.29 s, 445 over
  0.5 s, up to 4.4 s~~ *corrected 2026-12-28 (the write-times review's fix row):* of the relay's 1 263 asks, 1 260
  are matched to the first `ask written` of the same frame within 5 s, a median 0.29 s, 445 over 0.5 s, up to 4.42 s;
  3 are unmatched in that window: relay session 20's frames 6 and 5, written 5.17 and 5.71 s later, and session 9's
  frame 7, not until 45.3 s (*derived*; the stamp is logged as the server takes the ask up, before its bytes). The
  server's log names no session, so the match is by frame across sessions: session 9's 4.1 to 4.4 s are likely
  another session's writes of the same frames. So the 0.51 s is not this session's alone. In the same visit's next session (relay session 10, 48 asks) the median is
  0.04 s, up to 0.80 s.

  *Theory, not shown by the rows:* the frame the server began again was one the page already had, and the server
  ranks every ask above every fill (`link.rs` `Media`), so the duplicate's 1.2 MB may have gone ahead of the fill's
  frame 8, which the page was waiting on, under the relay's whole-frame hold. The rows show only that frame 8's head
  reached the relay 0.77 s before the duplicate's head and that 0.86 MB left in the window, too few for either
  frame whole; the order of their bytes on the wire is not logged. If the theory holds, the frames sent twice and
  the slow bytes meet here.
* **Run 52195231955, not counted** (at `01ec13a037`, the page unstamped, the same job before this protocol, no
  server log kept; rows and logs: [`runs/52195231955-01ec13a03-ios27/`](scheme-check-stops-short/runs/52195231955-01ec13a03-ios27/)): 1 visit short in 24 (visit 7, 55 of 56 at its 300 s deadline), and slow sessions in visits 3, 7
  and 11 (0.01 to 0.15 MB/s), two of those visits whole; the `ps` samples summed 124 to 302 % (median 224 %).
  So the slow bytes recur on an unstamped page, rarer than the stops counted in 52192452484 (2 of 3).
* **A second waste, seen on the way: frames sent twice.** In each of the 24 visits the relay passed the page 1 to 12
  frames (median 8) twice, and the server sent **1.07× to 1.25× (median 1.18×)** the series' 67.81 MB (*derived*, each
  path session's last `sent_bytes` by its visit); over the shell's `schemeBytes` (68.87 to 82.96 MB, a frame passed
  twice counted twice) the same bytes read 1.02× to 1.05×, which hides the duplicates. In the relay's log the page asks frames that the fill it opened
  (`stream_frames 0..55`) already has in flight (frame 2's head at 1798421125.499, the page's ask for it at .683), and
  the server writes them again (§An ask during a fill in [`WIRE.md`](../../WIRE.md)). Its cause, page or server, is
  read by a row of its own.

**Verdict (scope: as above, 24 visits plus one uncounted run of 24; behaviour, no iPhone's time).** Why the server's
bytes slowed in 52192452484 is **not settled**: at the same load, ~~24 visits brought no slow session to read~~ 24
visits brought one stall to read (visit 9, corrected 2026-12-28), outcome ~~S at its edge~~ W (corrected 2026-12-28, B1) with P3's late samples, n = 1,
and the uncounted run's slow sessions came without the server's write times. The earlier "the saturation is the runner's
and has no product fix" is withdrawn; the load alone does not make the bytes slow. The whole-frame hold stands, and
its fix (the relay hands the page each frame's bytes as they land) is unchanged. The slow bytes are read next by a
row that counts slow sessions, not stops, with the server's write times kept. *2026-12-28:* that row found them common, inside the runner's stalls (§Slow sessions by the server's write times: results).

## Slow sessions by the server's write times (protocol, 2026-12-28, pushed before the run)

**Decision.** As §Why the bytes slow: whether the server's slow bytes are in the server (W or S: its fix row and review,
or why none is due) or after its write (R: the relay's per-read times next). Counted by slow sessions, not stops.

**A slow session** is a path session whose `sent_bytes` rises under 0.3 MB/s (10⁶ bytes) over a window longer than 3 s,
the window lying between its first rise and its last 16 kB (so an idle tail is not counted).
[`slow_sessions.py`](../../../lab/viewer-shell/ios/slow_sessions.py) finds them in `host/path.jsonl`.

**Read before this run (*measured*, run 52200230052's committed `path.jsonl`, this rule):** 11 of its 26 path sessions
are slow, in 11 of its 24 visits (sessions 0, 1, 8, 14 to 18, 20, 21, 24), 0.03 to 0.29 MB/s over 3.1 to 13.6 s windows,
none with a packet lost. In 10 of the 11 the server's 250 ms samples inside the window come 0.5 to 13.6 s apart; in
session 24 they come 0.27 to 0.79 s apart with cwnd at 0.03 MB. A whole-span rate (1.5 to 3.8 MB/s) hides them all.
So slow sessions are common at this load; the run below will likely stop within a few visits (*theory*: 11 in 24).

**Protocol.** The job of §Why the bytes slow at this commit, unchanged but for its stop: visits until **two slow
sessions** (the rule above, counted after each visit) or `VISITS=48`; visits stopped short are still counted and
reported. Read per slow session, against the same visit's sessions and the same session's fast stretches: the relay's
asks and heads, the server's `ask written` (W: over 1 s after the ask), the path's `sent_bytes` and cwnd/RTT (S: under
0.3 MB/s while cwnd/RTT is over 1 MB/s), the relay's whole frame (R: `sent_bytes` over 1 MB/s while the relay's frame
lags), the server's sample gaps inside the window and the runner's `ps` samples.

**Predictions (*theory*).** P3 (the server process scheduled late): S, with the window's sample gaps over 0.5 s while
the same session's fast stretches keep about 0.25 s. Refuted for a session whose window's gaps stay under 0.4 s. P4, an
alternative to P3: the server's timers fire late though it is not short of CPU (its `ps` share stays at 30 % of a core
or under in 52200230052's samples while the runner sums a median 225 % of 300 %), as when macOS coalesces a background
process's timers; told apart from P3 only by a run that changes the server's scheduling class, which this run does not.

## Slow sessions by the server's write times: results (*measured*, run 52206518625 at `09b916398`, after the protocol at `dfd847690`; behaviour only)

Fixtures as §Protocol: `dbts_a1`, iOS 27.2 on one `xcode-27` runner (3 cores), the loopback relay, the page as at
`3081a97d01`. Rows and logs: [`runs/52206518625-09b916398-ios27/`](scheme-check-stops-short/runs/52206518625-09b916398-ios27/).
Read by [`slow_sessions_logs.py`](../../../lab/viewer-shell/ios/slow_sessions_logs.py) (each slow session against
`relay.log`, `server.out`, `cpu.log`) and [`slow_sessions_runner.py`](../../../lab/viewer-shell/ios/slow_sessions_runner.py)
(each window against the runner's `ps` sampler), both run on this run and on 52200230052. A push of those scripts
started run 52209186671 at `8e1d6933d`; it was cancelled before its visits and is not counted.

* **The stop came at visit 2**, as the read before the run predicted: 4 slow sessions in 2 visits (1 in visit 1, 3 in
  visit 2), both visits whole (56 of 56) in 66 and 74 s. Here they came at each visit's opening, with the page
  redialling after 3 s silent (relay sessions 1 and 2, 4 to 7); in 52200230052 mostly in a fill's last frames.
* **Each window, against the table** (*derived*). Path session 1: 0.29 MB/s for 3.3 s, no ask, cwnd/RTT up to
  81 MB/s, one server sample 3.29 s late: **S**. Path 4: 0.03 MB/s for 3.6 s, asks for frames 2 and 3 not written
  before the close 3.2 s later, RTT 0.74 to 2.30 s on the loopback, samples 0.97 and 2.65 s apart: **W** by its
  threshold, in the same stall. Paths 5 and 6 (path 6 W, corrected below): asks written 0.14 to 0.18 s after the relay passed them, 0.23 and
  0.22 MB/s, cwnd/RTT 6 to 9 MB/s, samples up to 0.88 and 2.31 s apart: **S**. Never R: the server's bytes were slow
  wherever the relay's were. In 52200230052's 11 by the same reading: ~~S in 8 (visit 9's at its edge, as above); W by its threshold in 1~~ S in 7, W in 2 (path 8, corrected below; path 17,
  frame 53 written 1.03 s after its ask); in 2 (paths 1 and 14) cwnd/RTT was
  under 1 MB/s from an RTT of 0.17 and 1.1 to 2.2 s on the loopback, with no packet lost.
  *Corrected 2026-12-28 (the write-times review's fix row, B1): the protocol's W (written over 1 s after the ask) was
  applied to path 4 only.* Path 6 here is **W**, not S: its ask for frame 1 was written **2.66 s** later, before the
  close. In 52200230052, path 8 (visit 9) is **W**, not S at its edge: its asks for frames 7, 8, 9, 15 and 17 (416.130
  to 416.473) were not written before the close at 419.403, 2.9 to 3.3 s later. **Over the 15: S in 9 (2 here, 7 in
  52200230052), W in 4 (paths 4 and 6 here, 8 and 17 there), cwnd/RTT under 1 MB/s in 2** (~~S in 11, W in 2~~).
  All 4 W windows lie inside a `ps` gap over 8 s (25 s for paths 4 and 6, 27 s for 8, 9 s for 17). Recomputed by
  `slow_sessions_logs.py` and `slow_sessions_runner.py` on both runs' committed rows.
* **P3 is borne out, not refuted, in all 15:** each window's longest server sample gap is 0.79 to 13.6 s (outside
  the windows a median 0.26 to 0.87 s). P3's refutation (gaps under 0.4 s) is met by none.
* **The runner stalls with the server.** The runner's `ps` sampler, a `sleep 1` loop that shares nothing with the
  server, took no sample for over 8 s around 13 of the 15 windows (9 of 11 in 52200230052, 4 of 4 here). Such gaps
  covered 25 % and 34 % of those runs' spans: a window placed at random would meet one with a chance of 0.29 to 0.42,
  3.3 and 1.7 expected, **P(at least 9 of 11) 0.0005**, ~~P(4 of 4) 0.03~~ (*derived*, each window slid over the run in
  0.5 s steps). *Corrected 2026-12-28 (M1):* in 52206518625 paths 4, 5 and 6 lie inside one 25 s `ps` gap, so its
  4 windows are **two stalls**, not four draws: P about 0.14 to 0.17 (*derived*: 0.38² over the time sessions were
  open, the review's; 0.41 × 0.42 over the run's span), no evidence on its own. 52200230052's 9 windows each meet a
  different gap, so its P stands. The server's own `ps` share stayed at or under 30 % of a core when sampled.

**Verdict (scope: 2 visits here and 24 in 52200230052 at the same commit's job, one `xcode-27` runner each; behaviour,
no iPhone's time; provisional, the runner's sampler takes one sample in 3 to 5 s).** The server's bytes slow when the
runner stops running its processes on time: in slow sessions the server's own 250 ms samples come 0.5 to 13.6 s
apart, an unrelated sampler on the same runner stalls over the same seconds far more often than chance, and the
server is short neither of window (cwnd/RTT over 1 MB/s in 13 of 15: S in 9, W in 4, corrected 2026-12-28) nor of its own CPU. Nothing in the server's
code is shown at fault, so no fix of the server is due on this evidence; the slow writes (W) seen, 4 of 15, are
all inside the same stalls. Slow sessions are common at this load (11 of 24 visits in 52200230052), not rare. What stays open is
the resolution: whether the server is late by exactly the runner's stalls, read by a probe that stamps its own
lateness every 50 ms beside the server (its own row), which also lets the scheme's check name a visit run on a
stalled runner instead of reading it as the product's.
*2026-12-28, §The runner's stalls: results:* the probe ran and did not settle this; by its rule the server was later
than the probe in 8 of 11 windows, while the probe was itself past due over 56 to 98 % of each of the server's gaps.
The verdict above stays provisional; no fix of the server is shown due.

## The runner's stalls (protocol, 2026-12-28, pushed before the run)

**Decision.** Whether the server is late by exactly the runner's stalls (no server fix; the check's rows name a stalled
runner) or later than its runner (the server's runtime read in `server/src/main.rs`, its workers, then its fix row).

**Protocol.** The job of §Slow sessions by the server's write times, unchanged but for two things: a lateness probe,
[`lateness_probe.py`](../../../lab/viewer-shell/ios/lateness_probe.py), runs beside the server from the first visit
(a Python loop that sleeps 50 ms and logs each wake's unix ms and its ms past due to `host/probe.log`; no product
change), and the stop is **six slow sessions** (the rule of that section) or `VISITS=24`. Each row carries
`probe_stall_s`, the probe's longest lateness over its visit. Read per slow window by
[`probe_windows.py`](../../../lab/viewer-shell/ios/probe_windows.py): the probe's longest lateness over the wakes whose
wait meets the window, against the server's lateness, its longest sample gap in the window less its 250 ms period.

**Reading, fixed before the run.** Per window: **runner** when the probe is over 0.5 s late and the server no later
than the probe plus 0.5 s (two of the server's sample periods, its resolution); **server** when the server is over
0.25 s late and the probe is under 0.1 s late, or the server is later than the probe plus 0.5 s; **server on time**
when the server is under 0.25 s late (a slow window from something else); else **unsettled**.

**Outcomes.** Runner in every window that has a late server: the runner's stall, no server fix; `probe_stall_s` stays
in the rows so a stop on a stalled runner is named. Server in any: the server, its runtime read next. Unsettled
windows are reported and decide nothing.

**Predictions (*theory*, from the 15 windows above).** Runner in all six, each probe stall 0.8 to 14 s. Refuted by a
window where the probe stays under 0.1 s late while the server's samples are over 0.5 s apart.

## The runner's stalls: results (*measured*, run 52212068537 at `bdca38b44`, after the protocol at `253844e2ab`; behaviour only)

Fixtures as §Protocol: `dbts_a1`, iOS 27.2 on one `xcode-27` runner (3 cores), the loopback relay, the page as at
`3081a97d01`, the probe a `python3` loop on the same runner. Rows and logs, `host/probe.log` among them:
[`runs/52212068537-bdca38b44-ios27/`](scheme-check-stops-short/runs/52212068537-bdca38b44-ios27/). Read by
`python3 lab/viewer-shell/ios/probe_windows.py <run>/host` (needs its own folder on the path, so not with `-I`).

* **The stop came at visit 5** with 11 slow sessions (6 needed; 1, 3, 0, 0, 7 by visit). Visits 1 and 5 short (49,
  21 of 56), 2 to 4 whole. `probe_stall_s` 0.78, 0.83, 1.16, 2.06, 6.32 s: every visit ran on a stalled runner.
* **The probe is late everywhere, not only in the windows.** 1 579 wakes in 437 s, 3.6 a second, not 20; a wake's
  lateness median 153 ms, p90 280 ms; past due 76 % of the run, and a median 75 % of 3 s spans outside any slow
  window (*derived*). The server's own samples outside the windows come a median 310 ms apart (p90 676 ms): on this
  runner the probe is held back more than the server is.
* **By the rule fixed before the run** (each window's longest single probe lateness): **runner** in 3 (paths 1, 11,
  14), **server** in 8 (paths 6, 7, 8, 10, 12, 15, 16, 17: the server 1.5 to 8.7 s late, the probe's longest 0.7 to
  3.4 s), none on time, none unsettled. The probe was over 0.5 s late in every window: it never stayed on time while
  the server was late, the brief's condition for the server.
* **Not fixed before the run (*derived*, read after it):** over each window's longest server gap the probe was past
  due 88 to 98 % of the time in 9 of 11 (77 % in path 12, 56 % in path 14), waking 1 to 9 times in gaps of 1.4 to
  8.9 s. So the server's longest gaps are mostly several probe stalls in a row with brief wakes between; the rule's
  single-lateness measure counts only the longest of them. 88 to 98 % against a background median of 75 % is a
  difference of degree, not a cause.
* **The server's runtime, read (*source*, at `bdca38b44`).** `server/src/main.rs` runs on `#[tokio::main]`, the
  multi-thread runtime with a worker per core. The sampler, `sample_until_closed` in `server/telemetry/src/path.rs`,
  waits `tokio::time::sleep(interval)` after each row, the probe's relative shape, then `append_row` opens, appends
  and closes `path.jsonl` synchronously on that worker. Nothing in it would make the server late beyond the runner
  but its share of a held-back runner and that blocking write (*theory*, neither shown).

**Verdict (scope: 5 visits, one `xcode-27` runner, one run; behaviour, no iPhone's time).** Unsettled. By the rule
fixed before the run the server was later than the probe in 8 of 11 slow windows, which points to the server; but
the probe, a separate process, is itself held back over three quarters of the run on this runner, and over the
server's gaps it was mostly held too. A probe in another process cannot tell a server held by the runner from one
whose runtime is late. What decides it is a ticker inside the server process, on a thread of its own, beside the
sampler: on time while the sampler is late, the server's runtime (a fix on it); late with it, the runner; that run
is owed. The rows keep `probe_stall_s`, so a visit on a stalled
runner is named: here all five were.

## The server's own tickers (protocol, 2026-12-28, pushed before the run)

**Decision.** Whether the server's late samples in a slow window come from the runner holding the whole process (no
server fix; §Slow sessions' verdict stands and loses its provisional mark), from the server's tokio runtime (a fix
row on it, the simplest form first: `append_row`'s blocking open, write and close off the worker), or from the
sampler's own write (a fix row on that write).

**Protocol.** The job of §The runner's stalls, unchanged (the probe beside the server kept, six slow sessions or
`VISITS=24`) but for one thing: the server, built with `telemetry` as the job always builds it, runs two tickers of
[`ticks.rs`](../../../server/telemetry/src/ticks.rs), started when `WTPACS_TICKS_PATH` names a file (the job's
`host/ticks.log`): one on a `std::thread` of its own, one a task on the server's runtime, each sleeping 50 ms and
logging its wake's unix ms, its ms past due and its name. The task hands its line to the thread, which writes both,
so no ticker writes on a runtime worker. Nothing in the server is built without `telemetry`.

**Reading, fixed before the run** ([`tick_windows.py`](../../../lab/viewer-shell/ios/tick_windows.py)). Per slow
window, over the server's longest sample gap in it, each ticker's share of the gap spent past due (`stalled` of
`probe_windows.py`: the sum over wakes of the overlap of [due, wake] with the gap). A window whose server is no more
than 0.5 s late (gap less 250 ms) is **server on time** and decides nothing. Else: **runner** when the thread is past
due at least 50 % of the gap; **runtime** when the thread is under 20 % and the task at least 50 %; **sampler** when
both are under 20 %; else **unsettled**. The run's verdict is the class of at least two thirds of the late windows,
and at least two of them; else unsettled, each class reported. Checked before the run on run 52212068537's rows with
the probe's log standing in for both tickers (runner in 11 of 11), for the task only (runtime in 11), and for neither
(sampler in 11).

**Outcomes.** Runner: no server fix, the verdict of §Slow sessions stands. Runtime: its fix row and review. Sampler:
its fix row and review. Unsettled: what each window shows, and the next reading named.

**Predictions (*theory*).** The probe was past due 88 to 98 % of 9 of 11 server gaps and 76 % of the whole run, and
the server's samples outside the windows came a median 310 ms apart for a 250 ms period: the runner holds every
process, the server included. Predicted: runner, the thread past due over 80 % of each late gap, and the thread no
less late than the task. Refuted by a late window with the thread under 20 % past due.

## The server's own tickers: results (*measured*, run 52218094606 at `f34edd757`, after the protocol at `798e1efbe3`; behaviour only)

Fixtures as §The runner's stalls: `dbts_a1`, iOS 27.2 on one `xcode-27` runner (3 cores), the loopback relay, the
page as at `3081a97d01`, the server built with `telemetry`, the probe beside it. Rows and logs, `host/ticks.log`
among them: [`runs/52218094606-f34edd757-ios27/`](scheme-check-stops-short/runs/52218094606-f34edd757-ios27/). Read by
`python3 lab/viewer-shell/ios/tick_windows.py <run>/host` (not with `-I`, as `probe_windows.py`), which since
`be7d8c4c3d` also prints each ticker's share past due or outside its sleep (below; not part of the rule).

* **The stop came at visit 9** with 7 slow sessions (1, 1, 1, 0, 0, 0, 1, 1, 2 by visit); no visit short, all nine
  whole at 56 of 56. `probe_stall_s` 0.48 to 5.29 s.
* **By the rule fixed before the run:** **runner** in 3 windows (paths 2, 5, 14: the thread past due 73, 54, 97 %
  of the gap), **unsettled** in 3 (paths 0, 13, 16: the thread 37, 43, 45 %, the task 92, 92, 85 %), **server on
  time** in 1 (path 12). Neither runner nor anything else reaches two thirds of the six late windows: **unsettled**.
  The prediction (runner, the thread over 80 % past due in every late gap) is refuted in five of six by the
  rule's share; on the share that counts the thread's time outside its sleep it holds in all six (below).
* **The thread ticker is itself late everywhere (*measured*).** 3 100 wakes in 798 s, 3.9 a second, not 20; median
  152 ms late, p90 323 ms, under 5 ms late in 0.6 % of wakes; past due 77 % of the run and a median 76 % of the 250
  3 s spans outside any slow window: the shape of the Python probe of §The runner's stalls (153 ms, 76 %). The
  runtime's task, on workers kept busy by the sessions, is less late: 7 089 wakes, median 19 ms, on time (under 5 ms)
  in 32 %, past due 55 % of the run and a median 54 % of those spans.
* **Not fixed before the run (*derived*).** In the three unsettled windows the task is past due 85 to 92 % of the
  gap, against its 54 % outside the windows, while the thread, at 37 to 45 %, is below its own 76 %: ~~there the
  server's runtime was late while a thread of the same process was held no more than usual~~ *(retracted 2026-12-28,
  the tickers' review, B1: the next bullet)*. In paths 2 and 14 both
  were late together (73 and 97 % the thread). The task's longest lateness, 10.3 s at unix 1798430231.7, falls
  between paths 14 and 16, where the thread too woke 5.5 and 6.1 s late.
* **The thread's time outside its sleep (*derived*, corrected 2026-12-28 from the tickers' review, B1; not
  pre-registered).** The thread takes its `due` after writing its own line and every task line queued since its last
  wake, so the rule's [due, wake] misses the time from a wake to the next sleep: a thread blocked there reads as on
  time. That time is a median 0.2 ms, but over 100 ms 61 times, up to 2 248 ms, and 1 840, 2 249 and 1 540 ms of the
  three unsettled gaps (paths 0, 13, 16). Counting [previous wake, due − 50 ms] with [due, wake] (`busy` of
  `tick_windows.py`), the thread is past due or outside its sleep **95, 90, 87, 97, 99, 93 %** of the six late gaps
  (paths 0, 2, 5, 13, 14, 16) against **81 %** of the run; 78 % in path 12, on time. By the rule's thresholds on this
  share every late window would read runner; the rule fixed before the run is not rerun on it and its verdict stands.
  In 7 of the 8 longest such spans (667 to 2 248 ms) the task woke inside them, up to 1.4 s late: the process was not
  frozen whole there; the thread was itself held, most likely in its own `write` (*theory*: a stalled write would stall
  `append_row` on a runtime worker too, so the task and the sampler together), or the runner descheduled that one
  thread. This run cannot tell the two apart; the time of each of the thread's writes decides it.
* **Why a sleeping thread is late (*theory*, not shown).** A thread that only sleeps is late by a steady ~150 ms on
  this runner whatever the server does, which fits macOS's timer coalescing for a process of default priority more
  than a held CPU (the runner's CPU log near its cores is §Slow sessions'). If so, the thread measures the timer's
  slack, not the process being held, and the rule's 50 % line for the runner sits inside its background.
  *Corrected 2026-12-28:* coalescing alone is refuted for this: a user-interactive thread, which theory exempts from
  it, was as late (median 163 ms, run 52228379303, §The runtime's busy time).

**Verdict (scope: 9 visits, one `xcode-27` runner, one run; behaviour, no iPhone's time).** Unsettled by the rule
fixed before the run (runner 3, unsettled 3 of six late windows). What the run adds: the sampler's own write is not
the sole cause (the runtime's task was late with the sampler in every late window, 70 to 100 % of each gap). ~~and in
half the windows the runtime was late while a thread beside it was not held beyond its background, which points to
the runtime, provisionally.~~ *Retracted 2026-12-28 (the tickers' review, B1):* counted with its time outside its
sleep, the thread was held 87 to 99 % of every late gap against 81 % of the run, so nothing here points to the
runtime; the thread was held beside it, in its own writes or descheduled alone. The open question is which; §The
runtime's busy time reads it with a reference thread that writes nothing itself, each `append_row`'s time and each
worker's busy time. ~~A reference that does not sleep on a coalesced timer decides it: the next row reads a
thread on a timer that is not coalesced beside each runtime worker's own busy time, and times `append_row`.~~

## The runtime's busy time (protocol, 2026-12-28, pushed before the run)

**Decision.** As §The server's own tickers: whether the server's late samples come from the runner holding the
process (no server fix), the server's runtime (a fix row, the simplest form first: `append_row` off the worker, or
its file kept open, with what it removes), or the sampler alone (a fix row on it). That section's thread ticker
cannot decide it: it was not asleep 81 % of the run (its review's count, past due or outside its sleep).

**Protocol.** The same job (`SLOW=6`, `VISITS=24`, the probe, the thread and task tickers kept), with three more
lines in `host/ticks.log` from [`ticks.rs`](../../../server/telemetry/src/ticks.rs), all under `telemetry`:
(1) a **reference** thread that sets itself to QoS user-interactive (`pthread_set_qos_class_self_np`; its answer
logged as `qos`, 0 when set), sleeps 50 ms and logs its lateness, its lines handed to the writing thread so it writes
nothing itself; (2) each `append_row`'s open-write-close in ms; (3) every 250 ms, read by the reference, each runtime
worker's busy ms since the last read (tokio's stable `worker_total_busy_duration`, tokio 1.53.3). A setup run
(`[setup]`, two visits) reads the reference's background first.

**Reading, fixed before the run** ([`busy_windows.py`](../../../lab/viewer-shell/ios/busy_windows.py)). A ticker's
share of an interval is the share it was **not asleep** (past due or outside its sleep: all but each wake's 50 ms
before its due). The reference is **usable** when it is not asleep under 20 % of the run and on time (under 5 ms
late) in at least half its wakes; else the run decides nothing and the next build is a reference that reads the
clock every 1 ms with `thread::yield_now` between (its cost on 3 cores named). Per slow window, over the server's
longest sample gap: no more than 0.5 s late is **server on time**; else **runner** when the reference is not asleep
at least 50 % of the gap; **runtime** when the reference is under 20 % and the task at least 50 %; **sampler** when
both are under 20 %; else **unsettled**. A runtime or sampler window names its cause: **long write** when one
`append_row` covers at least 250 ms of the gap, else **busy worker** when one worker was busy at least 80 % of it,
else **neither named**. The run's verdict is the class of at least two thirds of the late windows and at least two;
else unsettled. Checked before the run on run 52218094606's rows with stand-ins for the reference: the thread ticker
and the task (both **not usable**: 81 % and 56 % not asleep); a ticker on time at every wake (**runtime: neither
named** in 6 of 6 late windows, the thread 95, 90, 87, 97, 99, 93 % as its review counted); that one with a 400 ms
write in path 0's gap (**long write** there), and with one worker busy 249 of each 250 ms over it (**busy worker**).

**Predictions (*theory*).** A user-interactive thread is exempt from timer coalescing, so it wakes on time unless
the CPU is not given to it. If the runner held the process, the reference is late in the windows with the rest
(runner); if the runtime's workers are busy or blocked, the reference is on time while the task is late (runtime),
and the busy time or the write names which. Refuted for the runner by a late window with the reference under 20 %.

**Setup (*measured*, run 52228379303 at `bd8c3db96`, two visits; behaviour only).** The reference set itself to
user-interactive (`qos` 0) and was **not usable**: 2 039 wakes, median 163 ms late, on time in 1 %, not asleep 81 % of
the run, as the default-priority thread beside it (164 ms, 1 %, 82 %); the task 31 ms, 26 %, 60 %. The theory that
coalescing alone makes a sleeping thread late is refuted for a user-interactive one on this runner. Rows:
[`runs/52228379303-bd8c3db96-ios27-setup/`](scheme-check-stops-short/runs/52228379303-bd8c3db96-ios27-setup/).

**The fallback reference, fixed before the counted run.** As the protocol names: the reference no longer sleeps. It
stays user-interactive, reads the clock in a loop with `thread::yield_now` between, and logs each gap of at least
2 ms between two reads as a `stall` with its ms (and the workers' busy ms every 250 ms, as before); it writes nothing
itself. Its cost (*theory*): up to one of the runner's 3 cores, spent yielding; the server's share in `cpu.log` shows
it. Its share of an interval is the share covered by its stalls; it is **usable** when stalled under 20 % of the span
of its busy reads. Every other line of the reading stands. Checked before the run on run 52218094606's rows with
stand-in stalls: none (**runtime: neither named** in 6 of 6 late windows); the thread's wakes as stalls (**not
usable**, 77 %); one stall over each late gap (**runner** in 6 of 6).

## The runtime's busy time: results (*measured*, run 52233365271 at `622aea94f`, after the protocol at `312601201e`; behaviour only)

Fixtures as §The runner's stalls: `dbts_a1`, iOS 27.2 on one `xcode-27` runner (3 cores), the loopback relay, the
server built with `telemetry`, the probe beside it, the reference spinning beside the workers. Rows and logs:
[`runs/52233365271-622aea94f-ios27/`](scheme-check-stops-short/runs/52233365271-622aea94f-ios27/). Read by
`python3 lab/viewer-shell/ios/busy_windows.py <run>/host`.

* **The stop came at visit 3** with 6 slow sessions (one visit short). The reference set itself user-interactive
  (`qos` 0).
* **By the rule fixed before the run: decides nothing.** The reference was stalled 97 % of its span (10 973 stalls of
  2 ms or more, median 13.7 ms, p90 162 ms, longest 2.9 s), far over its 20 % line. The thread and task tickers were
  as before: 158 and 29 ms median late, not asleep 83 and 63 % of the run.
* **Why the spinning reference stalls (*theory*, not shown).** 5 284 of its stalls last 10 to 15 ms: the shape of
  `thread::yield_now`, `sched_yield` on macOS, giving the CPU away for a scheduler quantum whenever another thread is
  runnable, which the simulator's daemons keep true (the runner at a median ~200 % of 300 in `cpu.log`). If so, it
  measures the yield, not the process being held.
* **`append_row` is slow (*measured*).** Its open-write-close took a median 0.8 ms, but 100 ms or more in 27 of 269
  rows, p99 782 ms, longest 1 050 ms: a blocking call on a runtime worker in the sampler that the slow windows are
  read from. One window (path 4) holds a 1 050 ms write in its 1 786 ms gap; four of six hold none over 3 ms.
* **Not fixed before the run (*derived*).** Read past the reference's line, every late window has every ticker late
  together (the thread 91 to 98 %, the task 81 to 91 % of its gap), and each worker was busy about 10 % of the run;
  the busiest worker was busy 20 to 43 % in three of the six gaps with no write over 3 ms, so a busy runtime does not
  explain those. Limit: tokio reports a worker's busy time when it parks, so a 250 ms read is lumpy and a long poll
  lands in one read.

**Verdict (scope: 3 visits, one `xcode-27` runner, one run; behaviour, no iPhone's time).** Decides nothing by the
rule fixed before the run: neither reference this runner offers a sleeping or a yielding thread ran on time. What it
adds: the sampler's own write is a measured fault of the measurement (up to 1.05 s on a worker), now a fix row (the
file opened once per session, then off the worker if a write alone stays slow); and in most late windows the runtime
was neither busy nor writing while every ticker was late, which leans to the runner (*derived*, not decided). The
next reading named: a reference under macOS's real-time thread policy (`THREAD_TIME_CONSTRAINT_POLICY`, *theory*: the
one class the scheduler runs on time while the runner gives the process a core), or the runner's own scheduler
trace.

## The sampler's write, its file opened once (protocol, 2026-12-28, pushed before the run)

**Decision.** Whether the path sampler's row write still blocks a runtime worker once its file is opened once per
session. No: the fix is the file kept open and nothing more. Yes: the next form, each row handed to one writer thread,
which removes the blocking call from the worker.

**The change** (`server/telemetry/src/path.rs`, under `telemetry` only). `sample_until_closed` opens the path log once,
in append mode, and `append_row` writes each row through that handle in one `write`; a failed open counts every row of
the session as dropped. `ticks::note("append_row", …)` now times the `write` alone, where it timed the open, the write
and the close. Its test: eight sessions, each through its own handle, land every row whole and in its order; it fails
with no append mode, with the row split in two writes, and with a truncating open.

**Protocol.** The same job as §The runtime's busy time (`SLOW=6`, `VISITS=24`, the probe, the tickers and the spinning
reference kept), from its own workflow on the fix's branch. Read: the `append_row` lines of `host/ticks.log` against
run 52233365271's (27 of 269 at 100 ms or more, median 0.8 ms, longest 1 050 ms), and `busy_windows.py`'s longest
write per slow window.

**Reading, fixed before the run.** One `append_row` line at 100 ms or more: the next form is built (a writer thread).
None: the file kept open is the fix. Whether the sampler's late samples shrink is reported for this one run, not
claimed.

**Predictions (*theory*).** An append to an open file is a copy into the page cache: well under 1 ms unless the
process is not given a core. If the long times came from the open and close (the file's metadata, the filesystem's
locks), none reaches 100 ms; if they came from the process being held mid-call, a write alone still can, and the step
to a writer thread is taken.

**The writer thread, fixed before its run.** Taken by the rule above if run 52238189320's `append_row` lines reach
100 ms (its results follow). The sampler hands each row to one writer thread over a channel; that thread opens each
path once and writes each row in one `write`, so no runtime worker blocks on the file. `append_row` in the ticks log
then times the hand-off on the worker; a new `row_write` line times the write on the writer thread. Its test: eight
sessions' rows land whole and in each session's order; it fails with a thread per row in place of the one writer, and
with the row not handed. Read in the same job: `append_row` at 100 ms or more in no row means the worker no longer
blocks on the log; any such row is a hand-off that blocks, named in the result with a fix row. `row_write` is
reported beside run 52238189320's write times, not claimed past one run.

## The sampler's write: results (*measured*, runs 52238189320 at `104b34d4a` and 52242810659 at `8c7103b40`; behaviour only)

Fixtures as §The runtime's busy time: `dbts_a1`, iOS 27.2 on one `xcode-27` runner (3 cores) per run, the loopback
relay, the server built with `telemetry`, the probe, the tickers and the spinning reference beside it; one run per
form, not interleaved with the old form, so only the write's own times are compared, never the runner's. Rows:
[`runs/52238189320-104b34d4a-ios27/`](scheme-check-stops-short/runs/52238189320-104b34d4a-ios27/),
[`runs/52242810659-8c7103b40-ios27/`](scheme-check-stops-short/runs/52242810659-8c7103b40-ios27/). The writer thread's
reading (`13c30a83d5`) went out in the same push as its code, its commit first; the run started after that push.

| form (run) | stop | rows | `append_row` median | longest | at 100 ms or more |
| --- | --- | --- | --- | --- | --- |
| open, write, close per row (52233365271) | visit 3 | 269 | 0.8 ms | 1 050 ms | 27 |
| file opened once, the write alone (52238189320) | visit 4 | 466 | 0.1 ms | 234 ms | 4 |
| one writer thread, the hand-off (52242810659) | visit 3 | 351 | 0.0 ms | 157 ms | 2 |

* **The file opened once (*measured*).** The write alone still reached 100 ms in 4 of 466 rows (151, 117, 110, 234
  ms), none in a slow window's longest gap. By the reading fixed before the run, the writer thread was built.
* **The writer thread (*measured*).** On the writer thread, `row_write` reached 100 ms in 9 of 351 rows, longest
  757 ms, now off every runtime worker. The hand-off left on the worker (the row serialized, then sent on an unbounded
  channel) reached 100 ms in 2 of 351 rows (157 and 123 ms). By the reading fixed before the run, that is named with a
  fix row. *Theory*: neither step waits on the file, so a 157 ms hand-off is a thread not given the CPU; the 123 ms one
  lies inside a 118 ms stall of the reference, the 157 ms one beside a thread ticker 142 ms late and a task ticker on
  time (*derived*, not decided).
* **Late samples (*measured*, not claimed past one run each).** Gaps between the sampler's periodic rows at 500 ms or
  more: 25.6 % of 250, 17.4 % of 442, 14.3 % of 335; longest 3.5, 2.9, 3.1 s. Each slow window's longest gap held a
  write of 300 and 1 050 ms in two of six windows before the fix, none over 25 ms after either form. The reference
  stayed stalled 96 and 97 %, so neither run decides the runner question.

**Verdict (scope: one `xcode-27` runner, one run per form, 3 to 4 visits; behaviour, no iPhone's time).** The
sampler's blocking file calls are off the runtime workers: the slow windows no longer hold a long write, and the
worker's own step falls from 27 rows at 100 ms or more to 2. The write itself still takes up to 757 ms on the writer
thread, which the file kept open did not remove. The two slow hand-offs: §The sampler's
hand-off (no code change).

## The sampler's hand-off (2026-12-28, no run; read from run 52242810659's rows at `8c7103b40`)

**Decision.** Whether the two slow hand-offs left on a runtime worker (the row serialized, then sent on an unbounded
channel: 157.1 ms ending at unix ms 1798441513090, 123.1 ms at 1798441598510) are the process not given the CPU (no
code change) or the worker's own step (the row sent unserialized and serialized on the writer thread, which removes
the serializer from the worker). The rule, fixed in the fix row's brief before this reading: the reference stalled
over most of each hand-off means no code change.

**Reading.** [`handoff_windows.py`](../../../lab/viewer-shell/ios/handoff_windows.py) over
[`runs/52242810659-8c7103b40-ios27/host`](scheme-check-stops-short/runs/52242810659-8c7103b40-ios27/host/): each
`append_row` and `row_write` of 100 ms or more, the share of it each clock was not run (the reference's stalls; the
thread and task tickers and the probe, a separate `python3` process, not asleep: `busy_windows.py`'s and §The
runner's stalls' measures), the seconds `cpu.log`'s `ps` loop logged around it, and the same shares over 5 000 random
140 ms windows of the run as the base.

| step (ms) | reference | thread | task | probe | `cpu.log` around it |
| --- | --- | --- | --- | --- | --- |
| hand-off 157.1 | 100 % | 68 % | 23 % | 82 % | 1798441510 to 514 (4 s) |
| hand-off 123.1 | 100 % | 100 % | 100 % | 100 % | 1798441589 to 605 (16 s) |
| base: mean, windows at 50 % or more | 100 %, 100 % | 80 %, 99 % | 50 %, 47 % | 79 %, 98 % | median gap 3 s |

* **Both meet the rule (*measured*).** The reference stalled over 100 % of each. By the rule fixed before the
  reading: no code change.
* **The rule's limit (*measured*).** The reference stalls over all of every 140 ms window of this run, so it alone
  cannot tell a held process from a slow step. The other clocks do part of it.
* **The 123 ms hand-off: the runner held the process (*measured*).** Every clock was late over all of it, the probe
  in another process too: its next wake, 468 ms after the hand-off ended, came 659 ms past due. One reference
  stall of 590 ms covers the hand-off, and `cpu.log`'s loop, a third process, logged nothing for 16 s around it (its
  median gap 3 s, longest 35 s, so a weak sign alone).
* **The 157 ms hand-off: a thread not run, at the runner's ordinary rate (*derived*).** The thread ticker and the
  probe were not run over 68 and 82 % of it, at their base (80 and 79 % mean; their median lateness 151 and 150 ms).
  The task ticker, on another worker, was on time over most of it (23 %): one worker thread was not run while
  another was, a gap the size of the runner's ordinary lateness.
* **The step's own work is small (*measured*, then *theory*).** Of 351 hand-offs, median 0.0 ms, 4 at 10 ms or
  more. *Theory*: serializing one row takes microseconds of CPU, and an unbounded channel's `send` does not block;
  sending the row unserialized moves those microseconds off the worker, not the send, which a thread not run
  stalls the same.
* **The writer thread's slow writes (the review's m1, *measured*).** Its 9 `row_write` of 100 ms or more, 158 to
  757 ms, each had the thread ticker and the probe not run over 76 to 100 % of it: the same held runner. They run on
  the writer thread, off every runtime worker, and delay only the line's landing in the log, not the row's own `unix_ms`; nothing to do.

**Verdict (scope: one run, one `xcode-27` runner, 3 visits, 351 hand-offs; behaviour, no iPhone's time).** No code
change: one slow hand-off sat in a stretch where the runner ran nothing of ours or of the probe; the other is one of
the runner's ordinary ~150 ms gaps landing on one worker during a step of microseconds. The second form would move
the serializer and keep the gap. Not claimed past this run.
