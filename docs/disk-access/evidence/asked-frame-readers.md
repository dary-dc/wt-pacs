# How many reads at once, and ring or pool, for asked frames

*Theory and a pre-registered protocol, 2026-12-22, written by the session that built the arms; nothing here is
timed. The design it would change is [`../../adr/disk-access.md`](../../adr/disk-access.md) §1; what it does not
repeat is that ADR's §2 (the numbers safe to quote), §6 P0, §11 and *Proposed: disk reading at scale*, and the
disk-side count of one session (frame reads, copies and hops at their floor for one reader, one host, no time).
Labels: **(M)** measured, with its source; **(D)** derived here; **(S)** a source quoted verbatim.*

## The decision

Whether the server keeps two readers. Today a fill has one read in flight and advises 4 MiB ahead; an asked frame
goes to `TileReader`: four slots, so up to four reads at once, each miss on an io_uring ring built on the session's
first miss, the blocking pool where the ring is refused. Two questions are mixed in that design and are kept apart
here: **how many reads at once** (one, or four, or one plus the kernel told of the names) and **ring or pool**.

| outcome, on every host that ran | leads to |
| --- | --- |
| both factors tie on the reader's wait (p50 and p99) at every session count — reads at once (pool·4 against pool·1, ring·4 against ring·1) and ring or pool (ring·1 against pool·1, ring·4 against pool·4) — and the pool's threads stay under its cap where the device is not already full | one reader for both uses: the fill's probe-then-pool; the ring, its deployment surface and the slots go; the planner names nothing to an asked frame, so it may hold one ask |
| more reads at once wins below saturation (pool·4 or ring·4 over pool·1 or ring·1), ring and pool tie | the slots stay, the ring goes: the pool with four slots |
| pool·1 with the names advised ties pool·4 and beats pool·1 | the slots go, the kernel gets the depth: one reader that advises the planner's names, no ring |
| the ring beats the pool (wait, CPU a frame or threads past the device's own limit) | the ring stays; its deployment surface with it |

A host that disagrees with another gives a profile per storage class, the ADR's question 5, not a default.

## Theory

### Where the reads wait

A closed-loop session at depth *d* keeps min(*d*, reads at once) reads outstanding while its asks outrun the device
**(D)**. With the pool each outstanding miss is one blocked thread; the pool is tokio's:

> "Specifies the limit for additional threads spawned by the Runtime." … "The default value is 512." … "If no idle
> thread is available and no more threads are allowed to be spawned, the task will remain in the queue until one of
> the busy threads pick it up. Note that since the queue does not apply any backpressure, it could potentially grow
> unbounded." … "By default, the timeout for a thread is set to 10 seconds." **(S** tokio 1.53.3, the version in
> `Cargo.lock`, `runtime/builder.rs`, `max_blocking_threads` and `thread_keep_alive`**)**

So threads ≈ outstanding misses, capped at 512, and a thread idle 10 s exits. **(D)**

| arm | outstanding a session, closed loop | sessions that reach 512 threads |
| --- | --- | --- |
| pool·1 | 1 | 512 |
| pool·1, names advised | 1 thread; the advised reads are the kernel's, no thread | 512 |
| pool·4 | 4 | 128 |
| ring·1, ring·4 | 0 pool threads (the ring measured 5 threads flat to 256 in flight **(M** §2**)**) | never |

A real reader is not closed-loop: the link paces it. At a link rate *L* and frame *f* a session asks *L/f* frames a
second, so the pool holds *L/f × t* threads for a read time *t* (Little's law) **(D)**:

| storage | read time *t* | frames a second the device gives, 164 kB | sessions at 103 Mbit/s it feeds | pool threads then: reads in flight at that rate |
| --- | --- | --- | --- | --- |
| throttled network volume | 1.3 ms p50 in burst, 4.9 ms after **(M** §11 *A series past RAM*, 256 KiB**)** | ~310 at 51 MB/s **(D)** | ~4 **(D)** | ~1–2 **(D)** |
| workstation NVMe | not measured at 164 kB | ~5 100 at 840 MB/s **(M** §2, saturated at ~64 in flight; §2 names no read size for it, the workstation's runs were 4 KiB to 250 kB, so it is not a 164 kB rate**)** | ~65 **(D)** | ~64 **(D)**: the rate was measured at ~64 in flight, so by Little's law the reads that give it are ~64 |

**So the pool's 512 threads never bind before the device does, at frame-sized reads, on either class (D):** ~64 < 512
on the workstation, ~1–2 on the volume. They bind
only once the device is full and reads queue: then the queue sits in tokio's instead of the device's, the device's
throughput is the same, and by Little's law so is the mean wait. What a full device costs the pool is threads: up to
512 of them, each a kernel task and the stack it touches (not measured here; the run's RSS a session shows it), and two
context switches a read. Raising the cap past 512 adds nothing a full device can use; bounding it lower moves the
queue from the device to tokio, whose queue is FIFO across sessions (**D**; the device's order depends on its
scheduler, the ADR's *I/O priority*). The ring has no such cost: one fd and 8.7 KiB of locked memory a session
**(M** §2**)**, and its own limit, `RLIMIT_MEMLOCK`, at ~940 sessions under the 8 MiB default **(M** §6**)**.

### When more reads at once help

Below saturation a session's own depth shortens its wait (depth 1 → 2 +67.4 %, collecting 62 % of what depth 16
gives, **(M** §2, the depth ladder**)**). At saturation each session gets 1/*S* of the device whatever its depth, so the
arms tie on wait by construction **(D)**, and past it four reads at once only queue more. The device fills at about
*S* × reads-at-once ≈ its saturation depth *Q*: on the workstation *Q* ≈ 64 **(M)**; on a throttled volume
*Q* ≈ 310/s × 1.3 ms ≈ 1 **(D)**.

**Where a run can tell the arms apart (D):**

| question | workstation NVMe (*Q* ≈ 64) | throttled network volume (*Q* ≈ 1) | forced misses (a page-cache copy) |
| --- | --- | --- | --- |
| reads at once: wait | 1 and 16 sessions; 64 the edge; 256 a tie | 1 session at most | none: the "device" is a copy, and the pinned server core fills first |
| ring or pool: CPU a frame | any count; the read path is about a fifth of a frame's server CPU (§8), so the −45.4 % read-path CPU of §2 is ≤ ~9 % of the whole, resolvable only under a resolution below that | the same | the same, and the one regime with no device noise |
| ring or pool: threads | 64 and 256 (pool·4 at the 512 cap past 128) | 16 and up, once the volume is full | small at every count: copies end fast |
| names advised | 1 and 16 | 1 | none: advice on cached pages does nothing |

### The kernel told of the names

`posix_fadvise(WILLNEED)`:

> "POSIX_FADV_WILLNEED initiates a nonblocking read of the specified region into the page cache." … "The amount of
> data read may be decreased by the kernel depending on virtual memory load." … "(A few megabytes will usually be
> fully satisfied, and more is rarely useful.)" **(S** posix_fadvise(2), man7.org, read 2026-12-22**)**

So advising the planner's names (up to seven at depth 8) puts their reads in the device's queue with no thread and no
ring **(D)**. When the session asks one, the probe finds it cached, or finds it still in flight and the pool's one
thread waits on the page instead of issuing a second read (**D**, from the page cache's design; not measured here).
What can stop it: the call is inline on the executor and blocks once the device's request tags are gone (the ADR's
*Fills' read-ahead ahead of an on-demand miss*), and advised pages can be evicted before they are read, the double
read the ADR's *Read-ahead that is evicted* names. Advising names past four slots, measured once on a 4-vCPU guest at
up to 16 sessions: misses ×0.63–0.91, wall a tie **(M** §9**)**: a different arm (with the slots), below saturation's
reach, and on a host this page does not count.

### The fill

Today's fill has one read in flight and 4 MiB advised ahead a quarter at a time; cold at 250 kB it missed 0.7–1.1 %
**(M** §2**)**. The advised window already gives the device ~25 frames of 164 kB of depth without a thread, so neither
more reads at once nor a ring can beat it below saturation (**D**; a ring for the fill was rejected, §11 *Fill at
scale*). What can beat it is a smaller window, and only where *N* fills × (4 MiB + a frame) passes the page cache that
is free: ~1.1 GB at 256 fills **(D)**, the ADR's *S3*. No fill arm is built, and this run cannot test the 1.1 %: a
fill session here reads 16 frames, and its first one or two are read before any advice, on a region kept cold, so each
session opens with 1 to 2 misses, 6.3–12.5 % of its reads at every count **(D)**; the 0.7–1.1 % is a long walk's steady
state. The run records the fill's miss share at each count past RAM, without a verdict; the window question needs fills
long enough to reach that steady state, which this page does not propose.

### The planner and the ask channel

Both hold `ASKS_AHEAD` = 8 (`transport/planner.rs`, `transport/server.rs`). **(D**, from the code:**)**

| arm | is one ask in hand enough? |
| --- | --- |
| pool·1, ring·1 | yes: the reader reads only the frame being served; the names are unused |
| pool·1, names advised | no: one in hand names nothing to advise, and it becomes pool·1 |
| pool·4, ring·4 | no: it needs at least four in hand (the current and three names), or it becomes the one-slot arm |

A channel of one breaks no order: no command overtakes another, the opening ask is sent before the reader starts, and
a client's further asks wait in QUIC's (or TCP's) flow control instead. What it changes is when the ask reader reads
next: blocked on a full channel it reads neither the goodbye nor, over the WebSocket, a Ping, so the session's end is
seen only once the planner has taken the asks before it. At eight that happens past sixteen asks queued; at one, past
two.

### A name for `TileReader`

`tile` is HTJ2K's and AV1's word for something else. The glossary's own words are *ask* ("a request for one frame")
and *fill*: **`AskReader`** beside `FillReader`, and **`ASK_SLOTS`** for `TILE_SLOTS`; the lab lever is already
`--ask-slots`. The rename waits for the decision, which may delete the type (the first outcome above).

## Protocol (pre-registered here; not run)

**The arms**, each a fresh `series-server --features lab-levers` process a cell, nothing else changed:

| arm | `WTPACS_READ_PATH` | lab flags | reads at once | reader |
| --- | --- | --- | --- | --- |
| pool·1 (`A1`) | `pool` | `--ask-slots 1` | 1 | probe, then the pool |
| pool·1, names advised (`A2`) | `pool` | `--ask-slots 1 --advise-tile-names` (at one slot every name is past the slots) | 1, the kernel told of the rest | probe, then the pool |
| pool·4 (`A3`) | `pool` | `--ask-slots 4` | 4 | probe, then the pool |
| ring·1 (`A4`) | `auto` | `--ask-slots 1` | 1 | probe, then the ring |
| ring·4, today (`A5`), and its copy (`A5aa`) | `auto` | — | 4 | probe, then the ring |
| pool·1's copy (`A1aa`) | `pool` | `--ask-slots 1` | 1 | probe, then the pool |

`A1`, `A3`, `A4` and `A5` pair into a 2 × 2 (reads at once × ring or pool), so each question is one factor of one
pair; `A2` against `A1` and `A3` is the third question. The fill is today's on every arm. Each path has its A/A:
`A1aa` ÷ `A1` for the pool, `A5aa` ÷ `A5` for the ring.

**Cold.** Two regimes, never page-cache eviction (`CLAUDE.md` §Measurement): **forced misses**, `--force-misses`, which
reads every probe as a miss and, unlike `--force-pool-reads`, leaves `RWF_NOWAIT` as probed so the ring arms take the
ring (its tests: `forced_misses_reach_the_ring_and_the_pool_alike`, `lab_lever_force_misses_keeps_the_ring_wanted`);
and **past RAM**, a series ≥ 1.25 × RAM whose every cell reads frames no earlier cell read, asks a stride past the
bdi's `read_ahead_kb` apart and cells a 4 MiB gap apart. Forced misses measure the mechanism (CPU a frame, threads);
only past RAM measures the device.

**The cells.** `server_ab` (`lab/disk-access-bench`), on-demand at depth 8 (`ASKS_AHEAD`), at **1, 16, 64 and 256
sessions**, 32 asks a session (16 past RAM) raised so that every on-demand cell holds at least 256 waits: 256 asks at 1
session, 32 (16 past RAM) from 16 sessions. Sessions disjoint up to 64 sessions; past that the forced regime's 2048
frames wrap (`(start + i·step) % frames`), which forced misses make harmless, and past RAM every session reads frames
no other read. The arms in `lab/scripts/order.py`'s order inside each (round, sessions) cell; 6 rounds in both regimes.
Past RAM also a fill cell at each count on `A5` and `A5aa`, 16 frames a session. Frames of 164 000 B of incompressible
bytes (`gen_live_cell_fixture.sh`).
Every session dials from 127.0.0.1, so each cell's server admits twice its sessions in all and from one address
(`--max-sessions`, `--max-sessions-per-address`): no cell is refused or crowded (added 2026-12-26; the defaults are 256 and 16).

**Per row:** the reader's wait at the client, p50 and p99 (ask sent to frame received); server CPU a frame (`schedstat`
over its threads ÷ frames); the client's CPU (its own `schedstat`, as the server's); peak threads (`/proc/PID/status`,
20 ms samples, io_uring's workers included, as they are threads of the process); RSS a session (peak over the start ÷
sessions); hits, misses, the peak `named` and sessions with a ring, from the server's `session reads` lines; the miss
share, a result column for `A2` and the fill.

**Left out, by rule:** a row of an arm that warms nothing ahead (`A1`, `A1aa`, `A3`, `A4`, `A5`, `A5aa`) whose miss
share is under 1.00 (forced) or 0.95 (past RAM); an `A2` row whose (round, sessions) cell's `A1` row was left out by
that floor, since `A2`'s advice that lands counts as hits; a row whose ring count is not its arm's (every session for
`A4`, `A5`, `A5aa`; none for the pool arms or a fill); and an asked row whose peak `named` passes its arm's slots
(1, or 4 for `A3`, `A5`, `A5aa`), the sign that `--ask-slots` did not reach the reader. A host that refuses io_uring
leaves every ring row out; the pool contrasts are still judged, on the pool's A/A.

**Saturation.** Per row, the server's use is CPU a frame × frames ÷ wall ÷ its pinned cores, the client's its CPU ÷
wall ÷ its pinned cores. A session count where any row reaches 0.9 of either is `SATURATED`: no wait contrast is
judged at it, and CPU a frame and threads are reported as measured.

**The rule** (the ADR's §2): each contrast paired a round at a time; the resolution is the p90 of |copy ÷ arm − 1|
over the rounds of that cell for the A/A of the path both arms take (`A1aa` ÷ `A1` for the pool, `A5aa` ÷ `A5` for
the ring), the larger of the two where a contrast crosses paths; a contrast is RESOLVED when its median ratio passes
the resolution and ≥ 80 % of rounds agree in sign, else a tie. Outcome 1 is read from the four contrasts of the
2 × 2, all four a tie. Wait is judged on p50 and p99, never with throughput beside it.

**Predictions (D), each refuted by its contrast going the other way, resolved, on the host named:**

1. Forced misses, every host: wait a tie for every contrast at 16 sessions and over; ring against pool on CPU a frame
   a tie or ring lower by ≤ ~9 %; threads: pool arms rise with sessions, ring arms flat.
2. Past RAM, workstation NVMe: at 1 session the four-slot arms beat the one-slot arms on p50, and pool·1 advised falls
   between; at 256 every wait contrast ties; pool·4 reaches ~512 threads at 256 sessions and the ring arms stay flat.
3. Past RAM, a throttled network volume: every wait contrast ties from 16 sessions; only threads separate.
No prediction is made for the fill: its miss share is printed, not judged (§The fill).

**Hosts** (the coordinator schedules them; none is this row's): a workstation with NVMe, the lab host, and an ARM cloud
host, the last with its network volume as the series volume. One command each:

```bash
lab/disk-readers/run.sh --plan                         # the budget, then exit
lab/disk-readers/run.sh                                 # forced misses, ~20 min
lab/disk-readers/run.sh --past-ram /data/past-ram.sbnd  # makes the series if absent: ~100 GiB on 16 GiB of RAM
```

It prints its time and disk budget first, runs the server and the client at `nice` 10 pinned to a quarter of the cores
each (`SERVER_CPUS`, `CLIENT_CPUS`), never as root, and writes `host.txt` (kernel, device, scheduler, `nr_requests`,
`read_ahead_kb`, `ulimit -l`, `io_uring_disabled`, load), `rows.tsv`, `summary.txt` and `timing.txt` under
`.local/disk-readers/<UTC>/`. Pinned to a quarter of the cores (one each on a 4-vCPU host), the server or the client
may saturate in the forced regime from 16 sessions (**D**, not measured): the summary marks such a count `SATURATED`
and judges no wait there. `nice` limits CPU only: a past-RAM run fills the device's queue and evicts the machine's
page cache while it runs, so a machine in use feels it; `ionice` is not the fix, as the device's order is what is
measured.


**Limits, named now.** Loopback: no link, so the wait is the server's and the device's, never a reader's on a phone.
Closed-loop sessions at depth 8: the worst case for the pool's threads, not a paced reader's. One frame size. The
forced regime has no device. A host in use adds its own load; `host.txt` records the load average at the start.

## Results

None yet. A smoke run of `run.sh --quick` (one round, 1 and 16 sessions, 8 asks, forced misses) in a 4-vCPU cloud
container on 2026-12-22 proved the command runs to its summary: every row cold (miss share 1.00) and every arm on its
path (a ring in every session of the ring arms, none in the pool arms). Untimed: no number is taken from it. It first
found `server_ab` stale against the wire, waiting for one media stream a session where the server opens one a frame
(`docs/WIRE.md` §Media streams); it now accepts a stream a frame and pairs frames to asks by index, as they can land
out of ask order.

### 2026-12-25: forced misses on two standard runners, 1 and 16 sessions

*Measured* (M) unless labelled; run by a session that built none of the arms, from `claude/disk-readers` `461b927e0`
plus a workflow (`.github/workflows/disk-readers-runners.yml`, branch `claude/disk-readers-runners`). Raw rows:
[`lab/disk-readers/rows/2026-12-25-runners/`](../../../lab/disk-readers/rows/2026-12-25-runners/) (`host.txt`,
`rows.tsv`, `summary.txt`, `timing.txt`; runner names removed from `host.txt`).

**As written, no host can run 64 or 256 sessions (M, both runners, run 51844029745).** The first cell at 64 (`s64`
`A4`, round 1) was refused: the server admits 16 sessions a client address (`--max-sessions-per-address`, default 16,
`server/src/transport/admission.rs`), every session here comes from 127.0.0.1, and `server_ab` ended with "connection
aborted by peer: the server refused to accept a new connection". `run.sh` then exited (`set -e`) without killing that
cell's server or its thread sampler; the sampler holds the step's output pipe, so the job hung until cancelled at
2 h 10 min. Its 14 rows (round 1, 1 and 16 sessions) are under `as-written/`; nothing is judged from them. The same
refusal reproduced in a 4-vCPU cloud container (one round, untimed). The protocol's 64 and 256 counts need the
script to pass the admission bound; fixed 2026-12-26 (§2026-12-26 below).

**Then 1 and 16 sessions, six rounds, the script's defaults otherwise** (`SESSIONS="1 16"`, run 51859140962,
`sessions-1-16/`): 84 rows a host, none left out (every row cold, every arm on its path, no `named` past its slots).

| host | CPU | kernel | cores pinned |
| --- | --- | --- | --- |
| `ubuntu-24.04` | Intel Xeon 6975P-C, 4 vCPU, 16 GB | 7.0.0-1018-aws | server 1, client 1 |
| `ubuntu-24.04-arm` | aarch64, 4 vCPU, 16 GB (no model name in `/proc/cpuinfo`) | 7.0.0-1020-azure | server 1, client 1 |

The as-written run's x64 job had an AMD EPYC 9V74: GitHub's x64 label is not one machine. The 84 cells took 32–36 s a
host in all, past a ~100 s build. At 16 sessions both the server and the client ran at 0.91–0.97 of their one core on both hosts,
so `summary.py` marks `s16` **SATURATED** and judges no wait there (§Saturation); at 1 session use was 0.50–0.62.

**Prediction 1, per host, at the counts that ran:**

* *Wait at 16 sessions and over:* **not judged**. 16 is SATURATED on both hosts; 64 and 256 did not run. At 1 session
  (not part of prediction 1) every wait contrast is a tie on both hosts; the pool's A/A resolution at `s1` p50 is
  63 % on x64 (A1 2.23 ms against A1aa 2.85 ms), so that cell resolves nothing finer.
* *Ring against pool on CPU a frame:* **a tie** at 1 and 16 sessions, one slot and four, on both hosts: medians
  −1.3 % to +0.2 % on x64 (resolution 1.9–2.1 %), −4.2 % to −0.6 % on arm64 (resolution 2.3–4.5 %; `s1`, one slot:
  −4.2 % against 4.5 %, signs 100 %, the nearest to resolving). Within the prediction ("a tie or ring lower by ≤ ~9 %").
  Server CPU a frame: 453–457 µs at `s1`, 361–367 µs at `s16` on x64; 537–571 and 480–488 µs on arm64.
* *Threads (peak a row, read row by row; corrected 2026-12-26):* the ring arms held 3–4 in every row, both counts,
  both hosts (36 rows a host). The pool arms' rows are two-mode, so their medians over six rounds describe no row:
  * at 1 session, the one-slot pool arms 3–4 in every row on both hosts; pool·4 3–7 on x64 (4 of 6 rows above 4),
    3–6 on arm64 (3 of 6);
  * at 16 sessions, x64: the one-slot pool arms 3–19 (14 of 18 rows above 4; A1 to 18, A1aa to 19, A2 to 18),
    pool·4 4–55 (5 of 6 above 4; 55, 53 and 50 in three rounds); arm64: the one-slot pool arms 3–18 (5 of 18 rows
    above 4, 4 of them at 17–18: A1 18, A1aa 17 twice, A2 18), pool·4 3–17 (4 of 6 above 4).
  * The pool's own copy (A1aa ÷ A1, per round) spreads −25 to +33 % at 1 session on both hosts, −50 to +133 % on x64
    and −83 to +467 % on arm64 at 16, so no pool arm's threads are told from another's here.

  What the rows show cleanly: the ring at most 4 in every row, the pool up to 18–19 (one slot) and 17–55 (four slots)
  at 16 sessions on both hosts. Forced misses end in a copy, so the pool's threads come in bursts, not as a level, as
  §Where a run can tell the arms apart predicts (D: "small at every count").
  *Was (2026-12-25, wrong on the rows):* "ring arms flat at 3–4 on both hosts. Pool arms: on x64 they rise from 1 to
  16 sessions (A1 3.5 → 8.5, A3 6 → 29 peak, medians over rounds); on arm64 only pool·4 rises (4.5 → 7), the one-slot
  pool arms stay at 3–4." The medians are right; no row had 29, and arm64's one-slot arms reached 17–18.
* Every other contrast (reads at once, names advised) is a tie on CPU a frame at both counts on both hosts.

**Verdict, scoped:** on these two runners, forced misses, loopback, 164 kB frames, 1 and 16 sessions: the ring and the
pool cost the same CPU a frame to within ~2–5 %, and the ring holds no more threads than the pool in any row, and fewer at 16 sessions on both hosts (at most 4
against pool rows up to 18–55; corrected 2026-12-26, *was* "fewer on x64 at 16 sessions"). Nothing about wait under load
(saturated at 16, nothing above), and nothing about a device (past RAM stays with the protocol's named hosts). The
part of prediction 1 that this run can test is not refuted.

*For the owner, in plain words:* we tried the disk-reader comparison on GitHub's ordinary Linux machines, Intel and
ARM. Two things came out. First, the test script as written cannot go past 16 readers at once, because the server
correctly refuses more than 16 sessions from one address and the test runs everything from one address; a fix to the
script followed (2026-12-26, below). Second, at 1 and 16 readers, the two ways of reading the disk (the ring and the thread pool) cost
the same processor time per image, and the ring never uses more threads: it stayed at 3–4 while the thread pool
sometimes jumped to 17–55 at 16 readers, on both machines. With only one core each for server and client,
16 readers already fill the machine, so these runs say nothing yet about which way makes a reader wait less.

### 2026-12-26: forced misses on two standard runners, 1 to 256 sessions

*Measured* (M) unless labelled; run by a session that built none of the arms, from `claude/disk-readers-admission-fix`
`0fa0becdc`: `run.sh` gives each cell's server twice its sessions as both admission bounds (§Protocol) and kills a
failed cell's server and sampler on exit; nothing else in the protocol changed. The script's defaults, six rounds, the
workflow without its `SESSIONS` line (run 51923870451). Raw rows:
[`lab/disk-readers/rows/2026-12-26-runners/`](../../../lab/disk-readers/rows/2026-12-26-runners/) (runner names removed).
168 rows a host, none left out (every row cold, every arm on its path, no `named` past its slots).

| host | CPU | kernel | cores pinned |
| --- | --- | --- | --- |
| `ubuntu-24.04` | AMD EPYC 9V74, 4 vCPU, 16 GB | 7.0.0-1020-azure | server 1, client 1 |
| `ubuntu-24.04-arm` | aarch64, 4 vCPU, 16 GB (no model name in `/proc/cpuinfo`) | 7.0.0-1020-azure | server 1, client 1 |

Cells took 278 s (x64) and 190 s (arm64) past a 69–98 s build. Server use was 0.95–0.97 of its core at 64 sessions on
both hosts and 0.88–0.97 at 256, the client's 0.78–0.92, so `summary.py` marks `s16`, `s64` and `s256` **SATURATED** on
both and judges no wait there (§Saturation).

**The fix, checked in a 4-vCPU cloud container (behaviour only, no time quoted):** `run.sh --quick` with
`SESSIONS="1 64"` ran to its summary, every `s64` session served (64 rings on the ring arms, 512 misses a row). With the
admission arguments removed, the first `s64` cell was refused ("the server refused to accept a new connection") and the
script exited in 7 s, its server gone within 2 s and no sampler left; with the trap removed as well, the same run was
still hanging past 400 s with the server and sampler running. A wrong `--series` exits in 12 s with nothing left, the
server having died before its sampler started, so it does not exercise the trap.

**Prediction 1, per host, at 16 sessions and over:**

* *Wait:* **not judged**: 16, 64 and 256 are SATURATED on both hosts.
* *Ring against pool on CPU a frame:* at 64, **a tie** on both hosts, one slot and four (x64 −4.3 % and −0.7 %,
  resolution 4.5 %; arm64 −1.1 % and −0.9 %, resolution 2.5 %). At 256, on x64 the ring is **lower, resolved**: −3.7 %
  at one slot, −4.8 % at four (resolution 3.0 %, signs 100 % and 83 %); on arm64 a tie (−2.6 % and −1.1 %,
  resolution 4.5 %). Every case is within the prediction ("a tie or ring lower by ≤ ~9 %"). At 16 a tie on both hosts.
* *Threads (peak a row, read row by row; corrected 2026-12-26):* the ring arms held 3–4 in every row, every count,
  both hosts (72 rows a host). The pool arms' rows spread far past their medians:
  * at 1 session, the one-slot pool arms 3–4 in every row; pool·4 (`A3`) 3–6 on x64 (4 of 6 rows above 4), 3–8 on
    arm64 (3 of 6);
  * at 16, the one-slot pool arms 3–18 on x64 (8 of 18 above 4), 3–19 on arm64 (9 of 18); `A3` 4–62 on x64, 5–66 on
    arm64;
  * at 64, every pool row above 4: one-slot 6–66 on x64, 5–66 on arm64; `A3` 10–80 on x64, 16–258 on arm64;
  * at 256, one-slot 7–122 on x64 (`A1` 122, `A1aa` 79, `A2` 109), 9–233 on arm64 (`A1` 233, `A1aa` 50, `A2` 209);
    `A3` 23–151 on x64, 12–270 on arm64.
  * The pool's own copy (`A1aa` ÷ `A1`, per round) spreads −83 to +350 % (x64) and −73 to +500 % (arm64) at 16, and
    −91 to +417 % and −89 to +163 % at 256, so no pool arm's threads are told from another's, and the rise with
    sessions is read as a direction, not a size.

  *Was (2026-12-26, wrong on the rows):* "ring arms flat at 3–4 at every count on both hosts. Pool arms rise with
  sessions: x64 pool·1 (`A1`) 3.5 → 3 → 30 → 74.5 and pool·4 (`A3`) 4 → 10.5 → 27 → 92 at 1, 16, 64, 256; arm64 `A1`
  4 → 7.5 → 48.5 → 63, `A3` 5.5 → 37 → 90 → 81.5." Medians over rounds, and the 1- and 16-session entries swapped
  between hosts (x64 `A1` is 4 → 7.5, `A3` 5.5 → 37; arm64 `A1` 3.5 → 3, `A3` 4 → 10.5).
* Every other contrast (reads at once, names advised) is a tie on CPU a frame at 64 and 256 on both hosts as
  `summary.py` judges them; the nearest, x64 `s256` pool four against one, is +2.4 % against a resolution of 1.6 % with
  signs 67 %.

Server CPU a frame (M; corrected 2026-12-26): x64 607–621 µs at 1 session, 548–557 at 16, 364–380 at 64, 387–405 at
256; arm64 438–443, 388–390, 233–239, 219–226. From 16 to 64 sessions it falls on both (pool·1 medians: x64 551 → 379,
−31 %; arm64 388 → 237, −39 %); why is not measured. At 1 session (not part of prediction 1) x64 resolves the ring
lower by 1.6 % and 2.1 % (resolution 1.0 %, signs 100 %); arm64 ties (−0.7 % and −0.4 %, resolution 0.8 %).
*Was (2026-12-26, the 1- and 16-session figures swapped between hosts):* "x64 438–443 µs at 1 session, 388–390 at 16
[…]; arm64 607–621, 548–557 […]. Why arm64's falls by half from 16 to 64 sessions is not measured. At 1 session […]
arm64 resolves the ring lower by 1.6 % and 2.1 % (resolution 1.0 %); x64 ties." The x64 runner was a
Xeon 6975P-C on 12-25 and an EPYC 9V74 here, so the two days' x64 numbers are not one machine's.

**Verdict, scoped:** on these two runners, forced misses, loopback, 164 kB frames, one server and one client core, 1 to
256 sessions: the ring costs the pool's CPU a frame or up to ~5 % less, and holds 3–4 threads in every row where the
pool's rows reach, on the two hosts, up to 18–19 (one slot) and 62–66 (four slots) at 16 sessions, 66 and 80–258 at 64,
122–233 and 151–270 at 256 (corrected 2026-12-26, *was* "where the pool's
rise to 63–92 at 256 sessions", medians). Prediction 1's CPU and thread parts are not refuted at any count; its wait part is untested,
since every count from 16 saturates one core. Nothing about a device (past RAM stays with the protocol's named hosts).
No defect was found that the reader, the server or the network pays for: the two found 12-25 were the lab script's, and
are fixed here.

*For the owner, in plain words:* the test script now lets every reader in (it raises the server's per-address limit for
the test only, since every test reader comes from the same address) and no longer hangs when a step fails. With that,
the full comparison ran on GitHub's Intel-class and ARM machines up to 256 readers at once. The ring and the thread pool
cost the same processor time per image, or the ring a few percent less at 256 readers on one machine; the ring stays at
3–4 threads, while the pool's threads jump in bursts to as many as 120–270 at 256 readers (*was*, 2026-12-26:
"grows to 60–90", an average that hid the peaks). Because one core each already fills up at 16 readers, these machines cannot
say which way makes a reader wait less; that needs a bigger machine or the real disk test on the named hosts.
