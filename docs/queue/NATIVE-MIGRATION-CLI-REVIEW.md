state: done
started: 2026-12-21 14:39 UTC
heartbeat: 2026-12-21 14:47 UTC
by: YAMoFxEx
outputs: findings docs/queue/NATIVE-MIGRATION-CLI-REVIEW/ at 516cecac3 on claude/work-ledger; PR 585 reviewed, not merged

## Plan

Decided by the brief: blind review of `claude/native-migration-cli` at d86ab0b3a (PR 585); nothing merged, no branch of mine.
1. Read the code whole (`lab/switch-client/`: main, run, path, wire, netlink, rows; tests; emulate.sh; README) against the
   NATIVE-MIGRATION-CLI brief: knobs (pace, frame, trigger, 0-RTT) and nothing else; rows per event; both builds.
2. Whether the two modes differ only in the move: diff the code paths `reconnect` and `migrate` take after the change.
3. Build and run the tests; mutants of my own (at least one per claim a test makes, plus the mode split), each run.
4. Re-run the emulated switch (emulate.sh in netns) for both modes and both triggers; compare rows with the pushed ones.
5. Comment budget (`scripts/comment_budget.sh`) and the gate as the worker ran it.
Findings: blocker / major / minor / note, each with how it was found, in this file's Result and
`docs/queue/NATIVE-MIGRATION-CLI-REVIEW/findings.md`; a blocker appends -FIX and -FIX-REVIEW rows (the review fix loop).

## Resume

2026-12-21 14:44 UTC: emulated 7 cells re-run, all ok (scratchpad; to push as rows). Found: stall fires a false change on every ask when pace>silence (protocol's 937 ms pace) - reproduced on loopback; ask rows stamped at the tick, before the handshake in reconnect; refusals loop. Next: mutants, then findings.
2026-12-21 14:42 UTC: tests pass here (5); quinn rebind pings (read at 0.11.11); server max_early_data_size=0 confirmed in source. Next: emulate.sh re-run, 7 cells, into docs/queue/NATIVE-MIGRATION-CLI-REVIEW/rows/ (iproute2 installed), then mutants.
2026-12-21 14:40 UTC: plan pushed; code read whole at d86ab0b3a (main, run, path, wire, netlink, rows). Next: cargo test -p switch-client in lab/, then mutants, then emulate.sh re-run.
2026-12-21 14:39 UTC: claimed. Next: the brief.

## Result

Done: blind review of PR 585 (`claude/native-migration-cli` at `d86ab0b3a`), not merged; findings in `docs/queue/NATIVE-MIGRATION-CLI-REVIEW/findings.md`, re-run rows in its `rows/`, mutants in `mutants.txt`.
Re-run (measured): 5 tests pass; the 7 emulated cells all end `done`, every frame whole, as the worker found. The two modes differ only in the move but for M1's stamping and the old connection's close leaving from the new socket (read).
B1 (blocker, measured): `--trigger stall` fires a change on every ask when the pace exceeds the silence, with no network change: loopback, pace 500 ms, 8 frames, reconnect made 8 connections; the protocol's E-err runs at 937 ms.
M1: `ask` rows carry the pace tick's deadline, so one written after a reconnect's handshake is stamped before it (56.968 vs 60.072 ms, re-run). M2: the protocol's C0 arm and E-err's socket send error are not in the tool. M3: 6 of my 8 mutants survive (triggers, the fill's resume point, 0-RTT).
m1-m4: a refused frame is re-asked every tick and the run never ends; a failed redial under the OS trigger is never retried; `udp_rx` can double-count; the emulated pace cells switch while nothing is owed.
Fixtures: cloud container, debug builds, unshaped veth, synthetic 64 x 256 KiB and 8 x 64 KiB series, one run per cell; no device, Android build not redone; gate stops at prerequisites (no WASM pkg); no CI runs on the branch.
NATIVE-MIGRATION-CLI-FIX and its review appended (the review fix loop); no row waited on this review. `docs/lines/native.md` is on the worker's branch: the fix row updates it.
In plain words: the tool works for the switch it was shown, but its "stalled" detector mistakes a slow reading pace for a dead network, one time column is early exactly where the comparison is made, and two of the protocol's arms are missing; all fixable in the tool alone, before any run.
Owner decision (carried from the worker, unchanged): whether the server should accept 0-RTT so the reconnect-with-0-RTT arm can run (a server change).
