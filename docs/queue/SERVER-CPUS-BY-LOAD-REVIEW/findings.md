# SERVER-CPUS-BY-LOAD-REVIEW: findings (2026-12-26)

Blind review of PR 988, `claude/server-cpus-by-load` at `980f66ce4` (docs and one compose comment), against its brief,
its plan and the queue file's §Reviews. The reviewer wrote none of it.

## What was checked

* **Sources, verbatim** (fetched 2026-12-26): Linux v6.8 `Documentation/scheduler/sched-bwc.rst` (both sentences and
  "cpu.cfs_period_us=100ms"), `Documentation/admin-guide/cgroup-v2.rst` `cpu.max` and `cpu.stat`'s `nr_throttled` /
  `throttled_usec`, docker/docs `resource_constraints.md` (both quotes), tokio 1.53.3 `src/runtime/builder.rs`
  ("they are not always active", "The default value is 512."). All match. The kernel's *Quota Caveats* (slices of up to
  1 ms a CPU carried across periods) do not change §2's bound.
* **§3 recomputed** from `load-by-transport.md` §7 at `a5e352555` (WS median × round-paired ratio, 8 cells): WT
  15.1–22.8, WT-bound 4.9–6.3, NQ 10.0–17.9, WS 0.84–2.75 ms/MB: the page's ranges. Sent a byte: as the page but m3.
* **§3, §4 arithmetic** recomputed (2000 ms / (G/8 × cost)): every cell of the readers table, the 0.04–0.63 core fill
  costs, the 0.60–0.92 cross-check, 43–67 MB/s, 100–150 readers at one 100 MB series in 2 min. All match.
* Inputs: link-profiles.md (18 · 103 · 309, 40 · 218 · 468, ~83 Mbit/s decode), keep-alive off (`docs/defaults.md`),
  256 sessions (`docs/WIRE.md`), the `exact` service gone from `compose.yml` (fc0666359), so the README's and
  defaults.md's single `server` line is right.
* The brief: theory first, the stall's length from the kernel's documentation, readers at common links, a run only if
  the choice stays open. The page's reason for no run (§5) holds: the choice turns on a host's load, which a runner
  does not have; the refutation check (`cpu.stat`) is named.
* Gate: CI green on `980f66ce4` (gate-passed, gate (lab), gate (product), deploy, parts). Here: `gate.sh --quick
  --no-browser` stops at prerequisites (no WASM build in this container, not installed per the procedure); comment
  budget ok, line docs within 12 288 bytes, links: the same 3 unresolved as `claude/release-v0` (pre-existing).
  Merged onto `claude/release-v0` (unchanged since the branch's base) in a scratch tree: clean, `release.md` 12 281 B.
* No queue-row name in `docs/`; `bbr-bound` is the product's setting (`server/src/transport/tuning.rs`).

## Blockers

None.

## Minors (for the gathering row; none moves the verdict)

* **m1** §3's WT range includes three cells the source marks saturated (clean, r1, police at N = 16); the source quotes
  WT at 16 only from cells with 5+ unsaturated rounds. Its claimed-cells ratio (5.4–8.6 ×) agrees with the table's, so
  the range stands, but the page should say it.
* **m2** §3's CPU is the server process's, "the router's softirq done in its context included" (source §7): a ceiling
  for a host without the lab's router. Unstated; it errs toward fewer readers.
* **m3** `bbr-bound` "sent a byte needed" 1.06–1.14: the source's WT-bound column is 1.06–1.13 (1.14 is NQ-bound's).
* **m4** §1–§2 name the blocking pool and io_uring's workers as the threads beyond the two workers; the main thread also
  runs the accept loop under `#[tokio::main]` (`server/src/transport/server.rs` `serve`), and `visit-reports` is a thread
  of its own (`server/src/transport/reports.rs:80`). Both light (theory); §2's formula counts them in *k* unchanged.
* **m5** §3 "0.06–1.5 s of server CPU for a whole drilled session": `session-cost.md` §Results' table gives 0.034–1.544 s.
* **m6** `docs/deploy/design.md` files the evidence's verdict under *Decided*, whose = "the evidence's verdict, the
  owner's to overturn". The owner has not decided; the coordinator may prefer it under *Open* until the owner reads it.
* **m7** `docs/lines/release.md` is 12 281 of 12 288 bytes: the next line added to it trips the gate.

## Verdict

ready to merge: claude/server-cpus-by-load, 980f66ce4
