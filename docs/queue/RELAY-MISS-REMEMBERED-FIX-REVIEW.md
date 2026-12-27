state: done
started: 2026-12-27 01:23 UTC
heartbeat: 2026-12-27 01:47 UTC
by: HR2yvMBE
outputs: docs/queue/RELAY-MISS-REMEMBERED-FIX-REVIEW/ on claude/work-ledger; reviewed claude/relay-miss-remembered 5392578a8, PR 1003; ready to merge

## Plan

Blind review of PR 1003 at claude/relay-miss-remembered 5392578a8 against b8d46921c (the reviewed tip).
1. Read the diff: the one spawn where the miss and the memory meet against dialEither's last line; nothing else moved (diff stat).
2. Build both --release here; run relay_checks.sh (the tip's) on the tip and on b8d46921c's lib.rs: tip 13/13, parent
   false on slow-handshake-next-over-quic only. Not timing-bound: read how the check orders the pause, the miss line and
   the resume; rerun it a few times and with a longer QUIC_DEADLINE.
3. Redo the author's four mutants and one of my own (spawn only on the miss path); each caught.
4. cargo test -p loopback-relay, fmt, comment budget; the page's table and two differences against the code.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-27 01:35 UTC: 2026-12-27 01:35 UTC: fixed 13/13, parent false on slow-handshake-next-over-quic only, miss-only caught by udp-passed-back-to-quic; cargo test 2 passed, fmt, budget ok; gate stops at prerequisites (no wasm pkg). arms.sh still running (4 mutants, 2 loaded). Next: findings.md, push rows, done.
2026-12-27 01:30 UTC: 2026-12-27 01:30 UTC: fixed 13/13 here (rows fixed-1/). Running /tmp/claude-0/s/arms.sh (copy in docs/queue/RELAY-MISS-REMEMBERED-FIX-REVIEW/arms.sh): parent, miss-only, 4 mutants, fixed under load x2 -> summary.txt. Next: cargo test, fmt, budget; findings.md.
2026-12-27 01:26 UTC: 2026-12-27 01:26 UTC: diff read (one spawn after both paths; script +slow check). Building series-server and loopback-relay --release in /tmp/wt-tip (CARGO_TARGET_DIR=/tmp/wt-tip/target). Next: fix/run.sh arms + own mutant (spawn on miss path only) + repeats of the new check under CPU load.
2026-12-27 01:23 UTC: claimed. Next: the brief.

## Result

Ready to merge: claude/relay-miss-remembered, 5392578a8 (PR 1003, draft into claude/app-studies-gather; merge PR 1001 first, m4). No blocker, no fix rows.
Rule (derived from the code): the dial beside is spawned after the if-!contains block whenever the network is remembered, so after the miss's insert as after the memory: the same point as dialEither's `if (first && overWebSocket) void probe(...)`. B1 closed, one spawn, probe unchanged, nothing else moved.
Measured here (cloud container, 4 CPUs, loopback; relay_checks.sh's 64 x 256 KiB series, UDP dropped by iptables, server paused by SIGSTOP; one run per arm, behaviour only): fix 13 of 13, and 13 of 13 twice with 4 busy loops beside it; b8d46921c false on slow-handshake-next-over-quic only; the author's four mutants caught as reported; this review's miss-only mutant caught by udp-passed-back-to-quic.
Not timing-bound: on b8d46921c the check is false whatever the timing (the memory sends session 2 over TCP); on the fix the dial beside answered 84 ms after the miss under load, against its 1 s deadline.
cargo test -p loopback-relay 2 passed, fmt clean, comment budget ok, line doc 12 280 bytes. Gate not run: stops at prerequisites (no wasm pkg); CI shows no run on 5392578a8.
Minors for the gathering row: m1 the wait for the miss line has no bound; m2 the page's "does not ride on a timing" overstates; m3 a third difference from the browser (a refusal), not moved here; m4 merge PR 1001 first.
Rows, arms.sh and findings: docs/queue/RELAY-MISS-REMEMBERED-FIX-REVIEW/ on claude/work-ledger.
In plain words: the fix works. After one slow connection, the relay now tries the fast way again in the background during that same visit, so the next visit is fast again, as in the browser viewer. The new test catches the old behaviour and does not depend on timing luck.
