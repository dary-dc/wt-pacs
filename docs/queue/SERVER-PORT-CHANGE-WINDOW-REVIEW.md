state: started
started: 2026-12-21 17:18 UTC
heartbeat: 2026-12-21 17:18 UTC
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

2026-12-21 17:18 UTC: claimed. Next: the brief.

## Result
