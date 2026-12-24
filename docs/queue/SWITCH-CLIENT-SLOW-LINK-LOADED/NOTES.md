One cloud container (4 CPUs, debug build, loopback), three whole `switch-client` suites of one binary at once.
cause-runs-1.tsv: 2026-12-24 13:13-13:29 UTC, 30 rounds, a8119b19f patched by gap1.py (SGAP, RELAYGAP only).
cause-runs-2.tsv: 2026-12-24 from 13:31 UTC, 17 rounds (stopped for the next build), gap2.py (adds SLOSS).
cause-runs-3.tsv: 2026-12-24 from ~13:48 UTC, 23 rounds (stopped once the cause was clear), gap.py (adds SFAR at a change, FARDROPS at the test's end).
Across the three files: 9 failures of the slow-link test in 210 suites (3 of 90, 1 of 51, 5 of 69), each a silence change after
302-310 ms with no read row queued and the client's loop ticking (9-11 ms since its last tick). In files 2 and 3 every
datagram the relay had sent was received (sent = udp_rx), 17-348 still queued; in file 3 every failure had 1-15 drops on
the relay's socket from the server, and 2 more suites had drops (14, 75) and passed.
slow-runs.tsv: runs.py BIN OUT 1 3 per protocol.md, before.bin = a8119b19f, after.bin = 496d2799b. Rounds 1-7 from 13:58 UTC;
rounds 8-18 were written to a file a ledger `git pull --rebase` had replaced under the runner, so lost; round 8's after
rows (all passed) dropped and rounds 8-18 rerun with `runs.py BIN OUT 8 3` from about 14:22 UTC, the seeded order unchanged.
