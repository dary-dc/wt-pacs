# NATIVE-LOAD-RUN-FIX-REVIEW: PR 777 (`claude/native-load-run` at `a5e352555`) against `54e5a2383`

Blind review, 2026-12-23, by a session that wrote none of the run, its review or the fix. Against
`docs/queue/NATIVE-LOAD-RUN-REVIEW/findings.md` (B1, M1, m1–m4) and the fix row's brief.

## Recomputed (*derived from the rows*, `lab/load-by-transport/rows/counted/`, by a script of this review's own, not `summary.py`)

Round-paired ratio a run cell, median over rounds where both the arm and WS are whole and unsaturated; a run cell kept
when 5 or more such rounds. Every figure below matches the page to its rounding:

* §7's *CPU with the kernel's work* table, all ten rows, three readings (process; + core 0's softirq; + every core's).
  WT at 16 kept in 5 of 8 run cells: bursts runs 1 (5) and 2, clean run 2, r1 run 2, police run 1, as the page names.
* WS's core-0 softirq on clean, N = 1: 3.54 ms/MB run 1, 13.87 run 2 (page: 3.5, 13.9).
* P3: clean N = 1 ceiling WT 20.95–23.32, NQ 9.50–11.91; other bound run 1 WT 7.24–7.63, NQ 3.89–3.95; run 2 NQ 1.06–1.25;
  N = 16 NQ 7.53–7.58 and 1.55–4.12, WT run 2 7.09 and 1.49–2.36; WT run 1 has 1 unsaturated round (not claimed). P3 "not
  decided" follows: the bounds straddle its 2–8 × band.
* §1's split, NQ against WT in WT's claimed cells: N = 16 process 0.925–1.070, softirq 0.957–1.045, bytes 1.055–1.094;
  N = 1 process 0.453–0.605, softirq 0.519–0.686, bytes 0.453–0.980.
* `docs/transport/design.md`: WT over WT-bound in WT's claimed cells, process 2.90–4.92, with softirq 1.89–3.92 (page
  2.9–4.9, 1.9–3.9). `docs/native/design.md`: NQ 5.78–14.64 process, 1.06–5.87 with softirq (page 5.8–14.6, 1.1–5.9).
* The plain prose's ranges (10–15, 6–8, 17–26, 5–9; 1.1–6, 1.5–4, 2–9, 1.4–3.5; bound arms 2–13 and 0.7–5) are these
  ranges rounded.
* Verdict CPU lines (`summary.py rows/counted --json`): NQ `loses` on all three readings in every main cell; NQ-bound
  `loses` on each but clean N = 1 core 0 (`not decided`); WT at 16 `not decided` on clean, r1, police.
* The source quotes, fetched from Linux v6.8: `tcp_output.c` line 1228 "Note: Called under soft irq." above
  `tcp_pace_kick`; line 1215 "queue this socket to tasklet queue" in `tcp_wfree`; `tcp_ipv4.c` line 2328–2329
  "if (!sock_owned_by_user(sk)) { ret = tcp_v4_do_rcv(sk, skb);" in `tcp_v4_rcv`. Verbatim.

## Tests and mutants (this review's own)

* `summary_test.py` passes; killed: `cpu_softirq_ms_mb` on core 0 only; `cpu_core0_softirq_ms_mb` on core 3.
* `readings.test.mjs` passes (4); killed: saturation checked on `server` and `clients` only (m2's); the softirq bin as
  core 0's alone instead of the busiest core's.
* `ack_every_asks_for_one_less_unacknowledged` passes; killed: `packets - 1` → `packets` (m3's) and → `packets - 2`.

## Scope

`git diff 54e5a2383 a5e352555`: eight files, each named by B1, M1 or m1–m4 (summary.py and its test, readings.test.mjs,
tuning.rs's test, §7 and the plain prose, both design lines, `docs/lines/native.md`). Nothing else changed; every removed
phrase is a CPU figure, P3's refutation, a WT-at-16 figure or m1/m4's wording. Scratch merge onto
`claude/native-load-baseline` (`3f569f04e`): no conflict, line docs within 12 288 B, comment budget ok, `check_links.py`
3 unresolved, all pre-existing. Not run here: the full gate (no WASM build in this container), as the fix row's.

## Minors (none blocks; for the row that gathers minors)

* **m1** P2 says WT's 15.2–15.6 MB "on every link and run" at N = 16; r1 run 1 has no whole unsaturated WT visit and
  clean run 1 and police run 2 have 1 and 2. The range holds on the 5 claimed run cells (15.19–15.60): say "in the run
  cells WT claims", as M1's rule does elsewhere.
* **m2** NQ-ackfreq's 32–34 % is from the ratios to WS, as the page says; paired NQ-ackfreq against NQ directly it is
  31–32 % (process) and 28–29 % (every core). "About a third" holds either way.
* **m3** The m3 test reads quinn's `Debug` text of `TransportConfig`; a quinn release that reformats it fails the test
  loudly, it cannot pass wrongly.

## Verdict

B1 and M1 closed, m1–m4 closed, the new readings' tests mutated, nothing else changed; no blocker.
**Ready to merge: `claude/native-load-run`, `a5e352555`** (PR 777, into `claude/native-load-baseline`).
