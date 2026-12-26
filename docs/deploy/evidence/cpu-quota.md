# How many cores the server's container needs, and what a CPU quota does past them

*The question (2026-12-25):* `SERVER_CPUS` gives the server's container a CPU quota of 2 cores
(`deploy/compose.yml`, `deploy/README.md` §Container settings), a number never loaded. Keep 2, raise it, or drop the
quota for a weight? Written 2026-12-26 from what is on file; **nothing here is a new measurement**. Labels: **source**
(quoted verbatim), **measured** (a file named, with its fixtures), **derived** (arithmetic on those), **theory**,
**assumption**.

## 1 · What a quota is

* **source**, Linux v6.8 `Documentation/scheduler/sched-bwc.rst`: "Within each given "period" (microseconds), a task
  group is allocated up to "quota" microseconds of CPU time. [...] Once all quota has been assigned any additional
  requests for quota will result in those threads being throttled. Throttled threads will not be able to run again
  until the next period when the quota is replenished." Its default: "cpu.cfs_period_us=100ms".
* **source**, the same kernel's `Documentation/admin-guide/cgroup-v2.rst`, `cpu.max`: "the group may consume up to $MAX
  in each $PERIOD duration"; `cpu.stat` counts it in `nr_throttled` and `throttled_usec`.
* **source**, Docker's `resource_constraints.md` (docker/docs `main`, read 2026-12-26): `--cpus="1.5"` "is the
  equivalent of setting `--cpu-period="100000"` and `--cpu-quota="150000"`"; `--cpu-shares` "is only enforced when CPU
  cycles are constrained. When plenty of CPU cycles are available, all containers use as much CPU as they need."
* **measured** (`deploy/README.md` §Container settings, 2026-12-16): tokio runs 2 worker threads under `--cpus 2`, 1
  under `--cpus 1` and `1.5`, one per core with no quota.
* **source**, tokio 1.53.3 `src/runtime/builder.rs`: the threads for `spawn_blocking` "are not always active [...] The
  default value is 512." The server's only `spawn_blocking` calls are the rest of a frame after a page-cache miss on the
  pool (`server/src/media/read_path.rs` `read_rest_on_pool`) and a series' lookup (`server/src/transport/server.rs`).

## 2 · How long a throttled server stands still (theory, derived from §1)

The quota is spent only by the container's threads on a CPU. Two workers on a 2-core quota can spend at most
2 × 100 ms in a 100 ms period, which is the quota: **the workers alone are never throttled**; past 2 cores of demand
the server is a 2-core machine, every session's work waits its turn on the workers, and fills stretch in proportion.
The whole server stops only when threads beyond the workers run in the same period (the blocking pool, io_uring's
workers on a tile miss; the main thread's accept loop and the `visit-reports` thread, both light, theory, are counted in *k* the same way): the quota is then spent before the period ends and every thread, both workers included, waits
for the next. With *k* threads on a CPU at once on a host of *h* cores, the stop is at most 100 × (1 − *q*/*k*) ms,
*k* ≤ *h*: **at most 50 ms on a 4-core host and 75 ms on an 8-core one at *q* = 2; 75 and 87.5 ms at *q* = 1**, and at
most once a period. The extra threads mostly wait on the disk and copy a frame (theory), so the stop is near the
period's end and short, about their CPU in that period divided by *q*; and it happens only in a period whose demand
already reached the quota. Below 2 cores of demand the quota changes nothing a reader sees. What a reader sees past it:
a fill slower in proportion to the readers filling at once, an ask's frame later by its place in the workers' queue,
and at most one pause of every session at a period's end.

## 3 · What a session costs the server's processor

**measured** ([`load-by-transport.md`](https://github.com/dary-dc/wt-pacs/blob/a5e352555376714f8cd95fcb986eaac7c6045cae/docs/server/evidence/load-by-transport.md)
§7 at `a5e352555`, `claude/native-load-run`; fixtures as it names them: one synthetic series of `dbts_b1`'s 50 frame
sizes, GitHub `ubuntu-24.04` runners of 4 x86 cores, the server on core 0 with the router's softirq, a kernel link
40 ms each way at 20 Mbit/s a session, N = 1 and 16, no phone, no radio, nothing above 20 Mbit/s a session, no ARM host).
The server process's user + system time a MB the reader needed, **derived** as WS's median × the round-paired ratio,
over the four links and both N. The time includes the router's softirq done in the server's context (the source's §7): a
ceiling for a host without the lab's router. The WebTransport ranges at N = 16 include three cells the source marks
saturated (clean, r1, police); its claimed cells alone give the same 5.4–8.6 × ratio, so the ranges stand (2026-12-26):

| transport | ms of CPU a MB needed | sent a byte needed |
| --- | --- | --- |
| WebTransport, `bbr` (the default) | 15–23 | 2.07–2.63 |
| WebTransport, `bbr-bound` | 4.9–6.3 | 1.06–1.13 |
| raw QUIC, the native client | 10–18 | 1.23–2.76 |
| WebSocket | 0.84–2.75, its kernel's TCP work outside it | 1.04–1.10 |

* **A fill** costs its link's rate times that: at *G* Mbit/s, *G*/8 MB/s needed (derived). On WebTransport with `bbr`:
  0.04–0.06 of a core at 20 Mbit/s, 0.19–0.30 at 103, 0.41–0.63 at 218. **Cross-check** (derived against measured):
  16 fills at 20 Mbit/s come to 0.60–0.92 of a core; the run saw the server's core reach 0.9 for over 1 s in exactly
  that cell (WT, N = 16), and nowhere else.
* **A scroll** asks exact frames at a reader's pace and is bound by the same link (`docs/transport/link-profiles.md`): it
  costs no more a second than a fill on that link (derived). **measured**, an older build and rig
  ([`../../server/session-cost.md`](../../server/session-cost.md) §Results, 4-core cloud container): 5.3–7.1 ms a wire MB
  for the exact frames and the view, 0.034–1.544 s of server CPU for a whole drilled session (*corrected 2026-12-26*: ~~0.06–1.5 s~~).
* **A quiet read** sends nothing: the server's keep-alive is off (`docs/defaults.md`), so a dwelling session costs
  the server only the client's packets, if any (theory; not measured).

## 4 · How many readers two cores hold (derived)

Fills at once on 2 cores = 2000 ms / (*G*/8 MB/s × the cost a MB). *G* from `docs/transport/link-profiles.md` §1
(Ookla tiles, 2026 Q3): mobile 18 · 103 · 309 Mbit/s and fixed 40 · 218 · 468 Mbit/s (p10 · p50 · p90, world; a link's capacity to a near
server, more than one session to a far one gets, so the cores below are on the dear side);
83 Mbit/s is where the phone's view decodes slower than the link (its *answer, short*).

| link | WebTransport `bbr` | `bbr-bound` | native QUIC | WebSocket (process only: at most) |
| --- | --- | --- | --- | --- |
| 18 Mbit/s (mobile, p10) | 39–59 | 141–181 | 49–89 | ≤ 323–1 058 |
| 83 Mbit/s (the phone's decode) | 8–13 | 31–39 | 11–19 | ≤ 70–230 |
| 103 Mbit/s (mobile, median) | 7–10 | 25–32 | 9–16 | ≤ 57–185 |
| 218 Mbit/s (fixed, median) | 3–5 | 12–15 | 4–7 | ≤ 27–87 |

**Readers held** are more than fills at once by the share of a visit spent filling: a 100 MB series fills in about 8 s
at 103 Mbit/s, so a reader who opens a new series every 2 minutes (an **assumption**: no reader's log exists,
`session-cost.md` §1) fills a fifteenth of the time, and 2 cores hold about 100–150 such readers on the default
transport, against the admission bound of 256 sessions (`docs/WIRE.md` §How many sessions a server admits). One
reader's session is one connection, so one fast fill uses about one core at most (theory): 1 000 / 15–23 ≈ 43–67 MB/s,
350–530 Mbit/s of what it needed, which under `--cpus 1` would be the whole quota.

**Scope.** The cost a MB is from 20 Mbit/s sessions on x86 runners; at faster links GSO batches more packets a call
(theory), which would lower it, unmeasured; on ARM, unmeasured. The readers' pattern is an assumption.

## 5 · Verdict (theory, with its scope)

**Keep 2 as the default, raise it per host where more readers fill at once, and drop the quota for a weight only if
the cap itself is not wanted.**

* The quota costs a reader nothing until the server needs 2 cores in a 100 ms period (§2); its one risk past that, a
  pause of every session, is bounded by §2 and short. So "keep 2" and "raise it" differ only in capacity: 2 cores hold
  7–10 fills at once on the default transport at the median mobile link, 3–5 at the median fixed one, about 3× that
  with `bbr-bound` (§4).
* A weight (`cpu_shares`) gives the server every idle core and a share under contention, with no cap: it would undo
  the cap the owner asked for (2026-12-15, `docs/defaults.md`), which keeps the host's other parts (nginx, the
  daemon, a login) cores of their own however busy the server is. Nothing measured here argues for undoing it.
* No run was made: the brief asks for one only if the theory leaves the choice open, and none of its outcomes would
  move this one. A run would measure the cost a core already measured (§3) and a cap the kernel defines (§1).
  **What refutes §2:** a deploy's `cpu.stat` showing `nr_throttled` rising while the container's CPU stays well under
  2 cores; it is readable on any host (`docker exec <server> cat /sys/fs/cgroup/cpu.stat`, cgroup v2).

## For the owner, in plain words

The server's container may use two of the machine's cores. That limit is a cap per tenth of a second: as long as the
server needs less than two cores, it changes nothing a reader sees; when it needs more, it simply runs as a two-core
machine, and in a rare case every reader's transfer pauses for a few hundredths of a second at most. How much is two
cores? From the load test on file, one reader loading a series over a typical phone connection (about 100 Mbit/s) uses
a fifth to a third of a core with today's default, so about seven to ten readers can be loading at the same instant
before anyone is slowed; readers who are only looking at images cost almost nothing, so many more can be connected at
once, perhaps a hundred or more if each loads a new series every couple of minutes (a guess: we have no real usage).
The bounded sender you are deciding on would roughly triple that. So: keep 2 on a small machine, raise it on a bigger
one if many readers will load at once, and keep the cap you asked for, since replacing it with a weight would only let
the server crowd out the rest of the machine. Nothing new was measured: these are earlier measurements on cloud test
machines with sixteen readers at most, at 20 Mbit/s each, and arithmetic on them.
