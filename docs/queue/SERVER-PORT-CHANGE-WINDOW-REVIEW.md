state: started
started: 2026-12-21 17:18 UTC
heartbeat: 2026-12-21 17:27 UTC
by: XwUouhYY
outputs: (none yet)

## Plan

Decided by the brief: a blind review of PR 589 (`claude/server-port-change-window`), merging into `claude/release-v0`
only with a fix and the gate green on the merged tree. Steps, simplest first:
1. Re-run both tests (port-only change, new address) on the PR branch, IPv4 control included; repeat to see they hold.
2. Read the patch line by line against quinn-proto 0.11.19 `migrate()` and RFC 9000 §9.4; the test's DualStackView
   against ipv6(7) and quinn-udp's address handling.
3. Mutants of my own (patch and test), each run; a survivor is a finding.
4. Merge `--no-ff` into a local tree of `claude/release-v0`, run `scripts/gate.sh --brief` there, every skipped step named.
Rules out: a merge on any blocker or a red or unrun gate step that the change could move; nothing timed.
Checked by: each mutant's run; the gate log in `docs/queue/SERVER-PORT-CHANGE-WINDOW-REVIEW/`.

## Resume

2026-12-21 17:27 UTC: 18:05 UTC: merged tree 97ccf9220 local only (not pushed); gate.sh stops at prerequisites (no WASM client, no wasm32 target; installing forbidden); running the server, native-client, carrier, sender, patch and repo steps by hand (/tmp/rev/handgate.sh). Next: if all pass, push the merge to claude/release-v0, read CI's gate on it, line doc, done.
2026-12-21 17:26 UTC: 17:58 UTC: re-run 5/5 pass both sockets; no-fix control 5/5 fails dual-stack only, IPv4 kept; mutants R1,R3,R4 killed, R2 (drop is_ipv4) survives (no IPv6 here); rows in docs/queue/SERVER-PORT-CHANGE-WINDOW-REVIEW/. Next: merge --no-ff into a local release-v0, scripts/gate.sh --brief --log.
2026-12-21 17:22 UTC: 17:35 UTC: plan pushed; patch read against quinn-proto 0.11.19 migrate() and quinn-udp 0.5.16 decode (no unmapping), upstream main unchanged. Next: in /tmp/wt-rev (PR branch) cargo test -p series-server -- congestion_window x5, then own mutants R1-R5, then merge into release-v0 and gate.
2026-12-21 17:18 UTC: claimed. Next: the brief.

## Result
