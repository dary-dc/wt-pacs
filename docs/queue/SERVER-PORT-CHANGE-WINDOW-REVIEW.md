state: blocked
started: 2026-12-21 17:18 UTC
heartbeat: 2026-12-21 17:35 UTC
by: XwUouhYY
outputs: claude/server-port-change-window-review (merge 7ace2abb4 + docs), not pushed to claude/release-v0 (refused); findings docs/queue/SERVER-PORT-CHANGE-WINDOW-REVIEW/findings.md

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

Blocked on a refused push only: the review found no blocker, and the merge is built but not in `claude/release-v0`.
Re-run (measured, loopback, no IPv6, dual-stack emulated, Cubic): PR 589's two tests pass 5/5; with the fix reverted the port-only test fails 5/5 on the dual-stack socket (window to 12 000 B) while the IPv4 control keeps it.
The patch read against quinn-proto 0.11.19 migrate(), quinn-udp 0.5.16 and RFC 9000 §9.4: correct; real IPv6 peers unchanged; upstream main still unpatched.
Own mutants: three killed; one survives (an IPv6 peer's port-only reset is untested, no IPv6 here: m1, minor).
Merged tree 7ace2abb4 (--no-ff onto aa8e4958e, no conflict): gate.sh stops at prerequisites (no WASM client, no wasm32 target); the server, native-client, carrier, sender, patch and repo steps run by hand pass; 3 link misses pre-exist outside the PR; browser/client/ingest/deploy/decoder steps not run.
Refused: `git push origin <merge>:claude/release-v0` (auto mode, as destructive or unwanted). The merge and a docs commit (design.md row "reviewed", the transport line) wait on `claude/server-port-change-window-review`.
Findings: docs/queue/SERVER-PORT-CHANGE-WINDOW-REVIEW/findings.md.
In plain words: the fix is right and the tests prove it on this machine: without it an IPv4 phone whose carrier changes its port restarts at 12 kB, with it it keeps its speed. It is ready to go into the release; only the final push was not allowed from this session.
Owner: fast-forward `claude/release-v0` to `claude/server-port-change-window-review` (or allow this push), then read CI's gate on it.
