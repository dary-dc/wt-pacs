# DISK-READERS-PLAN-REVIEW: findings

Blind review of PR 648, `claude/disk-readers` at `b178be614` (`docs/disk-access/evidence/asked-frame-readers.md`,
`lab/disk-readers/run.sh`, `lab/disk-readers/summary.py`, `server_ab`, the levers `--force-misses` and `--ask-slots`),
against its brief and the plan in `docs/queue/DISK-READERS-PLAN.md`, 2026-12-22. The reviewer wrote none of it. One
session took each arm's side in turn (below). Nothing was timed. The page was pushed before any counted run, and no
counted run exists.

**Verdict: one blocker (B1), five majors, three minors.** Fix rows appended: DISK-READERS-PLAN-FIX, DISK-READERS-PLAN-FIX-REVIEW.

## Rerun here (a 4-vCPU cloud container, `RWF_NOWAIT` honoured, io_uring allowed)

* `cargo test -p series-server --features lab-levers -- forced_misses ask_slots force_misses`: 3 passed, none skipped.
* Mutants:
  * `read_at_nowait` ignoring `miss_every_probe`: 2 of the 3 tests fail. Held.
  * `pipeline.rs` building the reader with 4 slots, not `*slots`: `the_ask_slots_lever_sets_where_tile_advice_starts`
    fails. Held.
  * `lab_levers.rs` `onto` dropping `ask_slots`: **every test passes** (M5).
* `summary.py` fed synthetic past-RAM rows (`s1`, 4 rounds, A2 with 10 hits in 16, fills at 1 miss in 16): every A2 row
  and every fill row printed `LEFT OUT`, and A2's contrasts printed `too few rounds` (B1).

## Blocker

**B1. The cold filter drops the rows that carry two of the page's answers.** `summary.py` `checks` leaves out every
row whose miss share is under 0.95 past RAM, fill rows included. Two kinds of row fail that floor by design:

* **A2.** It works by advising the coming names. When an advised read has landed, the probe in `TileReader::begin` finds
  the frame cached and counts a hit. So A2 is left out exactly where its advice works.
* **The fill.** It misses 0.7 to 1.1 % by design (ADR §2), so every fill row is left out.

The result is that the third question (names advised) cannot be answered past RAM, which is the only regime where the
page says it can separate. Prediction 4 also cannot be judged from the summary.

*Fix:*

* Apply the floor only to arms that warm nothing ahead (A1, A3, A4, A5, A5aa).
* Count an A2 row only when its (round, sessions) cell's A1 row passed the floor, which shows that the region was cold.
* Print the miss share as a result column for A2 and for the fill.
* Judge prediction 4 from the fill's column.

## Majors

**M1. Only the ring has an A/A.** The resolution of every contrast comes from A5aa ÷ A5. That has two consequences:

* A pool-against-pool contrast (A3 ÷ A1, A2 ÷ A1) is judged against ring noise.
* On a host that refuses io_uring, every ring row is left out by its ring count. With no A/A left, every contrast
  prints `too few rounds`, including the pool-only ones. The page says otherwise: "a ring refused on the host makes
  the ring arms pool arms".

*Fix:*

* Add a pool A/A, `A1aa`.
* Take each contrast's resolution from the A/A of the path its two arms take, or the larger of the two when they differ.
* On a host with no ring, judge the pool contrasts.

**M2. Saturation is claimed but not detected.** The page says "the server's CPU is where a forced run saturates: the
summary's results claim nothing past it". Neither `summary.py` nor `run.sh` computes utilisation, and the server and
the client are each pinned to a quarter of the cores. On a 4-vCPU host that is one core each, so the forced regime may
saturate the server at 16 sessions and the client at 256 (**D**, not measured).

*Fix:*

* Per cell, compute the server's utilisation: `cpu_ns_per_ask` × sessions × asks ÷ `wall_ns` ÷ the pinned cores. Do the
  same for the client, from its own rusage in `server_ab`.
* Mark a cell at ≥ 0.9 `SATURATED`, and judge no wait contrast in it.
* State this rule on the page.

**M3. The protocol is weakest where the page says the arms separate.** By the page's own table the separating cells are
at 1 session, plus 16 on NVMe. Past RAM, a session asks 16 frames over 4 rounds. That gives four weaknesses:

* A 1-session cell's p99 is the maximum of 16 waits.
* Half of those 16 waits are the opening burst of 8.
* Sign agreement at 4 rounds needs 4 of 4.
* The resolution is the worst A/A round.

*Fix:*

* Scale asks so that each on-demand cell holds at least 256 waits: 256 asks at 1 session, 16 at 16 sessions, and 64 and
  256 sessions as now.
* Run 6 rounds past RAM, as forced.
* Update the budget lines. The added series is about 1 × 256 × stride 2 × 7 arms × 6 rounds × 164 kB ≈ 3.5 GB (**D**).

**M4. The NVMe thread count contradicts the page's own Q.** *Where the reads wait*, NVMe row:

* It sets an unmeasured unloaded read time (0.2 to 0.5 ms) against a rate measured only at about 64 reads in flight
  (ADR §2, ~840 MB/s), and gets "~2–3" pool threads.
* At that rate, Little's law gives in flight ≈ Q ≈ 64, so the pool holds about 64 threads, not 2 to 3 (**D**).

The conclusion stands: 64 < 512, so the cap never binds before the device does. The number does not stand.

*Fix:*

* Restate the column as threads ≈ reads in flight at the device's rate.
* Name the read size of the 840 MB/s row, or say that it is not 164 kB if it was not.

**M5. Nothing shows that `--ask-slots` reached the reader.**

* The wiring in `lab_levers.rs` `onto` has no test that fails without it (mutant above).
* The rows cannot show it either. `server_ab` prints `named` as `-`, and `run.sh` keeps only hits, misses and ring from
  the server's `session reads` line, although that line carries `named=`.

If the lever were dropped, A1 would equal A5 and the summary would call it a tie.

*Fix:*

* Add a test on `LabLevers { ask_slots: Some(1), .. }.onto(..)`, mutated.
* Have `run.sh` take the session's peak `named=` into the row.
* Have `checks` leave out a row whose peak named exceeds its arm's slots.

## Minors

* **m1.** Outcome 1 (pool·1 ties ring·4) is judged on a diagonal that `CONTRASTS` does not compute. Either add (A1, A5)
  labelled "both factors", or phrase outcome 1 as "both factors tie".
* **m2.** In the forced regime, "sessions disjoint" is false past 64 sessions. `plan` is `(start + i·step) % frames` over
  2048 frames, so at 256 sessions × 32 asks the frames wrap four times. This is harmless under forced misses, but the
  sentence is wrong. Fix the wording, or set `FRAMES = max(2048, 256 × ASKS)`.
* **m3.** "Safe on a machine in use": `nice` limits CPU only. A past-RAM run fills the device's queue and evicts the
  machine's page cache while it runs. The budget should say so. `ionice` is not the fix, since the device's order is
  what is measured.

## Each arm's advocate

* **A1, pool·1.** At its best. It probes, then reads the rest on the pool, which is the fill's own mechanism in the
  slot table. It is judged against the ring's noise (M1).
* **A2, pool·1 with the names advised.** At its best in code: each name is advised once, whole, after the current
  frame's read starts. It is not at its best in the protocol (B1, M3). The page rightly gives it nothing to show under
  forced misses, because the probe misses even when the advice has landed.
* **A3, pool·4.** At its best. Its 512-thread cap at 128 sessions is its real cost, and the protocol counts it.
* **A4, ring·1.** At its best: the ring's depth is its slot count. The ring’s 15.6 µs build (the ADR’s table of variants) is about
  0.5 µs a frame at 32 asks, below any resolution here (**D**).
* **A5, ring·4, today's reader.** At its best. It is the only arm with an A/A (M1).
* **The two questions.** They are kept apart. The 2 × 2 (A1, A3, A4, A5) gives one factor a contrast, and `CONTRASTS`
  pairs them that way.

## Fixtures and limits

* The review read code and synthetic rows. Its tests ran on one 4-vCPU cloud container, with `RWF_NOWAIT` honoured and
  io_uring allowed.
* No arm was timed, and no number here is a measurement.
* The theory checks are arithmetic on the page's and the ADR's own figures (**D**):
  * 51 MB/s ÷ 164 kB ≈ 310 frames/s.
  * 103 Mbit/s ≈ 78.5 frames/s, so a throttled volume feeds about 4 sessions.
  * 840 MB/s ≈ 5,100 frames/s, which feeds about 65 sessions.

## In plain words

The plan is sound. It keeps the two questions apart and gives each arm a fair build. But as written, its scoring
script would throw away the very rows where "tell the kernel what is coming" works, and every fill row. It cannot tell
when the test machine itself is the limit. It also has too few samples at the one or two loads where the readers are
expected to differ. One quick fix round makes it ready to run on the three machines.
