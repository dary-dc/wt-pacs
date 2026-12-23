state: done
started: 2026-12-23 20:42 UTC
heartbeat: 2026-12-23 20:52 UTC
by: dMZ81i67
outputs: docs/queue/NATIVE-LOAD-RUN-REVIEW/findings.md; fix rows NATIVE-LOAD-RUN-FIX(+REVIEW); PR 777 not merged

## Plan
Decides: whether PR 777 (claude/native-load-run 54e5a2383) is ready to merge into claude/native-load-baseline, or which fix rows it needs.
Checks, in order: (1) the pre-registration: §5 at 16bb20e46, A2/A3 pushed before the counted run's commit (git order and the run's head_sha);
(2) the build against §5 and §A1/A2/A3 (driver, link forms, readings, --ack-every lever), nothing outside the brief;
(3) each new test rerun and mutated (summary_test.py, readings.test.mjs, the lever's server test);
(4) the rows recomputed: summary.py on the committed rows against §7's table, and the rows against the workflow artifacts where they can be read;
(5) the verdict against §5's pre-registered rule, the claim inside the fixtures (runners, N=1/16), no arm below its best.
Ends "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-23 20:49 UTC: 2026-12-23 21:20 UTC: rows = artifacts; summary recomputed matches §7's table; lab tests mutated (one survivor: softirq saturation untested); B1 forming: CPU is process-only, TCP's softirq work left out (A1's reading unused in verdict/plain prose). Next: cargo test lab_lever_ack_every + mutant, findings, fix rows.
2026-12-23 20:46 UTC: 2026-12-23 21:05 UTC: plan pushed; artifacts of runs 51411941859, 51417121178 byte-identical to committed rows (counted, trace, stopped); summary.py recomputed. Next: compare to §7, mutate tests, verdict rule; findings to docs/queue/NATIVE-LOAD-RUN-REVIEW/findings.md.
2026-12-23 20:42 UTC: claimed. Next: the brief.

## Result

Done: PR 777 (`claude/native-load-run` `54e5a2383`) not ready to merge; one blocker, one major, four minors: `docs/queue/NATIVE-LOAD-RUN-REVIEW/findings.md`.
* Held: §5 untouched from `16bb20e46`; the counted run (51411941859 at `062401aa7`) follows the amended page `cf5c911b1`, whose id every one of the 984 rows carries; all 19 artifacts byte-identical to the committed rows; `summary.py` reproduces §7's table, P1, P2, P4's bytes, P5, P6 and the held cells; the lab tests and the `--ack-every` test pass and kill their mutants (one survivor, m2).
* **B1**: every CPU figure (§7, the verdict, P3 "refuted", the plain prose's 10–13 ×, both design lines) is the server process's alone. TCP does its paced sends and ACK work in softirq, which §A1 added a reading for. That reading is in the rows but no CPU figure uses it. Counting it, NQ is 1.1–5.9 × WS at N = 1 and 1.5–4.1 × at 16 (core 0), not 9.5–14.6 and 5.8–8.2 (*derived* from the rows; the bounds also include the router's work).
* **M1**: WT at N = 16 is quoted from saturated cells in P3, §1's split, the plain prose and `docs/transport/design.md`.
* Appended: NATIVE-LOAD-RUN-FIX (text only, from the committed rows: one `summary.py` reading) and its review. No rerun.
* Line doc not touched: the branch is the run's, not this row's. The fix row updates it.
Fixtures: GitHub `ubuntu-24.04` runners, 4 cores, a kernel link, N = 1 and 16, one synthetic series.

For the owner, in plain words: the run's bytes and memory figures are sound and recompute exactly. The processor figure overstates the gap. It counts all of QUIC's work, because QUIC runs inside the server process. It leaves out most of the WebSocket's, because the kernel does that work outside the process, in its interrupt-time path. Counting the kernel's share, the app costs roughly 1.5 to 4 times the WebSocket's processor time, not 10 to 13. It still costs more, so the direction holds. The fix is a rewrite of the text from the rows already collected.
