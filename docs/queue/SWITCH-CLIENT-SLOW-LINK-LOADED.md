state: started
started: 2026-12-24 13:07 UTC
heartbeat: 2026-12-24 13:56 UTC
by: Qgif1q6V
outputs: (none yet)

## Resume

2026-12-24 13:56 UTC: cause: the relay's socket from the server drops under load (reader thread starved), the hole's retransmission waits behind the relay's queue: 9/210 failures, all with drops (NOTES.md); next: fix = that socket's SO_RCVBUF raised, pre-register, before/after runs.py 1 3
2026-12-24 13:50 UTC: cause-runs-3 running (diag3.bin, 40 rounds, from ~13:48); far-socket drops seen in passing runs too
2026-12-24 13:41 UTC: cause-runs-2: the failure had sent=udp_rx=487, queued=348: a hole upstream of the relay's queue; running cause.py diag3.bin cause-runs-3.tsv 40 (far socket drops)
2026-12-24 13:29 UTC: cause-runs-1: 3/90 failed, loop alive, relay alive, no reads queued; running cause.py diag2.bin (gap.py with SLOSS) cause-runs-2.tsv 40; next: sent vs udp_rx at the failures
2026-12-24 13:17 UTC: cause.py running since 13:30 (30 rounds of three suites, diag.bin, cause-runs.tsv in the ledger tree, not yet pushed); 6 rounds no failure so far
2026-12-24 13:13 UTC: gap.py, cause.py pushed; running: cause.py diag.bin (a8119b19f + gap.py) cause-runs.tsv 30, three suites at once, ~20 min; next: read SGAP/RELAYGAP of the failures
2026-12-24 13:08 UTC: claimed; next: diagnostic patch (SGAP: silence change's quiet, the main loop's tick gap, the relay's longest send gap) on a8119b19f, three suites at once
2026-12-24 13:07 UTC: claimed. Next: the brief.

## Result
