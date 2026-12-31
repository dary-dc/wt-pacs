state: started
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
