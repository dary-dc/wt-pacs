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

## For the owner, in plain words

A phone app that talks to our server over QUIC directly does not get a different server: it is served by exactly the code
that serves the browser's WebTransport. So most of what WebTransport costs the server today, the app costs too: about four
to five times the processor work per megabyte of the WebSocket, ten or more megabytes of memory per reader while a
series fills, and, behind a traffic policer, more than twice the bytes it needed. Those are the server's to fix, and fixing
them helps the browser and the app alike. The app can change two things on its own, and the server a third: how often it acknowledges (by the library's
default it acknowledges about five times as often as Chrome does, which the server can ask it not to), how much it lets the server send ahead,
and closing its connection when it leaves so the server's place is freed at once. One thing the comparison has missed so
far: the WebSocket's memory has only ever been counted inside the server's process, but TCP keeps its buffers in the
kernel, up to about 4 MB a connection, so the WebSocket looks cheaper on memory than it may be. The run in §5 counts both,
with 1, 16 and 64 readers at once, on clean, lossy, bursty and policed links, and says where the test machine runs out.
