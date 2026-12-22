# SERVER: the defence

Read: the skeptic's page `/tmp/wt-ledger/docs/queue/COMPLEXITY-SERVER/page.md`; at `aa8e4958e` (detached worktree
`/tmp/wt-rel`) `server/src/` (link, planner, server, series_tree, read_path's slot constant), `patches/`,
`deploy/compose.yml`, `deploy/README.md` §Health, `client/viewer/head.js` and `viewer.js` (who reads `ws_url`), and the
evidence lines each argument cites in `docs/adr/disk-access.md` (DA), `docs/transport/transport-conclusions.md` (TC),
`docs/adr/stream-shape.md`, `docs/transport/evidence/admission.md`, `docs/ARCHITECTURE.md`, `docs/WIRE.md`,
`docs/defaults.md`, `docs/merge-readiness.md`; `git log`/`git show` for each mechanism's first commit and fixes. Not
read: other skeptics' pages, the queue's status files (the evidence docs sufficed), quinn-proto's source (not in this
host's cargo registry, so Q1's default is recalled, labelled *source, recalled, not read here*). Nothing was run. Every
number below is from the tree's docs with its label; the fixtures are the skeptic's: loopback, the userspace relay with
picked profiles, a 4-core host, a cloud container, one home Wi-Fi evening. Nothing in this area has been measured on a
phone over cellular, and no defence below claims past that.

## Marks

| # | Mechanism | Mark | One-line reason | Experiment if any |
|---|---|---|---|---|
| 1 | repeated-Initial reply patch | **skeptic holds** | Off in the default build; its one edge over the owner's chosen setting (~220 ms on 0.8 % of Chromium opens at 1 % loss) is lab-only | — |
| 2 | `bbr-bound` | **skeptic holds** | Failed its own pre-registered rule; its CoDel/queue gain was read on runs every one of which was `VOID` | — |
| 3 | planner `served` / `fill_resumes` | **skeptic holds** | Inert unless a lab flag sets it; the owner's proposal it serves is undecided and can live behind `lab-levers` | — |
| 4 | lab arms in product types | **skeptic holds** | Each is off in every deployment; the stall has a real test purpose, which `cfg(feature = "lab-levers")` keeps | — |
| 5 | raw QUIC (`--raw-quic`) | **defence holds** (weakly) | No reader uses it, but the owner's recorded decision is to keep the native path merged; off by default since the review | — |
| 6 | io_uring ring | **only an experiment tells** | Threads at many concurrent cold sessions is a real scale claim; P0 never ran | reduced P0, below |
| 7 | four tile slots | **only an experiment tells** | Server-side win measured (−42.1 % p50 cold); whether a reader sees it on a link is predicted, not measured | 1 vs 4 slots through the relay |
| 8 | `cubic-restart` | **only an experiment tells** | The arm that won the only real-wireless evening; deleting it removes the comparison T1 needs | T1 rerun under ranked streams |
| 9 | frame buffer pool | **only an experiment tells** | +7.4 % asks/s measured, and most memory at rest is the allocator's, not the pool's; the no-pool arm never ran | `POOL_CAP = 0` arm |
| 10 | WebSocket carrier | **defence holds** | Guards "no session at all" on a UDP-blocking network or a browser without working WebTransport; judged by that failure | 10 s bound at 300 ms / 3 % (skeptic's) |
| 11 | GSO cap patch | **defence holds** | −9 to −21 % CPU per ask at the shipped 24 and p99 −25 % at depth 1, owner-adopted; stock 10 has the same cliff | — |
| 12 | health probe | **defence holds** | 115 lines turn "a hung server reports healthy" into a visible `unhealthy`, and hold `web` off a dead server | — |
| 13 | 2 s finish grace | **only an experiment tells** | A data-loss guard by theory (closing the connection discards unacked frames); never counted | grace 0 vs 2 s, control FIN after last ask |
| 14 | admission | **defence holds** | The skeptic already keeps the guard; only its two numbers are guesses | thousand-stalled-sessions (skeptic's) |
| 15 | digest pairing | **skeptic holds** | Every digest is refused after a wasted reopen; it waits on a v2 bundle not built | — |
| Q1 | `migration(true)` | **defence holds** | The mechanism is measured: one endpoint survived 16 of 16 port rebinds; the line pins it against a default change | read quinn-proto 0.11.19 `ServerConfig::new` |
| Q2 | `ASKS_AHEAD = 8` | **defence holds** | It is also the bound on a greedy client's asks in memory (its stated reason), at zero lines of cost | — |
| Q3 | one store a series | **skeptic holds** | Memory saved is trivial at the product's series sizes (64 B–5.4 KB a session); the map costs ~110 lines | — |
| Q4 | default `bbr` | **only an experiment tells** | Chosen on relay evidence under ranked streams; the one Wi-Fi evening favoured `cubic-restart` before ranks | same run as 8 |

## Arguments

### 1. The repeated-Initial reply
* **Added by** `5b5d68c35`, 2026-10-13: "a server answers a client's repeated Initial once a connection with its
  unacknowledged handshake flight … two tests, each failing without it". Behind `lab-levers` since `f866da469`, 2026-11-11.
* **Measured by** TC:1866–1941 (*measured*, relay, quinn 0.11.11/0.11.18). Cell A (first flight dropped on purpose): +699.5 to
  +701.0 ms on Chromium. Cell B (1 % loss each way, 80 ms): the opens that lose part of the flight "were ready at **248–252 ms
  in R**, 1 166–1 174 in T and 467–471 in H" (TC:1902–1903).
* **The case the skeptic missed.** R beats the owner's chosen H by about 220 ms there (TC:1935: "in B it is 220 ms ahead of H
  on the 0.8 % of Chromium opens that lose part of the first flight"). On a phone at 1 % loss, about one open in 125
  (*derived* from the relay; unmeasured on a phone).
* **What broke before it.** Nothing; an optimisation, not a fix.
* **Mark: skeptic holds.** The owner read H over R on 2026-10-14 knowing the 220 ms; the patch ships in no deployment.

### 2. `bbr-bound`
* **Added by** `45326d33b`, 2026-10-09: "a round losing over 2 % sets inflight_hi to max(in-flight, 0.7 × BDP) … the default
  stays cubic-restart".
* **Measured by** TC:555–637 (*measured*, relay, 4-core host). Cell 1, LTE-good with CoDel: standing queue 206 ms (`bbr`)
  against 49.9 ms; cell 3: 927 packets lost against 17 401.
* **The case the skeptic missed.** A shared cellular bottleneck with AQM: a 206 → 50 ms standing queue is what the phone's
  next ask and other traffic would feel. But TC counts "**16 of 21 visits `VOID`**, every `bbr` and `bbr-bound` visit" in
  that cell, so the gain stands on voided runs.
* **What broke before it.** Nothing.
* **Mark: skeptic holds.** It fails its rule on cell 2 alone (+375 ms at 4 %, 0 of 5 rounds lower); TC's option D retires it.

### 3. The planner's `served` set and `fill_resumes`
* **Added by** `4087e2df2`, 2026-10-22: "server, lab-levers only: --fill-resumes-after-asks … The default build is unchanged
  and refuses both".
* **Measured by** nothing: `docs/WIRE.md:176–178`, "Proposed 2026-10-15 … Nothing changes before the owner's yes".
* **The case the skeptic missed.** The problem it answers is measured: an ask ends the fill and "the fill pays for the
  re-ask" (WIRE:180–185). It is the half-built answer to a real cost on a lossy link, not a speculation.
* **What broke before it.** Nothing.
* **Mark: skeptic holds** for the product: `planner.rs:97–99` clears the fill unless the flag is set, so the set is never
  filled in a deployment. Gating it costs the proposal nothing.

### 4. Lab arms in product types
* **Added by** `50a4dc88d`, 2026-10-02 (stall: "each session sends N media bytes, the last frame cut inside its envelope,
  then nothing and no FIN", for the downloader's `recycleAtBytes`); `aad95192f`, 2026-10-13 (`cwnd_ahead`); `898e8b03e`,
  2026-10-16 (`advise_tile_names`); `23ed7c8da`, 2026-10-16 (`windowing_two_frames`).
* **Measured by** their own verdicts, quoted correctly by the skeptic (DA:902–903, "measured 2026-10-16: not adopted").
* **The case the skeptic missed.** The stall is the only server-side fixture for WebKit bugs 319879 and 319818
  (`docs/merge-readiness.md` L7, "both tested"). That argues for keeping it in the `lab-levers` build, which the skeptic's
  replacement does.
* **What broke before it.** Nothing; merge-readiness L9/L10 already flagged the two disk arms against the cleaning rule.
* **Mark: skeptic holds.** Every argument for these is a lab argument; `cfg` on the fields keeps them for the lab.

### 5. Raw QUIC
* **Added by** `2fa9863b4`, 2026-10-27 ("wt-pacs/1 beside h3 on the server's one endpoint, and client/native over raw QUIC");
  off by default behind `--raw-quic` since `5413f0d3c`, 2026-12-05.
* **Measured by** nothing for a reader.
* **The case the skeptic missed.** The owner's recorded decision (`docs/native/README.md:3`): "for now, we are pausing the
  native path. we will merge it, and in the future keep experimenting with it". The internet-reachability finding
  (`docs/reviews/pr-450.md` F1) is closed by the default-off flag.
* **What broke before it.** F1 itself: the deploy served a raw-QUIC session to "a client nobody ships".
* **Mark: defence holds, weakly** — on the owner's decision only, not on any benefit. If the owner withdraws "keep
  experimenting", the skeptic holds outright.

### 6. The io_uring ring
* **Added by** `7612032e1`, 2026-09-07: "A miss finishes through io_uring instead of a spawn_blocking round trip, which the
  campaign prices at 24-34 us on four hosts. A session that never misses never builds a ring".
* **Measured by** DA:91 (−45.4 % CPU per ask, 16 KiB misses), DA:96 (5 threads flat to 256 in flight; pool 125–135 at 64
  readers, "capped at 512 by tokio"), DA:160 (three hosts, three answers), DA:686–712 (container: pool ×1.66 wall, ×1.55 CPU
  at 32 kB; tie at 163–503 kB). All *measured*, none on the production target.
* **The case the skeptic missed.** At the admission bound of 256 sessions with 4 tile slots each, cold reads in flight can
  reach 1 024 against the pool's 512 threads (*derived*), so the pool queues reads exactly where a miss is device-bound
  (cloud block storage, DA:113). That is a tail on the reader's frame, not microseconds — *theory*, unmeasured.
* **What broke before it.** Not applicable; the ring brought its own defects. Of the skeptic's six, four are the ring's
  (`b694ca42b`, the reap half of `51e470a47`, `56fa4e4a8`, `8400bd236`); `c495e550d` is a slot's probe, `572342ee7` a tokio API
  migration, not a defect.
* **Mark: only an experiment tells.** The skeptic's reduced P0, the miss forced through the store's lever (not page-cache
  eviction): `WTPACS_READ_PATH=auto` against `pool`, interleaved, 64 and 256 cold sessions at depth 4 behind the relay, on a
  non-burstable VM. Ring within the A/A spread on CPU per session and client p99 at 256 → delete it (DA:458's rule).

### 7. Four tile slots
* **Added by** `3ed8fe181`, 2026-09-09 ("separate the fill reader from the on-demand one"); `e55ae9343`, 2026-09-23, fixed the
  jump that waited on an abandoned read-ahead.
* **Measured by** DA:98 (+73.8 % asks/s, 12/12, 16 missing tiles 1.14 → 0.62 ms, loopback), DA:1571 (−42.1 % p50 cold depth 4,
  16/16, workstation); `docs/levers.md:45` "v35 2→4 +37 %". All server-side, *measured*.
* **The case the skeptic missed.** Tomosynthesis tiles on cloud block storage, where a miss is device-bound (DA:113): there
  read-ahead hides milliseconds, not loopback's 0.5 ms. And +73.8 % asks/s is sessions per core, the claim the skeptic
  accepts for the GSO patch.
* **What broke before it.** `e55ae9343`. The skeptic's `1c75d3a27` is a WIP commit of the reader's hand-off buffer (row 255),
  which the fill reader had too (`a_fill_that_names_nothing_holds_no_buffer`); not a slot defect.
* **Mark: only an experiment tells.** DA §9 #3, the miss forced through the store's lever, one-line build arm (`TILE_SLOTS`
  is a constant): 1 against 4, relay 20 Mbit/s, 50 ms, 1 %, client depth 4. Tile p50/p99 within A/A → one slot.

### 8. The slow-start restart (`cubic-restart`)
* **Added by** `4accab8ba`, 2026-09-19: "An outage is not congestion. A congestion event that closes a gap of four round trips
  between acknowledgements replaces the inner Cubic with a fresh one, which is quinn's only way back into slow start."
* **Measured by** TC:2007–2019 (*measured*, relay): −4 551 to −6 608 ms on every dropped blink, ties without one; TC:386:
  "`cubic-restart` was faster on this Wi-Fi in 9 of 10 quads" — the area's only real-wireless reading.
* **The case the skeptic missed.** Deleting it removes the arm the open default-controller question (Q4, T1) compares
  against, and leaves plain Cubic, which lost every dropped-blink cell.
* **What broke before it.** `d629a5439`, `fe9994edd`, `60e0a6372` were its own fixes.
* **Mark: only an experiment tells.** The T1 rerun: `bbr` against `cubic-restart` under ranked streams on the Wi-Fi rig
  (server wired), interleaved, fill and jump; with the skeptic's walk-out counting congestion events. `bbr` not worse on
  Wi-Fi and zero dropped-blink events → delete it.

### 9. The frame buffer pool
* **Added by** `aebf248dc`, 2026-09-10: "Three independent cuts to CPU per byte, each A/B'd alone and then together".
* **Measured by** TC:2246–2251 (*measured*, loopback, 2 server cores, 6/6): `pool` +7.4 % asks/s and −7.7 % CPU per ask at
  250 KB × 16 sessions; DA:1616–1617: a 16 MiB byte cap cost "+8.4 % CPU per frame (0/6 lower)" and −7.1 % asks/s.
* **The case the skeptic missed.** The memory at rest is mostly not the pool's: "With the pool holding at most one buffer,
  523 MB stayed: glibc's dynamic mmap threshold rises to the frame's size" (DA:1619–1620). A fresh `Vec` a frame keeps that
  and adds a page-fault per large frame (the +8.4 %).
* **What broke before it.** Nothing; the copy-twice path it replaced was a cost, not a defect.
* **Mark: only an experiment tells.** `POOL_CAP = 0` (build arm) against 64, interleaved, 16 sessions at 32, 163 and 503 kB;
  CPU per frame and RSS at rest. CPU within A/A at all three → a fresh `Vec`.

### 10. The WebSocket carrier
* **Added by** `823d52d7f`, 2026-09-25: "the same envelopes over a WebSocket beside QUIC, a race between the two".
* **Measured by** `docs/transport/design.md:122` (*source*, "by report 3–5 % of networks impair UDP"; *measured*, "a swallowed
  dial costs 4 s"). Deploy runs it (`deploy/compose.yml:21`).
* **The case the skeptic missed.** The failure is not a slower view but none: a reader on a UDP-blocking hospital network,
  or a browser where WebTransport is missing or stalls ("iOS stalls a WebTransport session after 16 MB", design.md:119, by
  report). The page's `ws` client dials `ws_url` when the transport file names it (`client/viewer/head.js:27`,
  `deploy/README.md:288`), so an operator can switch a site without a rebuild. No automatic fallback ships.
* **What broke before it.** T7/T8 (`c1c1486c7`) were its own; before it a UDP-blocked reader had no path.
* **Mark: defence holds**, by the failure it stops. The 10 s `HANDSHAKE` is a real risk to the reader it serves; the
  skeptic's one dial at 300 ms RTT and 3 % loss is the cheapest check.

### 11. The GSO cap patch
* **Added by** `aebf248dc`, 2026-09-10 (vendored, at 44); `5e6fcb469`, 2026-09-11, as a crates.io patch; 24 since 2026-10-14
  (TC:2773, "the owner's yes").
* **Measured by** TC:2441–2472 at the shipped 24 (*measured*, loopback, 2 server cores, 10 repeats): −16 % CPU per ask (9/10)
  at depth 1; −9 %, −14 % and −21 % where the cores saturate; p99 at 250 KB, depth 1, 16 sessions **−25 % (9/10)**; the PTO
  cliff at none of 20 sizes for `cap24`.
* **The case the skeptic missed.** Stock quinn is not cliff-free: "quinn's own 10 has the cliff too" (TC:2461). TC:2192 names
  sessions per core "the target's constraint at thousands of viewers".
* **What broke before it.** The uncapped 45: p99 2.2 → 27.8 ms, which the cap fixed.
* **Mark: defence holds.** 31 lines, owner-adopted, measured on CPU and on tail.

### 12. The health probe
* **Added by** `261cc9c74`, 2026-12-06: "series-probe, a QUIC handshake on its own ALPN that the server answers without a log
  line; tests hang the server".
* **Measured by** `deploy/README.md:816–820` (*measured*, Docker 29.9.3): SIGSTOP → "unhealthy after 53 s"; resumed, healthy in 3 s.
* **The case the skeptic missed.** An operator need: `docker ps` and any watchdog read the health state, and `test -s`
  reported a hung server healthy for ever. `web` waits on `service_healthy` (`compose.yml:81`).
* **What broke before it.** The `test -s` check, "which a hung server passes" (README:812–813); the probe's own B1
  (`84b47713c`, fixed by `f90682bce`).
* **Mark: defence holds.** Nothing restarts the container today, but a true health signal is the precondition for anything
  that would.

### 13. The 2-second finish grace
* **Added by** `569f16aaf`, 2026-08-26 (the `JoinSet` and its drain); run on every ending since `a47e547af`, 2026-10-03:
  "drive's early ? skipped drain_acks … drive drains however the loop ends".
* **Measured by** nothing for the grace (`docs/defaults.md:64`, "**untested**"). The 7.00 → 8.0 Mbit/s is the serial-await fix.
* **The case the skeptic missed.** The loop ends on a control-stream FIN, an `end_session` or a malformed message
  (`server.rs:505–517`); the connection then drops and unacknowledged stream data with it (*theory*). A client that
  half-closes control after its last ask loses its last frames on a slow link. The 2 s bound keeps a dead peer from holding
  the task (defaults.md:64).
* **What broke before it.** WIRE:43–46: every ordinary session skipped the grace until 2026-10-03, 8 of 30 walk-aways until
  2026-10-04; seen as WARNs, no frame loss recorded.
* **Mark: only an experiment tells.** 200 ms relay, a client that sends its last ask and FINs control: grace 0 against 2 s,
  count missing or truncated envelopes. Zero missing at 0 → no wait.

### 14. Admission
* **Added by** the admission bound (`docs/transport/evidence/admission.md`); defaults quartered by `99caa46db`, 2026-12-16.
* **Measured by** admission.md:127–130 (*measured*, loopback): unloaded a tie, crowded +0.2 ms.
* **The case the skeptic missed.** None; the skeptic keeps the guard and doubts only the numbers (admission.md:30, "guesses").
  The NAT case (one hospital address, 16 places) is a real reader risk at 16; the 2026-12-16 CI red is the same bound biting.
* **Mark: defence holds** for the mechanism; the numbers wait on the skeptic's thousand-stalled-sessions run.

### 15. The digest pairing
* **Added by** `2a36c526e`, 2026-10-26: "?digest= is optional, and any digest against a v1 bundle is refused".
* **Measured by** nothing.
* **The case the skeptic missed.** The URL grammar and the "changed" refusal are fixed now, so a client written today behaves
  right when v2 lands. That needs only the refusal, not the reopen.
* **Mark: skeptic holds.** Refuse a digest at once.

### Q1. `migration(true)`
* **Added by** `2fa9863b4`, 2026-10-27 (the shared endpoint).
* **Measured by** `docs/ARCHITECTURE.md:1643` (*measured*): "This tree's single endpoint migrates a port-only rebind: at 40 ms
  the session survived **16 of 16**".
* **The case the skeptic missed.** Browsers do not migrate actively, but a phone behind a carrier NAT is rebound passively; a
  server with migration off discards packets from the new port and the session dies (*source, recalled, not read here*).
* **Mark: defence holds** for the mechanism. Reading quinn-proto 0.11.19's `ServerConfig::new` settles whether the line is
  redundant; if the default is true, it is a one-line pin against a default change.

### Q2. `ASKS_AHEAD = 8`
* **Added by** `563236790`, 2026-09-09; bound by `3de427612`, 2026-09-09: "Planner::next stops polling at ASKS_AHEAD so a
  greedy client cannot grow per-session memory".
* **The case the skeptic missed.** It also sizes the ask channel (`server.rs:241`): the memory bound against a greedy client.
* **Mark: defence holds.** A constant: tying it to `TILE_SLOTS` saves no line, and the guard stays either way.

### Q3. One store a series
* **Added by** `2a36c526e`, 2026-10-26: "A map of Weak stores opens a series on a miss on the blocking pool and closes it with
  its last session".
* **Measured by** DA:727–728 (*derived*): 16 B a frame in memory.
* **The case the skeptic missed.** One index read per series instead of per dial on device-bound storage (*theory*).
* **Mark: skeptic holds.** At 4–335 frames the per-session saving is 64 B–5.4 KB, and an index read is a few KB.

### Q4. The default controller `bbr`
* **Default since** 2026-12-11 with ranked streams (`docs/adr/stream-shape.md` §Adopted; relay, *measured*).
* **The case the skeptic missed.** Under ranks, `bbr` removed the deep-FIFO cost on the relay (stream-shape.md:223); the
  9-of-10 Wi-Fi reading predates ranks.
* **Mark: only an experiment tells** — the T1 rerun of item 8 decides both.

## Numbers corrected

| Where (page, row) | Said | Correct | Source quoted |
|---|---|---|---|
| 1, Benefit | "+699.5 to +701.0 ms on Chromium when the first flight is lost, which is 0.8 % of its opens at 1 % loss" | Two cells conflated: +699.5 to +701.0 is cell A (flight dropped on purpose); at 1 % loss the 0.8 % of opens go 1 166–1 174 → 248–252 ms, ~220 ms ahead of H | TC:1902–1903: "those opens were ready at **248–252 ms in R**, 1 166–1 174 in T and 467–471 in H" |
| 6, Cost | "Six fixes, all latent" | Four are the ring's; `c495e550d` is a tile slot's probe, `572342ee7` an API migration | `572342ee7`: "tokio 1.53.3 deprecates AsyncFd::with_interest as unsound for lack of I/O safety" |
| 7, title | `TILE_SLOTS = 4`, `read_path.rs:25` | `read_path.rs:26` | line 26: `pub const TILE_SLOTS: usize = 4;` |
| 7, Cost | `1c75d3a27`: "1–29 MB a session", counted as a slot fix | A WIP commit of the reader's hand-off buffer, the fill reader's included | `1c75d3a27`: "WIP row 255: R1 readers, server_ab --mode idle, idle_buffers_ab.py (previous worker's diff, unreviewed)"; DA:749–751 |
| 9, Simplest replacement | "Gone: … the memory at rest" | Most of it stays: 797 → 523 MB at most | DA:1619–1620: "With the pool holding at most one buffer, 523 MB stayed: glibc's dynamic mmap threshold rises to the frame's size" |
| 9, Benefit | "a tie at a 64 MiB cap" | RSS a tie, CPU +3.5 % (3/6) | DA:1617–1618: "at 64 MiB rest RSS was a tie (+1.8 %) and CPU +3.5 % (3/6)" |
| 9, Cost | "88 lines and 5 tests" | 4 tests in `frame_pool.rs` | `#[test]` count in `server/src/media/frame_pool.rs`: 4 |
| 11, Benefit | "−16 to −21 % CPU per ask, 6/6 (TC:2196)" | That is the uncapped (45) build; at the shipped 24: −9 to −21 %, and p99 −25 % (9/10) at depth 1 | TC:2470–2472: "`gso` then `cap24` … +10 / −9 % (10/10 each) … a 250 KB fill +30 / −29 % and +24 / −21 %. At 250 KB, depth 1, 16 sessions `cap24`'s p99 is −25 % (9/10)" |
| Q3 | "0.5–1.6 KB of index a session" | 64 B–5.4 KB (16 B × 4–335 frames) | DA:728: "16 B per frame in memory"; DA:392–393: `ffdm_d` "(4)", `pt15_cptac` "(335)" |

Checked and correct: TC:562–637 (item 2), DA:902–903 and stream-shape.md:451 (item 4), pr-450.md:65 and native/README:3
(item 5), DA:91/96/160/686/710/784 (item 6), DA:98/1571 (item 7), TC:2016–2019 and :386 (item 8), DA:1614/1616 (item 9),
design.md:122 and defaults.md:67 (item 10), deploy/README:819–822 (item 12), stream-shape.md:500–505 (item 13),
admission.md:30/129 (item 14), serving-by-uid.md:152–155 (item 15).
