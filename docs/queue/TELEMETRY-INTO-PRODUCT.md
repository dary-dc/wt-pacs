state: done
started: 2026-12-22 00:11 UTC
heartbeat: 2026-12-22 01:04 UTC
by: hufeGuoA
outputs: claude/telemetry-into-product 401704b4d, draft PR 604

## Resume

2026-12-22 00:55 UTC: CI deploy green at 401704b4d, gate job still running (run 50936934680); then ledger.py done
2026-12-22 00:38 UTC: CI gate red at c0db240df on check_links (5 dated reviews named the old paths); fixed 401704b4d, CI rerunning on claude/release-telemetry-into-product
2026-12-22 00:27 UTC: all local checks green at c0db240df; waiting on CI gate run 50934581100 (claude/release-telemetry-into-product); then ledger.py done
2026-12-22 00:23 UTC: draft PR 604 open, line doc pushed c0db240df; waiting on local telemetry tests + dev-feature build and CI gate run on claude/release-telemetry-into-product; then done
2026-12-22 00:17 UTC: (5) pushed 4a6add226: ADR §Read as product code; next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/TELEMETRY-INTO-PRODUCT/gate.log, then line doc, draft PR, done
2026-12-22 00:16 UTC: (3) pushed baf9a596e: numbered addresses, handover.py, mutants killed; next (5) read the crate for closed-experiment-only code, then gate, line doc, draft PR
2026-12-22 00:14 UTC: (1)(2)(4) pushed 30328a36f: both recorders moved, paths updated; next (3) client address numbered in path.rs + handover.py, then (5) the crate read, gate
2026-12-22 00:12 UTC: branch claude/telemetry-into-product at 5dc5d85cc (release tip + migration-docs-review merged); next: git mv lab/server-telemetry server/telemetry and paths
2026-12-22 00:11 UTC: claimed. Next: the brief.

## Result

TELEMETRY-INTO-PRODUCT done: draft PR 604 into claude/release-v0, branch claude/telemetry-into-product at 401704b4d (release tip + claude/migration-docs-review 45954012a).
(1)(2) lab/server-telemetry -> server/telemetry/, lab/client-telemetry -> client/telemetry/ by git mv; both off by default; server absence check passes, the client's now also matches a bundle's ../telemetry/ source path.
(3) Path rows hold no client address: client_address (a number per distinct address, order of first sight in the process, IPv4-mapped counted as IPv4), client_port, client_family. handover.py compares all three and still reads the old dry-run rows.
Mutants killed: a row writing the raw address; no canonical form for a mapped address; handover.py comparing the number only.
(4) Paths updated (workspace, Containerfile + both ignore files, gate.sh, READMEs, ADRs, lab tools); git grep finds no lab tool naming the old paths; five dated reviews annotated beside the move's commit.
(5) docs/adr/telemetry-server-pipeline.md §Read as product code: each output's users and a proposal; nothing removed.
Checked: series-server tests with and without telemetry, server-telemetry tests, dev feature set builds, recorder tests and type-check; CI gate + deploy green, run 50936934680.
Not run: scripts/gate.sh here (no WASM toolchain, no container daemon); the dev image is built only by image.yml on claude/release-v0, so its build is owed at the merge.
Fixtures: unit fixtures only (documentation-range addresses, loopback), no device or network.
For the owner, plainly: the telemetry code now lives with the product, still switched off unless built in, and the
server's per-second connection rows no longer record where a user connects from, only "address 0, 1, 2…" plus port, so a
network switch is still visible without storing anyone's IP.
Owner decision: whether to remove the per-ACK controller trace (WTPACS_CC_TRACE), used only by the finished AV1 delivery runs.
