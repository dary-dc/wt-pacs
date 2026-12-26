state: done
started: 2026-12-26 07:10 UTC
heartbeat: 2026-12-26 07:14 UTC
by: T2mjhouH
outputs: docs/queue/SITTING-C-TOOLS-FIX-REVIEW/findings.md (ledger bfd2d9d99); ready to merge: claude/sitting-c-tools 7fe193cac, PR 965

## Resume

2026-12-26 07:12 UTC: quinn on_sent checked (one a poll_transmit, 937); cc mutants redone, each fails; B14 ids match artifacts; next: link_facts boundary mutants, then findings
2026-12-26 07:10 UTC: claimed; reviewing 9ffb88d6b..7fe193cac on claude/sitting-c-tools: quinn source, tests, mutants, B14 artifacts
2026-12-26 07:10 UTC: claimed. Next: the brief.

## Result

B1 closed, no blocker. Ready to merge: `claude/sitting-c-tools`, `7fe193cac679250ca4f0dd66fdc920f9af729ad2` (PR 965, draft). Not merged here. Findings: `docs/queue/SITTING-C-TOOLS-FIX-REVIEW/findings.md`.
`note_sent` matches quinn-proto 0.11.19 as patched in this tree. The only congestion `on_sent` is "`.on_sent(now, buf.len() as u64, last_packet_number);`" (`connection/mod.rs` 937), once for each `poll_transmit`, and quinn 0.11.11 clears the buffer before every call (`connection.rs` 1013).
Mutants redone, and each fails. In the cc tests: "same-now growth subtracted" (the old code), "same-now entry not updated" and "`=` for `+=`". In the boundary tests: bound `<`, wake `≥`, quarter `≥`, and no min-RTT guard.
B14 checked from run 51911433721's artifacts: SHA256SUMS pass, the tarball hashes match, and each config blob hashes to its id and names its arch. The ids are amd64 `905bdc13…` and arm64 `0de81502…`, as the page records. CI's gate run 51911437896 on the tip is green.
Nothing changed outside the brief. The merged line doc is 12 286 B.
Minors for CONTROLLER-STUDIES-GATHER (theory, from source):
- m1: the README says "All three err high". But an MTU probe and an off-path PATH_RESPONSE enter quinn's count with no `on_sent` (lines 986 and 866). Each makes the wrapper low by one datagram, at most 1 452 B, until the next resync. The wording is in the findings.
- m2: the 100 ms gap in window-limited time is not pinned. The mutant `<` survives.
Fixtures: unit calls, made rows, and source reading only. Nothing ran on a phone or the lab host. The line doc is not touched, because this review pushes no branch.
For the owner: the fix is right and tested, and the rebuilt test-server image is the one recorded. One sentence in the tool's notes overstates how safe its remaining errors are. It is a wording fix, not a reason to hold the merge.
