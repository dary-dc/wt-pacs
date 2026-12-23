state: done
started: 2026-12-23 22:19 UTC
heartbeat: 2026-12-23 22:32 UTC
by: ULBouenS
outputs: claude/native-load-run, a5e352555, PR 777

## Resume

2026-12-23 22:31 UTC: docs pushed (a5e352555); next: scratch merge onto claude/native-load-baseline, line-doc size + check_links.py, PR 777 body, ledger done
2026-12-23 22:29 UTC: m2, m3 tests and summary.py's CPU+softirq readings pushed (486c06c1e); next: §7 B1/M1/m1/m4, P3, verdict, prose, both design lines; verdicts by python3 lab/load-by-transport/summary.py lab/load-by-transport/rows/counted
2026-12-23 22:25 UTC: summary.py's two CPU+softirq readings and m2's test pushed (a40978966); next: m3 lever threshold test in server, then §7/P3/verdict/prose/design lines
2026-12-23 22:19 UTC: claimed. Next: the brief.

## Result

B1, M1 and m1–m4 closed on `claude/native-load-run` at `a5e352555` (PR 777 updated), no rerun.
B1: §7 now gives the server's CPU a MB against WS as two bounds, each round-paired per run from `rows/counted` by `summary.py` (new readings `cpu_core0_softirq_ms_mb`, `cpu_softirq_ms_mb`, tested, two mutants killed): the process alone, a ceiling (NQ 9.5–14.6 × at N = 1, 5.8–8.2 × at 16), and process + softirq (NQ 1.1–5.9 × and 1.5–4.1 ×); the reason quoted from Linux v6.8 `tcp_output.c` (`tcp_pace_kick`, "Called under soft irq") and `tcp_ipv4.c` (`tcp_v4_rcv`).
The verdict's CPU line holds by §5's rule on all three readings (NQ loses in every cell); P3 is now not decided (ceiling over 8 ×, the other bound under 2 × in one run).
M1: WT at 16 quoted only from run cells with ≥ 5 unsaturated rounds (5 of 8); §1's split at 16 restated from them (NQ 0.92–1.07 × WT's CPU, 1.06–1.09 × its bytes).
m1 held run 2 marked as claiming nothing; m2 softirq saturation tested (mutant killed); m3 `ack_every`'s threshold tested in `tuning.rs` (mutant killed); m4 P4's ranges as cell medians and single visits.
`docs/native/design.md`, `docs/transport/design.md` (WT-bound's cut: 2.9–4.9 × process, 1.9–3.9 × with softirq) and the plain prose moved.
Checked on a scratch merge onto `claude/native-load-baseline`: line docs within 12 288 B, comment budget ok, `check_links.py` 3 unresolved, all pre-existing. `scripts/gate.sh --quick` stops at the missing WASM build (this container cannot build it; gate.log on the ledger); CI's gate does not run on PRs into this base.
For the owner, in plain words: the first write-up said an app reader costs the server 10 to 13 times the WebSocket's processor time per megabyte. That counted only the server program's own time; the WebSocket also makes the operating system's kernel do work (pacing its sends, handling acknowledgements) that a QUIC server does inside the program. Counting that work too, the app costs 1.1 to 6 times the WebSocket's for one reader and 1.5 to 4 times with sixteen. It still costs more in every case tested, but by less, and these test machines cannot pin down the exact figure. Nothing else in the result changes. FIX-REVIEW is next.
