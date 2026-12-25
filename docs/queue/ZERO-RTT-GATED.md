state: started
started: 2026-12-25 14:29 UTC
heartbeat: 2026-12-25 15:14 UTC
by: 6DmD3eJ3
outputs: claude/zero-rtt-server-cost, e94c4dd4e, PR 857

## Resume

2026-12-25 15:14 UTC: 12-25 15:20: CI red at aa4da1049 on dep_audit drift (lab/Cargo.lock siphasher 1.0.5); bumped to 1.0.6 at e94c4dd4e. Waiting on CI for e94c4dd4e, then the result.
2026-12-25 15:08 UTC: 12-25 15:30: CI found THIRD_PARTY_NOTICES stale (bloom brings 5 crates, page said 2): regenerated + page corrected at aa4da1049. Waiting on CI's gate for aa4da1049; then the result. Commands: gh api repos/dary-dc/wt-pacs/commits/aa4da1049/check-runs
2026-12-25 15:07 UTC: 12-25 15:20: clock-patch run done (rows in docs/transport/evidence/zero-rtt-server-cost/clock/, not yet committed): base-clock 3.10, early-clock 3.08, base 4.04, early 4.38. Next: page results+verdict, commit, CI, result.
2026-12-25 15:02 UTC: 12-25 15:10: the fix exists as PR 785 (bbr-clock-at-start, owner's); my appended rows withdrawn. Protocol for early on PR 785's patch pushed 3e57a167f. Next: build base-clock, early-clock in scratch, run CELLS=used:2 10 rounds, then page + verdict, result.
2026-12-25 14:58 UTC: 12-25 15:35: cause read and written at 9694bb2db (page §Why the early 262 144 B cell is slower, verdict, design.md, native.md; m1 m2 m3 done). Next: the tests' mutants redone on the merged tree; CI on 9694bb2db; append the BBR-start fix row + review to queue-measure; result.
2026-12-25 14:55 UTC: 12-25 15:20: cause read from traces (uncounted, scratch builds with a BBR log line): quinn BBR's ProbeRtt at its first non-app-limited ACK caps the 262 kB frame's tail at 0.75 x its crude bw estimate x min RTT, a lottery in both arms; early adds (b) 2/10 rows at 7.8 R when the 0.5-RTT flight's ACK is that first one. A pilot app-limited patch did not move mode (a). Next: page section results+verdict, fix row appended, m1 m2, CI.
2026-12-25 14:46 UTC: 12-25 15:05: cause rows landed (not yet committed): BBR early 4.70 vs base 4.05 (10 each), Cubic early 6.60 vs base 6.67, no loss: C1-like (controller), C2 refuted. Trace: same bulk start at 1 R in both; early's tail after 3 R sends under a smaller cwnd. Next: instrument BBR in scratch builds to read why, then commit rows + page.
2026-12-25 14:39 UTC: 12-25 15:00: CI red at 146588a34 only on docs/lines/release.md size (12307), trimmed at 1ddc561c3; m3 done (one-line comment). Running the cause protocol (arms in scratchpad/arms, out docs/transport/evidence/zero-rtt-server-cost/cause/). Next: read rows + server logs, trace runs, page, m1 m2.
2026-12-25 14:34 UTC: 12-25 15:15: protocol for the early 262 kB cell pushed at 2f25a87b7 (evidence page §Why the early 262 144 B cell is slower). Next: build base 851d5130c and early 303c645f0-minus-bloom release servers in /tmp worktrees, run CELLS=used:2 LOGS=1 zero_rtt_cells.sh 10 rounds, 4 arms.
2026-12-25 14:32 UTC: 12-25 14:55: (2) local gate stops at prerequisites (no WASM build; installing is not a worker's), log in docs/queue/ZERO-RTT-GATED/gate.log; CI's gate is running on PR 857 head 146588a34 (run 51800070853). Next: read that run; (3) the early/no-token 262 kB cell.
2026-12-25 14:31 UTC: 12-25 14:45: (1) done: release-v0 851d5130c merged at 303c645f0 (server.rs serve_raw union), gate-on-release-prs at 146588a34, pushed; server lib 197 pass. Next: (2) read CI's gate on PR 857 and run scripts/gate.sh --brief; then (3) the early/no-token 262 kB cell; (4) m1-m3.
2026-12-25 14:29 UTC: claimed. Next: the brief.

## Result
