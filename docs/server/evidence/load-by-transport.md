# What one reader's session costs the server, by transport: the WebSocket on BBR as the baseline

*Written 2026-12-23 by the session that pre-registers §5 and builds nothing (`CLAUDE.md` §Measurement). §1–§4 are read
from pages and code already in the repository; nothing in them is measured by this page. Every figure is labelled
**measured** (with the page and fixture it comes from), **source** (quoted), **derived** (arithmetic on named figures) or
**theory**. §5 is the run, fixed before any counted row; its results land here as a dated section.*

**The decision.** The owner (2026-12-23): the WebSocket on BBR is the baseline the native transport must match or beat on
the server's load, with memory and every other cost beside it. This page decides three things:

1. **the list of costs** a reader's session puts on the server, each with how it is read (§3);
2. **each cost's baseline value**, the WebSocket's on BBR, where a page has measured it, and which are still unmeasured (§3, §5);
3. **which costs the native way must improve**, and which it cannot touch because they are the server's (§1, §4).

Outcomes and what each leads to: a cost where the native client beats or matches the baseline needs nothing; one where it
loses and the cause is the **server's** goes to the server's fix rows, which help the browser's WebTransport equally; one
where it loses and the cause is the **client's** (§1's three levers) is a setting of `client/native` to change before the
native way is argued on load.

## 1 · The point to state first: the native client meets the browser's server

**Source.** `docs/native/design.md` §Rules: "Both clients get the same bytes from the same server code: from the first FoD
message on, a `wt-pacs/1` session is" served by the WebTransport path's code; the server's raw door is "`wt-pacs/1` beside
`h3` on the one endpoint, served by the WebTransport path's code", off unless `--raw-quic` (§What it is). The test
`the_native_client_gets_webtransports_bytes` (`client/native/src/transport.rs`) holds the bytes equal on the committed fixture.

So, **theory, from that code**: a native app on quinn inherits every figure the server's QUIC side has with the browser,
because the sender is the same quinn endpoint, controller, pacer, send window and pipeline. In particular it inherits:

* **the bytes sent again behind a policer**: quinn's `bbr` resent 41.0 MB, 120 % of the 34.3 MB a fill owes, behind the
  `c40-police` form, against the kernel's `bbr` 0.8 MB (**measured**, `docs/transport/evidence/tcp-controllers.md` §10);
  the reading of why (quinn 0.11.19's bandwidth filter only raises its estimate; loss never shrinks the window) is
  *source + theory*, not checked by intervention (`claude/bbr-cost:docs/transport/bbr-cost.md`, `41b3639fb`);
* **the CPU a megabyte**: QUIC's per-packet work at the path's MTU in user space, 4.1–5.3 × the same server's WebSocket
  (**measured**, `docs/transport/evidence/transport-waste.md` §6), "needed by the choice of WebTransport" there;
* **the memory a session holds**: up to the 10 MB send window plus slices of larger allocations, 16.1 MiB on the exact series
  (**measured**, the same §6); the send window following the congestion window (a lab lever) cuts it to 12.0 MiB on exact
  and 3.7 MiB on the view, through one relay only.

**What is the server's to fix** (no client can change it): the controller (quinn's `bbr` overshoot; `bbr-bound`, the rate
cap), the send window (`--send-window-follows-cwnd`), the per-packet work (segmentation offload, the endpoint's threads),
the WebSocket's own controller and `tcp_notsent_lowat`, admission's bounds and the idle timeout.

**What a native client can change** (*theory*, each a setting of `client/native` or of quinn's client config):

| lever | the browser today | what the native client can do, and what it moves on the server |
| --- | --- | --- |
| **acknowledgement rate** | one ACK per 9.4–9.8 datagrams sent (**measured**, Chromium, `transport-waste.md` §6), 71 received a MB | RFC 9000 §13.2.2, *source*: "A receiver SHOULD send an ACK frame after receiving at least two ack-eliciting packets." A client that does so sends the server ~350 a MB (*derived*: 701 datagrams a MB ÷ 2), five times Chromium's: more `recvmmsg`, more ACK processing, more CPU a MB. quinn 0.11.19's client default is **not read** here; §5 records the ACKs the server receives a MB per arm. The native client must at least match Chromium's rate. *Corrected 2026-12-23, §A1*: quinn's default read, every second packet; the lever is the server's ACK_FREQUENCY request, not a client setting. |
| **receive windows** | Chromium's 6 MB a stream, 15 MB a connection (*source*: `client/native/src/transport.rs`, `Windows::default`, "Chromium's by default") | bounds what the server may have in flight; *theory*: it does not bound the server's held memory below its own send window (10 MB), which holds unsent bytes too |
| **how it leaves** | a closed page may hold its place to the idle timeout (Chromium 141: about 30 s, **measured**, `docs/transport/evidence/admission.md` §2026-12-16); the page now closes on `pagehide` (§2026-12-22) | an app that sends CONNECTION_CLOSE frees its place at once; one the OS suspends without closing holds it to the idle timeout (30 s, quinn's default by `docs/defaults.md`); a make-before-break move holds **two** sessions, and two places, for the overlap (`docs/native/design.md` §Decided) |

## 2 · What we have, in one table

Every row is a **measurement** already in the repository, quoted with its fixture. None is a multi-session figure: **every
row below is one session at a time**; nothing in the repository measures 16 or 64 at once.

| figure | WS | WT (browser) | native | page | fixtures and limits |
| --- | --- | --- | --- | --- | --- |
| server CPU a MB delivered, exact | 0.81–0.83 ms | 3.34–3.53 ms | — | `transport-waste.md` §6 | loopback, MTU 65 536, synthetic 50-frame series of `dbts_b1`'s sizes, headless Chromium, the product's downloader with `decode: false`; one 4-core cloud container; WS on the container's default controller |
| server CPU a fill (34.3 MB) | 70–180 ms | 165–1 100 ms | — | `tcp-controllers.md` §10 | GitHub `ubuntu-24.04`, 4 cores, Chrome 158 headless, the relay's TUN plane, six 40–60 Mbit/s forms, one reader |
| server CPU a session (view, exact) | — | 0.034–1.544 s | — | `docs/server/session-cost.md` §Results | Chromium 158, a userspace relay CLEAN and CR, `dbts_a1`/`b1`/`c1`, one session at a time, a 4-core cloud host |
| bytes sent ÷ bytes needed, clean | 1.03–1.07 | 1.04–1.09 (1.037–1.04 at session-cost) | — | `sent-bytes.md` §9, `tcp-controllers.md` §10, `session-cost.md` | as each page's rows |
| the same, 20 Mbit/s with a 100 ms tail-drop queue (`c150`) | 1.07 | 2.11 | — | `sent-bytes.md` §9 | the relay and a kernel `netem`+`tbf` link, 20 Mbit/s, 75 ms each way, one reader |
| the same, behind the policer (`c40-police`) | 1.06 (0.8 MB resent) | 2.27 (41.0 MB resent) | inherits WT's (§1) | `tcp-controllers.md` §10 | as that page; WS with the server's namespace on `bbr` |
| fill time, 1 % random loss (`r1-40`) | 14.80 s on `bbr`, 91.90 on `cubic` | 14.51 s on `bbr` | — | `tcp-controllers.md` §10 | the WebSocket's controller decides it (×6.2–6.3); the product sets none on `claude/release-v0` (§4) |
| peak RSS rise, a fresh server's first session | 0.1–0.2 MiB | 8.8–16.3 MiB loopback; 16.1 (exact), 11.3 (view) through the relay | — | `transport-waste.md` §6 | userspace only: **the WebSocket's kernel socket buffers are not in it** (§3) |
| peak RSS rise a session, view and exact | — | 5.24–10.49 MB | — | `session-cost.md` §Results | one session at a time |
| `sendmsg` / `writev` a MB | 23 | 54.4–60.4 | — | `transport-waste.md` §6 | loopback, strace |
| syscalls a MB (under strace) | 27 | 149 | — | the same | strace slows both |
| datagrams received a MB | 0 | 71.4 | — | the same | Chromium's ACKs |
| a session's start (one frame, then idle) | 3 ms CPU | 20–33 ms CPU | — | the same | nothing runs while a session idles, 1 s or 10 s, both |
| places a session holds | 1 | 1 | 1 | `admission.md` | both carriers share the 256 / 16-an-address bounds (`docs/defaults.md`) |
| the path's ceiling to the lab host | TCP 46.85 Mbit/s down | UDP 52.95 Mbit/s down | — | `docs/transport/evidence/host-ceiling.md` | a Python loop's rates, not the product's; four runners, one evening |

The native client's column is empty on load: its measured pages (`docs/native/README.md` §6) are fill times and parity, not
the server's cost.

## 3 · The full list of costs, and how each is read

**Baseline** is the WebSocket on BBR where a page measured it; "**unmeasured**" where none did. "Native must" is *theory*
from §1: **inherit** where the server decides it, **lever** where §1's levers move it.

| cost | how it is read | baseline (WS on BBR) | WT today | native must |
| --- | --- | --- | --- | --- |
| bytes sent ÷ bytes needed | the server's sent bytes (the telemetry build's count) ÷ the frames' bytes; checked against the link's offered bytes | 1.03–1.07, 1.06 behind the policer (**measured**, §2) | up to 2.27 behind the policer | inherit: the server's controller decides |
| CPU a fill | `schedstat` of the server's process over the fill, user and kernel apart (`/proc/<pid>/stat`), a MB delivered | 0.81–0.83 ms a MB loopback (**measured**, the host's default controller, not `bbr`) | 3.34–3.53 | inherit the per-packet work; lever: the ACK rate |
| CPU an idle session | the same over a 60 s idle after one frame | ≈ 0 (**measured**, 1 s and 10 s) | ≈ 0 | lever: keep-alives, if a client sends them |
| softirq CPU | `/proc/softirqs` `NET_RX`/`NET_TX` deltas on the server's pinned core | **unmeasured** | **unmeasured** | inherit |
| memory, the process | `VmHWM` and `VmRSS` rise of the server, a session and at N at once | 0.1–0.2 MiB (**measured**, first session) | 8.8–16.3 MiB | inherit: the send window |
| memory, the kernel's socket buffers | `ss -tumi` in the server's namespace, `skmem` (`wmem_queued`, `rmem_alloc`, `t`, `r`) summed over the server's sockets, sampled at 10 Hz; and `/proc/net/sockstat` `TCP mem`, `UDP mem` pages | **unmeasured**. *Theory*: TCP keeps sent-unacknowledged and unsent bytes in the kernel, autotuned up to `tcp_wmem[2]` (4 194 304 B read in a cloud container, `fast-link.md`); the product sets no `TCP_NOTSENT_LOWAT`, whose kernel default lets the unsent part fill it | the one UDP socket's queues; the session's bytes are in the process (above) | inherit; read both, never RSS alone |
| system calls a MB | `strace -c -f` in a separate pass, never in a counted cell | 27 (**measured**, loopback) | 149 | lever: the ACK rate (`recvmmsg`) |
| packets a MB, each way | the server namespace's interface counters (`/sys/class/net/<if>/statistics`), tx and rx packets | **unmeasured** on a link | 701 datagrams a MB out at MTU 1 452, 71 in (**measured**) | lever: the ACK rate (in); inherit (out) |
| segmentation offload | `ethtool -k` on the server's interface, recorded; GSO segments a `sendmsg` from the telemetry rows | TSO/GSO by the kernel | GSO on by default | inherit |
| disk reads and page cache | `/proc/<pid>/io` `read_bytes` and `rchar` a MB; the page cache warm for every arm (a first untimed read), never evicted | the same reader as WT (*source*: one pipeline above both carriers, `transport-waste.md` §3) | the same | inherit: transport-blind |
| sockets and descriptors | `ls /proc/<pid>/fd` count; sockets by type from `ss` | one TCP socket a session (*source*, `websocket.rs`) | one UDP socket for all sessions (theory: quinn's endpoint) | inherit |
| admission places | the server's log of places taken and given back with times (the telemetry build) | one a session, freed when its task ends | the same | lever: how it leaves |
| an idle session holds | memory, places and CPU over 60 s after one frame | **unmeasured** past 10 s | **unmeasured** past 10 s | lever: keep-alives |
| a dying session holds | the client killed (SIGKILL) mid-fill: the time to the place's return, memory until then | *source*, `docs/WIRE.md` §The WebSocket mapping: keep-alive after 20 s idle, 4 probes 5 s apart, but "a peer that vanishes while the server is writing to it is not probed: the kernel's retransmissions end it, after `tcp_retries2` (about 15 minutes by default), not measured" | the idle timeout, 30 s (*source*, `docs/defaults.md`) | inherit the timeout; lever: none for a dead client |
| a reconnecting session holds | a dial while the old session lives (the downloader's re-dial, a native move): sessions, places and memory over the overlap | one re-dial: 1.15 s to open under `b1-40` (**measured**, `tcp-controllers.md` §12.1); the old socket's hold is unmeasured | the same unmeasured | lever: make-before-break holds two |

## 4 · Two things found while reading, with their action

* **`claude/release-v0` runs the WebSocket on the host's default controller.** `--ws-congestion` (default `bbr`) is PR 724,
  open into `claude/release-v0` and not in it (`server/src/transport/websocket.rs` at `987a442d2` sets no `TCP_CONGESTION`).
  The baseline the owner names exists only with PR 724 or a host whose default is `bbr`. *Action*: §5 runs the WebSocket
  arm with PR 724's commit on the run's branch; its merge is PR 724's own review's, not this page's.
* **No figure of the WebSocket's kernel memory exists.** Every memory comparison in §2 is RSS, which leaves out TCP's
  buffers. *Action*: §5 reads them; until it has, no page should state the WebSocket's memory a session as 0.1–0.2 MiB.

## 5 · The run, pre-registered

**Arms**, one release build of `series-server` with `lab-get,telemetry,lab-levers`, the product's defaults but where named,
`--max-sessions-per-address 128` (one runner is one address) and `--max-sessions 256`:

| arm | server | client |
| --- | --- | --- |
| **WS** | `--websocket`, the WebSocket's sockets on `bbr` (PR 724's `--ws-congestion bbr`, read back from the banner) | the product's downloader (`client/transport/`, `transport=ws`, `decode: false`) in headless Chromium |
| **WT** | the product's WebTransport, its default `bbr` | the same downloader, `transport=wt` |
| **NQ** | `--raw-quic` | `client/native`'s `native-fill`, one process a session, its default windows |

Every arm **at its best** inside the product: §5.6's advocates fix each arm's settings before the first counted row, and
the run uses them as amended.

**Cells.** Sessions at once N ∈ {1, 16, 64}, each session one dial, the fill of the exact 50-frame series of
`transport-waste.md` §3 (107 407 602 B), then close. Links, on the kernel link of `sent-bytes.md` §5 (three namespaces,
`netem` with a `tbf` child, in the router), 40 ms each way, **20 Mbit/s a session** (the `tbf` rate N × 20 Mbit/s):

| link | what |
| --- | --- |
| **clean** | no loss set |
| **r1** | `netem loss 1%` toward the client |
| **bursts** | `netem loss gemodel` with `b1-40`'s parameters (`lab/htj2k-transports`) |
| **police** | a token-bucket policer toward the client at the same rate, `c40-police`'s burst scaled by N |

A **pilot** first, uncounted: each link empty, a 30 s UDP and TCP flood from the server's namespace at N × 20 Mbit/s
(`lab/host/ceiling.py`, standard-library Python), with the router's softirq share. A link that does not carry N × 20 Mbit/s at 64 is run at the highest N it carries,
and the page says so before the counted rows.

**Order.** Per link and N, the three arms in a seeded Williams order (`lab/order.mjs`), 6 rounds, a fresh server a visit
(the first-session memory is what a fresh server shows, `transport-waste.md` §6), the server pinned to core 0 and the
clients to cores 1–3 (`taskset`). Two runs on two runners, each the full set; a run is one job a link. The seed and the
page's commit go into every row.

**Readings, per visit** (§3's methods): server CPU user and kernel; softirq on core 0; `VmHWM` rise; kernel socket memory
peak and mean (10 Hz); bytes sent and needed; packets each way; ACK datagrams received a MB; descriptors and places at
peak; fill time (client-side, a check that every frame arrived exact, not a result). `strace -c` in one separate visit per
arm, link and N, not counted. **The session holds**, one extra cell per arm on **clean** at N = 16: **idle** (one frame, 60 s
open), **dying** (SIGKILL at half the fill; the place's return time to 120 s, then the server's state recorded), **reconnect**
(a second dial at half the fill, the first left open 5 s, then closed).

**Saturation.** Core 0's busy share per second, the clients' cores' share, and the router's softirq. A visit where any
reaches 0.9 for over 1 s is **saturated**, reported, and no claim is made from it; a cell is claimed only if 5 of 6 rounds
are not saturated. Where WT or NQ saturate core 0 before WS does at the same N, that N is the finding (the server runs out),
and stated as the place, not a ratio.

**Predictions (theory), and what refutes each.**

* **P1, kernel memory.** At N = 64 on **police** and **bursts**, WS's peak socket memory summed is above 1 MB a session
  (unsent bytes behind a slow link, `tcp_notsent_lowat` unset). Refuted if under 0.25 MB a session on both.
* **P2, total memory.** Process plus kernel, WS stays under WT a session on every link: WT's 10 MB send window outweighs
  TCP's autotuned buffer. Refuted if WS's sum is at or above WT's on any link at N = 64.
* **P3, CPU.** WT and NQ each 3–6 × WS a MB at every N on **clean**. Refuted if under 2 × or over 8 × in either run.
* **P4, NQ against WT.** Bytes sent and memory within 10 % (the same sender); CPU a MB higher for NQ by its ACKs if its
  client acknowledges every second packet. Refuted if NQ's bytes differ from WT's by over 10 % on **clean** or **r1**.
* **P5, bytes.** WT and NQ above 1.5 bytes sent a byte needed on **police**; WS under 1.1. Refuted if WT under 1.2.
* **P6, dying.** WS's place is not back by 120 s; WT's and NQ's within 35 s. Refuted if WS's is back by 60 s.

**The rule.** Per cell and reading, the round-paired median ratio of each arm to WS, run 1 and run 2, judged by
`aa_rule.py --bar 0.05` as `sent-bytes.md` §7: a native cost **matches** the baseline when its ratio is `tie` or `better`
in both runs, **loses** when `worse` in both, else **not decided**. §1's split (server's or client's) is assigned from
NQ against WT: where NQ ties WT and both lose to WS, the cost is the server's.

**5.6 · Advocates, before the count** (done: §A1). One advocate per arm, each from a session that wrote neither this page nor any of
the three arms' code, reads the arm's code and this page and writes, as a dated amendment below, the settings that put its
arm at its best inside the product (flags, sysctls in the server's namespace, client settings), each with its source.
The run uses the settings as amended; a setting the product does not ship is run as a second copy of the arm, named.

**Fixtures and limits, set now.** One synthetic series (random bytes, `dbts_b1`'s frame sizes); a kernel link, not a radio;
GitHub's `ubuntu-24.04` runners, 4 cores, so the clients and the server share a machine and a kernel: the server's numbers
are its own process's, the softirq of the shared kernel is apportioned only by core; no phone, no lab host. Times from a
runner are quoted only between arms of the same run. N = 64 is the most; nothing is claimed past it or past the
saturation found.

## 6 · What the run cannot decide

The cost on a real NIC (TSO and UDP GSO offload in hardware), on the lab host, or at more than 64 sessions; a phone's
client side; the browser's own CPU. The view's series (smaller frames) only by the arithmetic of a MB.

## Amendments

### A1 · 2026-12-23, the three advocates, before any row

One advocate per arm, each a fresh session that wrote neither this page nor the arms' code, read-only; their reports are
condensed here, every *source* theirs with the file and line they read. quinn-proto 0.11.19 and quinn 0.11.11 were read
from the crates.io sources matching `scripts/patch_crate.sh`'s checksums (the repository's patches touch no acknowledgement).

**Copies added** (the product's flag or a sysctl in the server's namespace; "not shipped" where the default is not it):

| copy | what | shipped | where it runs |
| --- | --- | --- | --- |
| **WS-lowat** | `net.ipv4.tcp_notsent_lowat=16384`, as `lab/htj2k-transports/run.mjs:128` sets for every earlier WS row | no | every cell: §2's WS bytes are this copy's, not the product's |
| **WS-retries** | `net.ipv4.tcp_retries2=6` (about 25 s at the 200 ms least RTO, *theory*) | no | the dying cells only |
| **WT-bound**, **NQ-bound** | `--congestion bbr-bound` (`tuning.rs:20`, `loss_bound.rs`) | a flag, not the default | every cell |
| **WT-lean**, **NQ-lean** | `--congestion bbr-bound --send-window-follows-cwnd` | lab lever only | clean and police, N = 16 and 64 |
| **NQ-ackfreq** | the server asks for about Chromium's ACK rate through quinn's `TransportConfig::ack_frequency_config` (`config/transport.rs:248`, default `None`) | **needs a build**: a lab lever of the server | clean and police, N = 16 and 64 |

The main grid is WS, WS-lowat, WT, WT-bound, NQ, NQ-bound, in a Williams order over six; the lean and ACK copies are a
second order of their own in their cells. Kept as shipped, each sourced: the WebSocket's Nagle off and keep-alive
(`websocket.rs:132`, `:40–43`), its 64 KiB `CHUNK` and rustls's 16 KiB records; WT's GSO on and keep-alive off; no
`SO_SNDBUF`/`SO_RCVBUF` and no `tcp_wmem` change for any arm (`server.rs:312–320`; `docs/ingest/link.md:1366`). Not run:
`--segmentation-offload false` and a fixed `--send-window-bytes` (both lose in `sent-bytes.md` §9), a shorter idle timeout
(no ADR accepts it).

**§1's acknowledgement row, now read** (*source*): quinn's receiver acknowledges at once when the ack-eliciting packets since
its last ACK exceed `ack_eliciting_threshold`, default 1, so every second packet, and at once on a gap
(`connection/spaces.rs:651`, `:721`, `:747`); only the peer's ACK_FREQUENCY frame changes it (`:662`). So the lever is
**the server's** (it may ask), not the native client's; a P4 loss on ACKs without NQ-ackfreq is "quinn's receiver default".
quinn writes ACKs a batch of datagrams read, so the rate may be under 350 a MB: §5 reads it.

**Found: `native-fill` may not deliver its close** (*source*): `main.rs:200` calls `connection.close(0, "done")` and `main`
returns without `Endpoint::wait_idle()`, which quinn 0.11.11's `connection.rs:407–411` says may leave the CONNECTION_CLOSE
unsent, so the server holds the place and the session's memory to the 30 s idle timeout; an error exit never calls `close`.
*Action*: a fix row appended (the close awaited, tested and mutated) before the run; every NQ visit records the place's
return time either way.

**Protocol changes, each an advocate's point:**

* **Dying is two cells**: *killed* (SIGKILL; the client's kernel lives and resets the server's next segment, which favours
  WS, *theory*) and *vanished* (the router drops all of that client's traffic). P6 is judged on *vanished*.
* **Softirq on all four cores**, not core 0: TCP's ACK processing and paced sends run in softirq and timers anywhere.
* **Packets a MB** from the router's `tc -s` counters toward and from the server, not the server's veth counters, which
  count GSO/TSO super-packets. veth carries TCP unsegmented: WS's per-packet CPU is a floor (a limit, §Fixtures).
* **UDP** `/proc/net/snmp` `SndbufErrors` and `RcvbufErrors` in the server's namespace, each visit; context switches of the
  server each visit, since pinning to one core gives tokio one worker, not the deploy's shape (said in the result).
* **The idle cell records whether the session survived** its 60 s (WT's and NQ's idle timeout is 30 s with keep-alive off):
  a closed session is a lost session, not a cost won. NQ joins the idle and reconnect cells only if the run row builds
  `native-fill` a hold and a second dial; otherwise those cells are WS and WT only, and the page says so.
* **`native-fill`**: one process a session (its own socket and port, as N devices), `TOKIO_WORKER_THREADS=1`; its byte-for-byte
  check of every frame stays and loads the clients' cores, so each NQ visit reports them.
* **No server-side loss is claimed** on police or bursts until the bound and lean copies have run beside the plain arm.

**Predictions amended**: P1 is judged on WS (no lowat) and is predicted refuted on WS-lowat; P4 adds: NQ's ACKs received a MB
3–5 × WT's, refuted under 2 ×; NQ-ackfreq within 1.5 × WT's. P6 on *vanished*: WS's place not back by 120 s, WS-retries' by
40 s, WT's and NQ's (with the close fixed) within 35 s.

### A2 · 2026-12-23, the run's departures, before any counted row

Written by the session that builds and runs §5, each a departure the runner or the page's own text forces; nothing in
the predictions or the rule changes.

* **WS′, the baseline's A/A copy, joins both orders.** The rule is `aa_rule.py` as `sent-bytes.md` §7, which judges an arm
  against its reference by a second copy of the reference run in the same rounds; §5 and §A1 named none. The main order
  is WS, WS′, WS-lowat, WT, WT-bound, NQ, NQ-bound: a Williams order over seven, each cell's rows offset by a seed.
* **The second order** is WS, WS′, WT, NQ, WT-lean, NQ-lean, NQ-ackfreq on **clean** and **police** at N = 16 and 64,
  six rounds, so each copy meets the baseline and its plain arm in its own rounds. NQ-ackfreq is
  `--ack-every 10`, a new lab lever (`ack_frequency_config` with `ack_eliciting_threshold` 9): one acknowledgement every
  ten packets, five times fewer than quinn's every second, the factor §A1 and the owner's paragraph give Chromium (*theory*; the run reads both).
* **police** (review m3): the server's packets are policed as they enter the router (`tc` `matchall` with `action
  police rate` N × 20 Mbit/s `burst` 25 000 × N B, drop), ahead of the same `netem` and `tbf` as **clean**.
* **The pilot's flood**: `lab/host/ceiling.py` stops at 200 Mbit/s (its `MAX_MBPS`), under N × 20 at N = 16 and 64, so
  `lab/load-by-transport/flood.py` (standard library) floods TCP (N connections) and UDP (N paced flows) for 30 s at
  N × 20 Mbit/s; the pilot then runs one uncounted visit per arm at each N (review m4), which shows whether the clients saturate.
* **The build**: `lab-get` is no longer a feature of `series-server`; the arms are built with `telemetry,lab-levers`.
  PR 724's server commit is cherry-picked; its `host-setup` step is not (the runner's namespaces set `bbr` themselves).
* **The link as `sent-bytes.md` §5 built it**: each endpoint's `gso_max_segs` is 1, so segmentation happens in each
  sender's kernel in software, as on a NIC without offload, and the router counts wire packets. 40 ms each way as §5
  writes (80 ms round trip); **bursts** takes `b1-40`'s chain (p 0.2525 %, r 25 %), not its delay.
* **Readings as built** (`lab/load-by-transport/run.mjs`, `readings.mjs`): kernel memory is the sum over the server's
  sockets in its namespace (`ss -tumn -a`, 10 Hz) of `r + w + f` for TCP and `r + t + f` for UDP; a QUIC session's place
  returns at its `session path` log line, a WebSocket's when its socket leaves ESTAB and CLOSE-WAIT; saturation is read
  in one-second bins, two running at 0.9 or more, from the clients' first navigation (the browser's launch and its
  contexts are the rig's, before it: the smoke's 16 sessions saturated the clients' cores while launching); the dying cells act 21.5 s after the clients start (half the 43 s a fill
  takes at 20 Mbit/s), **vanished** being `netem loss 100%` both ways in the router, then the clients killed; **idle**
  survives if frame 1, asked after 60 s, arrives within 10 s.
* **NQ is in the killed and vanished cells**, which need no build, and **not in idle and reconnect** (`native-fill` has
  no hold or second dial, §A1); WS-retries is in both dying cells.
* **Clients**: one headless browser a visit, each session its own context, the runner's Google Chrome (as
  `sent-bytes.md`); every frame's SHA-256 checked in the page, as `native-fill` checks every byte.
* **strace** runs once per arm, link and N, in its own job (`trace`), not counted. A job is one link and one order of a
  run; the visit's limit is 180 s until the pilot sets it.

### A3 · 2026-12-23, after the pilot and before any counted row

The pilot (run 51401874358, one job a link, rows `lab/load-by-transport/rows/pilot/`, not counted): the flood, then one
visit per arm (the ten of §A1 and §A2) at each N. *Measured*, GitHub `ubuntu-24.04` runners, 4 cores:

| link | N = 1: TCP / UDP carried of 20 Mbit/s | N = 16: of 320 | N = 64: of 1280, core 0 busy in the UDP flood | arms saturated at 16 / 64 |
| --- | --- | --- | --- | --- |
| clean | 19.1 / 19.3 | 306 / 309 | 873 / 939, 0.99 | 8 / 10 of 10 |
| r1 | 1.5 / 19.3 | 28 / 309 | 105 / 1018, 0.98 | 1 (WT) / 10 |
| bursts | 3.7 / 19.3 | 44 / 309 | 166 / 1130, 0.92 | 1 (WT) / 10 |
| police | 19.1 / 19.3 | 306 / 309 | 1146 / 755, 0.65 | 0 / 8 |

(TCP under random loss carries what its controller allows, not the link's rate; UDP is the link's reading.) **No link
carries N × 20 Mbit/s at N = 64** on these runners, and every arm's visit there is saturated, server and clients both. By
§5's own rule the counted run is **N = 1 and 16**; N between 16 and 64 was not searched. The second order runs at N = 16
only; the held cells at 16 as written. **Where the runner saturates**: the router's `netem`, `tbf` and bridge run in
softirq on the core that sends, so core 0 carries the link's work for the server's direction beside the server (its
softirq share 0.35–0.41 at N = 16 on **clean**, 0.52–0.75 at 64); the server's system time includes the part done in its
own context. Every arm pays it for the same bytes; the per-arm CPU is the server's process with that included, a limit
stated with every CPU figure. The visit's limit stays 180 s (the slowest pilot fill at N = 16, 58.7 s, × 3).

### A4 · 2026-12-23, the user timeout's rerun, before its first row (pre-registered by the fix's session)

*Decides:* whether `TCP_USER_TIMEOUT` at 30 s on the WebSocket's listener (`claude/ws-dead-reader`, cherry-picked here)
returns a vanished reader's place as QUIC's idle timeout does, and leaves the other held cells as they were. Each outcome:
all WS places back within 35 s, the fix goes to review as it is; back later than 35 s or not at all, the timeout is not
reaching the accepted socket or not ending it, and the fix is reworked before review; an idle session lost, the timeout
ends a live page's session, and the fix is withdrawn. *Theory*: the retransmission timer ends a connection whose data
has gone unacknowledged for the user timeout, and the keep-alive timer ends an idle one at its first probe tick past it
(Linux `tcp_timer.c`); a place returns at the next 10 Hz reading after that.

*The run*: the held order on **clean**, N = 16, `--arms WS,WT --rounds 6 --run fix`, its own seed; everything else as
§A2 and §A3 (one job, a GitHub `ubuntu-24.04` runner; WS-retries and NQ left out, the fix touching neither).
*Predictions*, each judged on all six rounds:
* **F1, vanished**: every WS place back within 35 s of the drop. Refuted if any is not back by 60 s.
* **F2, idle**: all 16 WS sessions survive 60 s, as before. Refuted by one lost.
* **F3, killed and reconnect**: WS's places back within 0.5 s, as before (0.08–0.31 s). Refuted by one later than 2 s.
* **F4, WT**: unchanged, vanished and killed 30.0–30.2 s, idle all surviving. Refuted by a WT place outside 29–35 s.

*Limits*: one runner's kernel, the emulated link, desktop Chrome headless; seconds here are a kernel timer's behaviour
on the runner, not a phone's.

### A5 · 2026-12-23, nginx's WebSocket tunnel and a vanished reader, before its first row (pre-registered by the tunnel fix's session)

*Decides:* whether, behind nginx (`deploy/README.md` §The WebSocket on 443), a vanished reader's WebSocket place returns
as it does without nginx (§A4), and if not, which of nginx's two levers returns it: keep-alive on the 443 listener
(`so_keepalive=20s:5s:2`) or that and `send_timeout 30s` on `/id/` (`claude/ws-tunnel-dead-reader` 96e2659ba). Each
outcome: WS-nginx's places back within 35 s in both vanished cells, no change to nginx and the fix withdrawn; else the
simplest arm with every place back within 35 s in both vanished cells and every idle session surviving is the fix
(keep-alive alone if it does, both levers only if it misses mid-fill); none, the fix reworked before review.

*Theory, source* (nginx `src/http/ngx_http_upstream.c`, `ngx_http_upstream_process_upgraded`, line 3486 at
`release-1.28.0`; the function's text is identical at `release-1.24.0`, `1.28.0`, `1.29.4`, `1.29.8` and `1.30.0`,
compared by this session 12-23). The tunnel arms three timers and none on the reader's side for reading:

```
        ngx_add_timer(upstream->write, u->conf->send_timeout);
        ngx_add_timer(upstream->read, u->conf->read_timeout);
        ngx_add_timer(downstream->write, clcf->send_timeout);
```

the last only `if (downstream->write->active && !downstream->write->ready)`, that is, while the reader will not take
bytes. Linux `net/ipv4/tcp_timer.c` at v6.8: `tcp_keepalive_timer` ends a connection with nothing in flight after the
keep-alive time and its probes (with `TCP_USER_TIMEOUT` set, at `elapsed >= msecs_to_jiffies(user_timeout) &&
icsk->icsk_probes_out > 0`); `tcp_probe_timer` ends one whose peer's window stays zero for the user timeout ("if the
socket is orphaned or the user specifies TCP_USER_TIMEOUT, we kill the socket when the retry count and the time
exceeds the corresponding system limit"). Derived from these, for a server with §A4's 30 s user timeout (cherry-picked
here) behind nginx:

* **vanished-idle**, WS-nginx: the server's peer is nginx, which answers, and nginx reads the reader with no timer: held
  until `proxy_read_timeout 1h`. Mid-fill, WS-nginx: nginx's writes to the reader stop, its buffer fills, it stops
  reading the server, the server's socket sees a zero window and ends it 30 s later (`tcp_probe_timer`), before nginx's
  60 s default `send_timeout`. With keep-alive (20 s, then 2 probes 5 s apart) the idle tunnel's socket errors 30 s
  after its last byte, nginx closes the tunnel and the server reads the close.

*The run*: order `tunnel` on **clean**, N = 16, arms WS (direct, as §A4), WS-nginx (deploy/nginx without either lever),
WS-nginx-keepalive (the listener's alone), WS-nginx-fix (both), in the Williams order seeded as §A2; cells
**vanished** (mid-fill, as §A2), **vanished-idle** (the `idle` page, frame 0 fetched, the same drop at 21.5 s, places
watched 180 s), **idle** (as §A2); six rounds, `--run tunnel`; nginx in the server's namespace on 443, built by
`nginxConf` from `deploy/nginx/entrypoint.sh` and `websocket.conf` (its test checks the three forms differ by the two
levers alone). A place is the server's socket on 4433, as §A2; nginx's tunnels on 443 and its error log's reasons are
recorded beside it. *Predictions*, each judged on all six rounds, seconds from the clients' kill after the drop:

* **T1**, WS-nginx, vanished-idle: no place back by 180 s. Refuted by one back within 60 s.
* **T2**, WS-nginx, vanished: every place back within 35 s, by the server's user timeout (nginx's log names no client
  timeout). Refuted by one later than 45 s.
* **T3**, WS-nginx-keepalive and WS-nginx-fix, vanished-idle: every place back within 35 s. Refuted by one later than 45 s.
* **T4**, every arm, idle: all 16 sessions survive. Refuted by one lost.
* **T5**, WS, both vanished cells: every place back within 35 s (§A4's F1 and its keep-alive with the user timeout).

*After the smoke* (run 51443179584, one round, `rows/smoke/tunnel-smoke-clean.jsonl`, not counted; nginx 1.24.0 on the
runner), two readings change and no prediction: a visit now watches until nginx's tunnels have closed too, not only the
server's places (the smoke stopped at the places, so a tunnel nginx still held went unread), and nginx's reasons are
its error log's messages, each counted. T2's "by the server's user timeout" is read as the place returning before
nginx's tunnel closes.

*Limits*: the runner's distro nginx (its version in every row; the product's image is 1.29), one process
(`master_process off`, `user root` inside the user namespace), no `http2 on` on the listener (the WebSocket is HTTP/1.1
either way, *theory*); the page served beside it, not by nginx, so a keep-alive's cost to the page's own connections is
not read here; one runner's kernel, the emulated link, desktop Chrome headless; seconds are kernel and nginx timers on
the runner, not a phone's.

## 7 · Results, 2026-12-23

**Run.** Workflow run 51411941859 at `062401aa7`, the protocol as amended at `cf5c911b1` (§A2, §A3) pushed before it;
the held cells' run 2 again as run 51417121178 after the driver stopped on a `/proc` race (its partial rows in
`rows/stopped/`, not counted). 912 counted visits (main 672, second 168, held 72), every frame of every fill visit exact,
none timed out; rows in `lab/load-by-transport/rows/counted/`, `strace` visits in `rows/trace/`, the tables by
`python3 lab/load-by-transport/summary.py lab/load-by-transport/rows/counted`. **Fixtures and limits**: one synthetic
series (`dbts_b1`'s 50 frame sizes, random bytes, 107 407 602 B); GitHub `ubuntu-24.04` runners, 4 cores, the server on
core 0 with the router's softirq (§A3), the clients on 1–3; a kernel link, not a radio, 40 ms each way, 20 Mbit/s a
session; Chrome 158 headless; `native-fill` one process a session; **N = 1 and 16 only** (§A3); no phone, no lab host,
no real NIC offload. Times are quoted only between arms of one run.

**Saturation** (*measured*, §5's rule): at N = 1 no visit; at N = 16 the server's core reached 0.9 for over 1 s in WT's
visits only on the main grid (clean 5, r1 6, police 4, bursts 1 of 12), so WT at 16 is claimed only on bursts. In the
second order's police run 2 every WS, WS′, WT and NQ visit saturated core 0 (a slower runner): that run claims nothing,
so no copy is decided on police. **The place the server runs out first is WT's at N = 16** (WS and NQ did not, in the
same rounds), stated as the place, not a ratio. No miss: no visit failed or timed out.

**Medians a visit, main grid, both runs** (*measured*; × is the round-paired ratio to WS; CPU is the server process's
user + system a MB needed, the router's softirq done in its context included, §A3; memory is `VmHWM` rise plus the
kernel's socket bytes at peak, a session):

| link, N | WS: CPU ms/MB · memory MB · sent/needed · packets in /MB | WT | NQ | WT-bound | NQ-bound | WS-lowat |
| --- | --- | --- | --- | --- | --- | --- |
| clean 1 | 1.02 · 9.47 (kernel 4.19) · 1.040 · 355 | ×22.4 · 16.7 · 2.13 · 765 | ×9.8 · 16.5 · 1.54 · 382 | ×4.8 · 16.5 · 1.07 · 97 | ×8.8 · 16.4 · 1.06 · 354 | ×2.6 · 6.68 · 1.04 · 403 |
| clean 16 | 2.21 · 8.45 (3.64) · 1.054 · 324 | ×7.3 · 15.4 · 2.50 · 451 (sat.) | ×7.6 · 15.7 · 2.59 · 424 | ×2.6 · 15.0 · 1.08 · 85 | ×4.6 · 15.5 · 1.10 · 353 | ×2.4 · 7.19 · 1.14 · 319 |
| r1 1 | 0.93 · 9.50 (4.20) · 1.050 · 364 | ×20.7 · 16.7 · 2.14 · 710 | ×12.4 · 16.4 · 1.31 · 373 | ×6.3 · 16.5 · 1.08 · 122 | ×11.1 · 16.4 · 1.07 · 356 | ×2.6 · 6.83 · 1.05 · 374 |
| r1 16 | 2.48 · 8.50 (3.70) · 1.074 · 300 | ×8.6 · 15.3 · 2.41 · 499 (sat.) | ×7.2 · 15.7 · 2.52 · 433 | ×2.5 · 14.2 · 1.13 · 116 | ×4.3 · 14.7 · 1.14 · 355 | ×2.8 · 7.31 · 1.34 · 255 |
| bursts 1 | 0.84 · 9.51 (4.20) · 1.052 · 362 | ×23.8 · 16.8 · 2.26 · 784 | ×12.6 · 16.4 · 1.23 · 361 | ×6.8 · 16.5 · 1.06 · 88 | ×11.2 · 16.4 · 1.06 · 353 | ×2.9 · 6.89 · 1.05 · 393 |
| bursts 16 | 2.04 · 8.54 (3.73) · 1.074 · 306 | ×8.2 · 15.3 · 2.38 · 481 | ×8.0 · 15.8 · 2.53 · 433 | ×2.6 · 14.6 · 1.10 · 95 | ×4.8 · 14.7 · 1.12 · 353 | ×2.5 · 7.31 · 1.26 · 267 |
| police 1 | 1.07 · 9.48 (4.20) · 1.067 · 371 | ×19.2 · 16.6 · 2.07 · 689 | ×10.7 · 16.5 · 1.93 · 387 | ×5.9 · 16.5 · 1.10 · 127 | ×8.8 · 16.4 · 1.10 · 352 | ×2.8 · 6.54 · 1.07 · 408 |
| police 16 | 2.75 · 8.44 (3.65) · 1.098 · 325 | ×5.5 · 15.5 · 2.63 · 456 (sat.) | ×6.0 · 15.8 · 2.76 · 427 | ×2.1 · 14.9 · 1.09 · 88 | ×3.6 · 15.3 · 1.10 · 351 | ×2.1 · 7.16 · 1.55 · 280 |

WS′ against WS, the A/A check: `tie` in both runs in 34 of the 56 cell-readings, the rest `not conclusive` in a run;
never `worse` or `better`. The QUIC arms' kernel socket memory is 0.002–0.07 MB a session against WS's 3.6–4.2.

**Second order, clean, N = 16** (*measured*, both runs, no visit saturated): NQ-ackfreq cuts NQ's packets toward the server
from 1.31 × WS's a MB to 0.52 × and its CPU from 8.1 × to 5.6 ×, its bytes unchanged (2.43); WT-lean 2.65 × WS's CPU and
1.08 bytes a byte, NQ-lean 4.65 × and 1.10.

**The held cells** (clean, N = 16, run 1; run 2 below when it lands): **idle**, all 16 WS and WT sessions survived 60 s
in every round (Chrome keeps the WebTransport session alive with keep-alive off at the server); **reconnect**, every place
back 0.27–0.31 s after the fill, WT sending 3.14 bytes a byte needed and WS 1.25; **killed**, WS's and WS-retries' places back in
0.08–0.28 s, WT's and NQ's in 30.1–30.2 s (the idle timeout); **vanished**, WS's 16 places still held at 120 s in all six
rounds, WS-retries' back in 41.4–49.4 s, WT's and NQ's in 30.0–30.2 s.

**Predictions** (each against its rows; N = 64 was not run, so the N = 64 ones are judged at 16 and say so):
* **P1 holds at N = 16**: WS's kernel memory on police and bursts 3.6–3.8 MB a session in both runs, over 1 MB. Its
  amendment's companion **misses**: WS-lowat is 2.3–2.6 MB, not under 0.25.
* **P2 holds at N = 16**: WS's memory 8.3–8.6 MB a session against WT's 15.2–15.6 on every link and run.
* **P3 refuted**: WT 21–23 × and NQ 9.5–12 × WS's CPU a MB at N = 1 on clean, over 8 × in both runs; at 16, 7.1–7.7 ×.
* **P4 refuted**: NQ's bytes 22–47 % under WT's at N = 1 on clean and r1 (within 10 % at 16); NQ's packets toward the
  server a MB are 0.5 × (N = 1) to 0.9 × (16) WT's, not 3–5 ×. Per packet sent, quinn's receiver and Chrome's acknowledge
  alike on `bbr` (0.23–0.49), where the sender overflows the queue and every gap is acknowledged at once; on `bbr-bound`
  Chrome's is 0.12–0.17 and quinn's 0.46–0.49, the 3–4 × §A1 read in source. NQ-ackfreq is within 1.5 × WT's (0.35 ×).
* **P5 holds**: on police WT 2.07 / 2.63 and NQ 1.93 / 2.76 bytes a byte (N = 1 / 16), WS 1.07 / 1.10.
* **P6 holds**: WS's vanished place not back by 120 s; WT's and NQ's within 35 s. WS-retries' 41–49 s misses its 40 s.

**Verdict by §5's rule** (WS on BBR the baseline; `aa_rule.py --bar 0.05` per run, WS′ the A/A copy; scope: the fixtures
above, N = 1 and 16): **the native client as shipped (NQ) does not match the baseline**. It loses in both runs on the
server's CPU a MB (every cell), its memory a session (every cell: 15.7–16.5 MB against 8.4–9.5), and the bytes it is
sent (every cell); it **matches**, better, on kernel socket memory (every cell). With `--congestion bbr-bound` (NQ-bound),
the bytes fall to 1.06–1.14 a byte and match only on police at 16; CPU and memory still lose. **§1's split**: NQ is within 4 % of WT
on memory at every cell (both lose), so the memory is the server's; on CPU and bytes NQ is near WT at N = 16 and under
it at N = 1, so at 16 they are the server's and at 1 part is the browser's (Chrome draws 2.1 × the bytes, NQ 1.2–1.9 ×).
Where the link, not the decode, binds: everywhere here, no client decodes.

**Actions** (§Rules of the queue file: a problem found gets its action the same day): the WebSocket holding a vanished
reader's place past 120 s gets a fix row and its review (the dead reader, review m6); the QUIC arms' twice-the-bytes and
their CPU move the open `bbr` or `bbr-bound` question in `docs/transport/design.md`, the owner's; NQ-ackfreq's CPU cut is a
lab lever's, recorded in `docs/native/design.md` as a measured option, not built into the product here.

### 7.T · 2026-12-23, nginx's WebSocket tunnel and a vanished reader (§A5)

Run 51446986333 (workflow `ws-tunnel-dead-reader`, `claude/ws-tunnel-dead-reader-run` 0148c6274, page §A5 at 92f46476b,
seed 553), rows `lab/load-by-transport/rows/tunnel/tunnel-clean.jsonl` (72 visits, none crashed). *Fixtures*: one GitHub
`ubuntu-24.04` runner, 4 cores; **clean**, N = 16; Chrome 158.0.8127.88 headless; nginx 1.24.0 (Ubuntu) in the server's
namespace, one process; the server with §A4's user timeout. Four vanished visits had the clients' cores saturated
(WS-nginx r1, WS-nginx-keepalive r1 and r3, WS-nginx-fix r3, all by the clients, during the fill); the places' times are
kernel and nginx timers and are given for all six. *Measured*, seconds from the clients' kill after the drop, the last
of the 16 places (and nginx's tunnels) over six rounds:

| arm | vanished (mid-fill): places back | its tunnels closed | vanished-idle: places back | its tunnels closed | idle: sessions surviving |
| --- | --- | --- | --- | --- | --- |
| WS (direct) | 30.2–31.2 | — | 11.7–13.1 | — | 16 of 16, six of six |
| WS-nginx (as deployed) | 30.4–30.5 | 60.0–60.2 | **none of 16 by 180 s**, six of six | none by 180 s | 16 of 16, six of six |
| WS-nginx-keepalive | 30.4–30.6 | 60.0–60.3 | 11.7–12.5 | 11.7–12.5 | 16 of 16, six of six |
| WS-nginx-fix (both levers) | 30.0–30.2 | 30.0–30.2 | 11.9–12.6 | 11.8–12.5 | 16 of 16, six of six |

nginx's log, vanished: "client timed out (110: Connection timed out) while proxying upgraded connection", one a tunnel
(16 a visit; 14 and 15 in WS-nginx-keepalive's r2 and r5, where 2 and 1 sessions had finished their whole fill before
the drop, 100 and 50 frames exact, and closed normally); vanished-idle, no message logged at `info` for any arm.

* **T1 holds**: WS-nginx's idle reader that vanished keeps all 16 places and nginx's 16 tunnels past 180 s, every round.
* **T2 holds**: mid-fill, the place returns at 30.0–30.6 s through nginx in every nginx arm, before nginx's tunnel closes
  (60 s, its default `send_timeout`, or 30 s with the lever): the server's own user timeout on nginx's zero window.
* **T3 holds**: with keep-alive on 443, vanished-idle places back in 11.7–12.6 s (30 s after the reader's last byte, the
  page idle since frame 0, so about 12 s after a drop at 21.5 s).
* **T4 holds**: every idle session survives in every arm. **T5 holds**: WS direct, 30.2–31.2 s and 11.7–13.1 s.

**Verdict by §A5's rule** (scope: the fixtures above, the server with §A4's user timeout): behind nginx as deployed a
vanished idle reader's place is not returned; **keep-alive on the 443 listener alone** returns it in both vanished cells
within 35 s and ends no idle session, so it is the fix and `send_timeout 30s` is withdrawn: it shortens only nginx's own
hold of a mid-fill tunnel, 60 s to 30 s, not the server's place. Without §A4's user timeout the mid-fill place would wait
for nginx's 60 s `send_timeout` (*theory*, not run here). What keep-alive costs the page's own connections on 443, one
probe and its acknowledgement per 20 s idle until nginx's `keepalive_timeout` closes them, is *theory*, not read here.

## For the owner, in plain words

*Rewritten 2026-12-23 with the run's results; the earlier text said, before any row, that the app's library acknowledges
about five times as often as Chrome: measured, that holds only once the server stops overfilling the queue
(`bbr-bound`); on today's default both acknowledge about as often.*

A phone app that talks to our server over QUIC directly is served by the same code as the browser's WebTransport, and
the run shows it costs the server what the browser does, not what the WebSocket does. Against the WebSocket on BBR, per
megabyte, the server spends about 10 to 13 times the processor time for one app reader and 6 to 8 times with sixteen
(the browser's WebTransport 19 to 24 times and 5 to 9 times); it holds about 16 MB of memory per reader against the
WebSocket's 8.4 to 9.5 MB, counting the kernel's buffers, which are almost all of the WebSocket's share; and it sends
1.2 to 2.8 times the bytes the reader needed, where the WebSocket sends 1.04 to 1.10. Those costs are the server's: they
come from its QUIC sender, and the server option that bounds its sending (`bbr-bound`) brings the bytes down to 1.06 to
1.14 and the processor time to 2 to 11 times the WebSocket's. Asking the app's library to acknowledge less often cut the
processor time by about a third in the one setting tried. One thing found against the WebSocket: when a reader's network
vanishes, the WebSocket keeps that reader's place for two minutes or more (still held when the test stopped looking, every time), where QUIC
frees it in 30 s; a fix is queued. Behind the web server that fronts the WebSocket in deployment, a reader who
vanishes while idle kept the place for the web server's hour, past three minutes in every test; the web server's own
connection check every 20 s returns it in about 12 s and a vanished reader mid-fill in 30 s, and no live idle reader is cut. These are cloud test machines with sixteen readers at most; the test machine itself
ran out at sixty-four, so nothing is said past sixteen. Whether to make the bounded sender the default is your
decision, already open; this run adds that it also cuts the server's processor time and the bytes for both the browser
and the app.
