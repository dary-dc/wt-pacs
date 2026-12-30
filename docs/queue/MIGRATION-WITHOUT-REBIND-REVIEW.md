state: done
started: 2026-12-30 23:20 UTC
heartbeat: 2026-12-30 23:27 UTC
by: K1RxnVJM
outputs: review on claude/work-ledger c053a596e4 (docs/queue/MIGRATION-WITHOUT-REBIND-REVIEW/review.md); PR 1104 reviewed at 18be98800f; fix rows appended

## Plan

Decided by the brief: blind review of `lab/migration/` at 18be98800f (PR 1104); run first, then read.
1. Build and run `run.sh` as written (25 runs); record the output.
2. Mutants, one per cause, each in a scratch copy, never pushed to the branch: `rebind` added to `moves`/`stays`; the wildcard bound to the `wifi` address; keep-alive dropped in the silent case; the pause dropped. Each must make its case's assertion fail (or show why it cannot).
3. Read the program for a pass without migration: is the handshake count from the server's own accept loop, could a second connection go uncounted, is "new address" checked against the first, are numbers checked both ways.
4. Name every line, flag and helper that serves no row of the table.
5. Check each claim about quinn/the kernel against quinn 0.11.11 / quinn-proto 0.11.19 source from the cargo registry.
Ends "holds", or appends one fix row and its review to the queue file.

## Resume

2026-12-30 23:24 UTC: 23:50: 25/25 pass as written; source claims checked (quinn-proto 0.11.19, quinn 0.11.11, quinn-udp 0.5.16): all hold. Next: mutants built from a scratch copy, run with BIN=… ./run.sh.
2026-12-30 23:23 UTC: 23:40: run.sh as written 25/25 pass at 18be98800f (iproute2 installed in the container). Next: mutants in /tmp/mig scratch, source check in ~/.cargo/registry quinn-proto-0.11.19.
2026-12-30 23:20 UTC: claimed. Next: the brief.

## Result

Fix rows appended: MIGRATION-WITHOUT-REBIND-FIX and -FIX-REVIEW. Review page: docs/queue/MIGRATION-WITHOUT-REBIND-REVIEW/review.md, raw rows beside it (ledger c053a596e4). Reviewed PR 1104 at 18be98800f; nothing merged, nothing pushed to its branch.
Fixture: one cloud container, 4 cores, veth, no loss or delay, IPv4, debug build, quinn 0.11.11 / quinn-proto 0.11.19 / quinn-udp 0.5.16. Behaviour only: no time here is a phone's.
Run as written (measured): 25 of 25 pass in 8.7 s.
Mutants (measured): binding the wifi address fails moves and silent-keep-alive (10/10). Dropping the keep-alive fails silent-keep-alive (5/5). Adding one fails silent (5/5). A rebind fails stays (5/5).
Two gaps. A rebind added to moves still passes 5/5 with a new port, because the port is printed but never checked. With the pause dropped, silent-keep-alive passes 20/20 even though 9 of those runs moved on an ACK it owed at 2.02–2.10 s rather than on the keep-alive. (The same mutant fails silent in 13 of 20 runs.)
No run passes without a migration or through a second connection that goes uncounted (read). Every sentence about quinn and the kernel matches the locked source. One nit: local_ip is a field, not a method.
Can be taken out: the client's two "ended:" prints and the unasserted "server's 0..N" count. run.sh's until loops have no bound.
For the owner: the test shows what it claims. But the program would also say "pass" if someone added the rebind it is meant to rule out, or if the silent case moved for the wrong reason. Two one-line checks fix that.
