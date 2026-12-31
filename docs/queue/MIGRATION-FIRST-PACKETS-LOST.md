state: done
started: 2026-12-31 19:59 UTC
heartbeat: 2026-12-31 20:12 UTC
by: r9Ctr11K
outputs: claude/migration-what-decides-it, c3d531cf2e, PR 1105

## Plan

* Decided by the brief: five cases in `lab/migration/` on PR 1105's branch, idle limit 30 s, 5 runs each side by side, §8 rewritten in place with results; nothing in `server/`, `client/` or the gate.
* The loss, simplest first: an `nft` drop rule in the server's namespace on `lte` egress for a fixed first while after the cut (no `tc` in the container; holding the server would stop its counting). The rule's own counter proves the first flight dropped; the `lte` link's RX counter and an accept counter prove the client's packets arrived; the same counters give the bytes received and sent on the new address while held.
* Moves started and proven: quinn's `trace` log (`migration initiated`, `path validation failed`, `new path validated`), counted by run.sh beside each run; the server's existing facts (handshakes, order, longest wait) asserted per case.
* Cases: `lost-writes` (4 B/s), `lost-padded` (about 1,000 B/s), `lost-keep-alive` (reads, 1.5 s keep-alive), `lost-owed-ack` (reads, no keep-alive, 10 ms spacing, rounds until 5 moved first, only those counted), `writes-slowly` (control, nothing dropped).
* Checked by one mutant per case, each a temporary edit, seen to fail, rows kept; the keep-alive options table derived from these numbers, labelled.

## Resume

2026-12-31 20:12 UTC: 21:20 UTC: §8, README third table, app.md pushed (c3d531cf2e); mutants 15 of 15 fail. Next: scripts/gate.sh --quick --no-browser --brief, then ledger done.
2026-12-31 20:09 UTC: 21:00 UTC: rows pushed (ca24b23a08): 25 of 25 pass, lost-owed-ack 6 of 15 moved first, all 6 timed out. Next: mutants (one temporary edit per case, RUNS=3), then §8 and README.
2026-12-31 20:06 UTC: 20:45 UTC: cases pushed at 4231946653 (nft hold, 30 s idle, moves and returns at the send tick). Next: cd lab/migration && cargo build && ./run.sh lost-writes lost-padded lost-keep-alive lost-owed-ack writes-slowly, rows into rows/2026-12-31-first-packets-lost.txt; extra lost-owed-ack rounds until 5 moved; then mutants.
2026-12-31 20:03 UTC: 20:25 UTC: plan pushed; iproute2 installed by apt (not in the container), nft present. Next: five cases in lab/migration (main.rs, run.sh) on claude/migration-what-decides-it, then runs.
2026-12-31 19:59 UTC: claimed. Next: the brief.

## Result

Done at c3d531cf2e on claude/migration-what-decides-it (PR 1105 updated): page §8 rewritten with its results, lab/migration README §The third table, rows/2026-12-31-first-packets-lost{,-mutants}.txt, docs/lines/app.md.
Fixture: one cloud container, Linux 6.18, veth, no delay, debug build, quinn-proto 0.11.19, idle limit 30 s; an nft rule drops all the server sends over lte for the 2 s after the cut and counts both ways. Behaviour, not a phone's times.
Measured, 5 runs a case side by side: lost-writes 5/5 (given up 3.07–3.09 s after the move, moved again at the next write; longest wait 3.45–4.47 s); lost-padded 5/5 (never given up; wait 2.34–2.47 s, the next packet fell in the drop too: what the prediction missed); lost-keep-alive 5/5 (given up, moved again at a doubled probe 0.93–1.34 s later; wait 4.03–5.63 s); lost-owed-ack 6 of 15 cuts moved first, 6/6 given up and timed out at 30 s; control 5/5 one move, wait 29–477 ms.
The drop counted: 2 packets / 2,582 bytes sent and dropped while 641–780 bytes received (65 for lost-owed-ack): blocked by the anti-amplification limit, as on the phone.
One mutant per case, 3 runs each: 15 of 15 fail. The native keep-alive's options tabled in §8, derived where not run; nothing chosen.
Gate: --quick --no-browser stopped at its prerequisites (the WASM client unbuilt in the container); comment budget, links (3 unresolved, as before), personal paths ok; CI on the PR is the gate's run. iproute2 installed with apt for the runs.
For the owner: when the first packets on the new network are lost, quinn gives the move up after about 3 s and goes back to the dead network; only a client that sends again moves back. Every client that kept sending kept its connection (waits 2.3–5.6 s here); the one with nothing more to send lost it, 6 of 6. Which keep-alive the native client should use is yours to decide.
