state: started
started: 2026-12-24 08:51 UTC
heartbeat: 2026-12-24 09:25 UTC
by: 7RgG22pK
outputs: claude/native-shared-switch-parts, f35462251, PR 788

## Resume

2026-12-24 09:25 UTC: docs pushed (f35462251): §7 corrected, §7.2, line doc. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/SWITCH-CLIENT-SLOW-LINK-DROPS/gate.log, scratch merge onto claude/nearby... line-doc size step, PR 788 body note, ledger.py done.
2026-12-24 09:13 UTC: alone rows complete (ledger 35379cab0: 0 drops after, 85-95 before, 0/10 failed each). Suite rows 8-18 lost (ledger tree rebased under the open file); rerunning all 18 suite rounds: runs.py 0 18 /dev/null suite-runs.tsv in /tmp/wt-ledger/docs/queue/SWITCH-CLIENT-SLOW-LINK-DROPS — do NOT pull/rebase that tree until it ends. Then: commit tsvs, §7 in place, line doc.
2026-12-24 09:02 UTC: fix 778ede970 + 6eabff2de (reader thread skips a refusal; the first try's thread ended on one: rows in first-try/, ledger 735553a35). Counted runs started at ledger f26af9364..735553a35 scripts: runs.py 10 18 in docs/queue/SWITCH-CLIENT-SLOW-LINK-DROPS (worktrees /tmp/wt-before 49d5e43e4, /tmp/wt-after 6eabff2de). Next: push tsvs, §7 in place, line doc, PR 788 comment-free update.
2026-12-24 08:55 UTC: fix 778ede970 pushed (relay reads the server's socket on its own thread; test alone: 0 drops vs 85). Running ledger docs/queue/SWITCH-CLIENT-SLOW-LINK-DROPS/runs.py 10 18 (alone with per-socket drops, then 18 whole-suite rounds, before 49d5e43e4 / after 778ede970, seed 20261224) in worktrees /tmp/wt-before, /tmp/wt-after. Next: push the tsvs, correct shared-switch-parts.md §7, line doc, PR 788 note.
2026-12-24 08:53 UTC: located: /proc/net/udp's per-socket drops, test alone at 49d5e43e4, 2 runs: all 85 on the slow relay's socket from the server (relay_far), 0 on near/server/client (scratch socks.py). Next: the relay reads that socket on its own thread (lab/switch-client/src/run.rs relay), then the test alone with the counter and 18 interleaved whole-suite rounds before/after, mutate back, §7 corrected.
2026-12-24 08:51 UTC: claimed. Next: the brief.

## Result
