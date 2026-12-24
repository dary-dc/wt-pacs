state: done
started: 2026-12-24 13:07 UTC
heartbeat: 2026-12-24 15:22 UTC
by: Qgif1q6V
outputs: claude/native-shared-switch-parts e7f5e5df7 (fix 496d2799b), PR 788; CI claude/release-slow-link-loaded run 51610140241 green

## Resume

2026-12-24 15:22 UTC: CI gate 51610140241: lab, native, parts green, product still running; result drafted; next: ledger.py done
2026-12-24 15:02 UTC: fix 496d2799b, docs e7f5e5df7 pushed; mutant 3/3; waiting on CI gate run 51610140241 (claude/release-slow-link-loaded); then PR 788 comment-free update, done
2026-12-24 14:53 UTC: mechanism run ~16/20 rounds: after 0 drops in 45 suites, before drops in 8 of 48; still running
2026-12-24 14:33 UTC: counted: before 1/54, after 0/54 (inconclusive alone); mechanism run e3b62b310 started 14:40: mech.py lab/target/bins scratchpad/mech-runs.tsv (~25 min); then mutation, docs
2026-12-24 14:29 UTC: slow-runs to round 14 pushed (1 before failure); rerun still going
2026-12-24 14:19 UTC: rounds 1-7 pushed; rounds 8-18 rerunning into the scratchpad's slow-runs.tsv from 14:20 (runs.py ... 8 3), ~25 min; then copy in, mutation, docs
2026-12-24 14:08 UTC: slow-runs.tsv: 7-8 rounds of 18 pushed, no failure yet; runs.py still running
2026-12-24 13:58 UTC: fix 496d2799b pushed (PR 788's branch); protocol dcea2d291; running runs.py lab/target/bins slow-runs.tsv 1 3 from ~14:05 (~25 min); resume: python3 -I /tmp/wt-ledger/docs/queue/SWITCH-CLIENT-RECONNECT-SILENCE/runs.py BIN OUT <next round> 3; then mutation, §7.5, §7.2 counts, line doc
2026-12-24 13:56 UTC: cause: the relay's socket from the server drops under load (reader thread starved), the hole's retransmission waits behind the relay's queue: 9/210 failures, all with drops (NOTES.md); next: fix = that socket's SO_RCVBUF raised, pre-register, before/after runs.py 1 3
2026-12-24 13:50 UTC: cause-runs-3 running (diag3.bin, 40 rounds, from ~13:48); far-socket drops seen in passing runs too
2026-12-24 13:41 UTC: cause-runs-2: the failure had sent=udp_rx=487, queued=348: a hole upstream of the relay's queue; running cause.py diag3.bin cause-runs-3.tsv 40 (far socket drops)
2026-12-24 13:29 UTC: cause-runs-1: 3/90 failed, loop alive, relay alive, no reads queued; running cause.py diag2.bin (gap.py with SLOSS) cause-runs-2.tsv 40; next: sent vs udp_rx at the failures
2026-12-24 13:17 UTC: cause.py running since 13:30 (30 rounds of three suites, diag.bin, cause-runs.tsv in the ledger tree, not yet pushed); 6 rounds no failure so far
2026-12-24 13:13 UTC: gap.py, cause.py pushed; running: cause.py diag.bin (a8119b19f + gap.py) cause-runs.tsv 30, three suites at once, ~20 min; next: read SGAP/RELAYGAP of the failures
2026-12-24 13:08 UTC: claimed; next: diagnostic patch (SGAP: silence change's quiet, the main loop's tick gap, the relay's longest send gap) on a8119b19f, three suites at once
2026-12-24 13:07 UTC: claimed. Next: the brief.

## Result

Cause located: the fixture. Under three suites at once the slow-link relay's socket from the server dropped datagrams (its reader thread descheduled, a 212 992-byte buffer); the lost one was resent behind the relay's queue, so the client read nothing for 302-310 ms while datagrams kept arriving (sent = udp_rx, 17-348 queued). Every failure where drops were read (6) had 1-15. The client is unchanged; no client fix row.
Fix `496d2799b` (claude/native-shared-switch-parts, PR 788): that socket gets a 4 MiB receive buffer (granted up to net.core.rmem_max: 4 MiB here; a host at the common 212 992 gets nothing from it).
Measured, one cloud container (4 CPUs, debug, loopback), interleaved, pre-registered dcea2d291 and e3b62b310: counted run (runs.py 1 3, 18 rounds) before 1 of 54, after 0 of 54, under the 2-5 predicted, so inconclusive alone; mechanism run (20 rounds) relay drops in 11 of 60 suites before (3-84), 0 of 60 after; the test failed 1 of 60 before, 0 of 60 after. Mutant (the read hook's silence restart removed) fails the fixed test 3 of 3.
Docs `e7f5e5df7`: shared-switch-parts.md §7.5; §7.2's "no relay drop" and §7.3's counts corrected in place; the line doc (12 286 bytes). Raw rows: docs/queue/SWITCH-CLIENT-SLOW-LINK-LOADED/ on claude/work-ledger (rounds 8-18 of the counted run rerun after a ledger rebase replaced the file under the runner; NOTES.md).
Gate: --quick stops at its prerequisites here (WASM client not built); CI's gate on claude/release-slow-link-loaded at e7f5e5df7: run 51610140241 green (lab, native, product, parts, deploy).
Nothing else to act on: the product's 3 s silence would need a 3 s queue ahead of a lost datagram to count such a wait (theory, not measured).
For the owner: one lab test sometimes saw a network change that was not there when the machine was busy. The test's stand-in for a slow network sometimes lost a packet when the machine was busy, and the resent packet waited at the back of a long line, so the client heard nothing for just over the test's 300 ms limit. The stand-in now keeps a larger buffer and lost nothing in 60 busy runs (before: 11 of 60). The client itself was right and is unchanged. No decision is asked of you.
