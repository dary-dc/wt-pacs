state: done
started: 2026-12-24 08:51 UTC
heartbeat: 2026-12-24 09:45 UTC
by: 7RgG22pK
outputs: claude/native-shared-switch-parts, f35462251, PR 788; gate run 51555370133 green

## Resume

2026-12-24 09:27 UTC: f35462251 pushed also to claude/release-native-shared-switch-parts, CI gate run 51555370133 running; local gate stops at prerequisites (no WASM pkg; gate.log at ledger 5386d7da4); line doc size ok on a scratch merge onto claude/native-nearby-depth (native.md 12 144). Next: read run 51555370133, result, ledger done.
2026-12-24 09:25 UTC: docs pushed (f35462251): §7 corrected, §7.2, line doc. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/SWITCH-CLIENT-SLOW-LINK-DROPS/gate.log, scratch merge onto claude/nearby... line-doc size step, PR 788 body note, ledger.py done.
2026-12-24 09:13 UTC: alone rows complete (ledger 35379cab0: 0 drops after, 85-95 before, 0/10 failed each). Suite rows 8-18 lost (ledger tree rebased under the open file); rerunning all 18 suite rounds: runs.py 0 18 /dev/null suite-runs.tsv in /tmp/wt-ledger/docs/queue/SWITCH-CLIENT-SLOW-LINK-DROPS — do NOT pull/rebase that tree until it ends. Then: commit tsvs, §7 in place, line doc.
2026-12-24 09:02 UTC: fix 778ede970 + 6eabff2de (reader thread skips a refusal; the first try's thread ended on one: rows in first-try/, ledger 735553a35). Counted runs started at ledger f26af9364..735553a35 scripts: runs.py 10 18 in docs/queue/SWITCH-CLIENT-SLOW-LINK-DROPS (worktrees /tmp/wt-before 49d5e43e4, /tmp/wt-after 6eabff2de). Next: push tsvs, §7 in place, line doc, PR 788 comment-free update.
2026-12-24 08:55 UTC: fix 778ede970 pushed (relay reads the server's socket on its own thread; test alone: 0 drops vs 85). Running ledger docs/queue/SWITCH-CLIENT-SLOW-LINK-DROPS/runs.py 10 18 (alone with per-socket drops, then 18 whole-suite rounds, before 49d5e43e4 / after 778ede970, seed 20261224) in worktrees /tmp/wt-before, /tmp/wt-after. Next: push the tsvs, correct shared-switch-parts.md §7, line doc, PR 788 note.
2026-12-24 08:53 UTC: located: /proc/net/udp's per-socket drops, test alone at 49d5e43e4, 2 runs: all 85 on the slow relay's socket from the server (relay_far), 0 on near/server/client (scratch socks.py). Next: the relay reads that socket on its own thread (lab/switch-client/src/run.rs relay), then the test alone with the counter and 18 interleaved whole-suite rounds before/after, mutate back, §7 corrected.
2026-12-24 08:51 UTC: claimed. Next: the brief.

## Result

Located (*measured*, `/proc/net/udp` per-socket drops polled each ms): all of the slow-link relay's 85–95 drops a run are on its socket from the server, which a task on the test's one runtime thread read while that thread also ran client and server; 0 on the other sockets. A fixture, not a product socket.
Fixed in the fixture (`778ede970`, `6eabff2de` on `claude/native-shared-switch-parts`, PR 788): a thread of its own reads that socket, skipping a refusal read before the server listens (the first form ended on one: whole suite failed 2 of 2, `run: handshake`). Client unchanged.
Before `49d5e43e4` / after `6eabff2de`, seeded interleave (20261224), one cloud container (4 CPUs, debug, loopback, rmem_default 212 992): test alone 10 runs each, drops 85–95 every run / 0 every run, failed 0/10 both; whole suite 18 rounds, the test failed 0/18 / 1/18 (a change counted with no relay drop, under the suite's load, cause not located); kernel RcvbufErrors a suite run 148 159–225 220 / 41 288–87 000. The before arm is the relay mutated back (drops in 10 of 10).
The suite's remaining drops are the client's socket (12 645 in one direct test alone, 0 on the server's): tests that read 40 MB at loopback speed from a server on the client's own thread. No fix row: they need a sender on the client's own thread at loopback speed; whether a phone's client socket drops at its link's speed is not measured. The test's 1 of 18 under load is a lab test's flake (no reader, server or network pays for it; not in the gate; before 1 of 25, after 1 of 24 over both passes), so no row either.
`shared-switch-parts.md` §7 corrected in place ("losing none", "0 of 18") and §7.2 added; line doc updated. Raw rows: `docs/queue/SWITCH-CLIENT-SLOW-LINK-DROPS/` (ledger `2f70b573f`; a first pass's rows 8–18 lost to a rebase under the open file, rerun whole). Local gate stops at prerequisites (no WASM pkg); CI gate run 51555370133 on `f35462251` green (parts, lab, product, deploy).
For the owner: a lab test's stand-in slow network was itself losing packets because the program it ran in was busy; it now never misses one. The test still fails about once in 18 full runs under load for another reason, not yet found. Nothing in the product changed; no decision asked.
