state: done
started: 2026-12-23 17:20 UTC
heartbeat: 2026-12-23 17:24 UTC
by: 9GiVcfHQ
outputs: claude/ideal-protocol 842fa01d4, PR 763

## Resume

2026-12-23 17:23 UTC: 17:45 B1, M1, m1-m5, n1 edited, pushed 06eaf77eb; next: line doc transport.md, scratch merge size check, PR 763 body, done
2026-12-23 17:21 UTC: 17:25 brief read; page docs/design/protocol.md on claude/ideal-protocol at 23c194d09; next: B1 in §4, then M1, minors
2026-12-23 17:20 UTC: claimed. Next: the brief.

## Result

Done. `docs/design/protocol.md` on `claude/ideal-protocol` at 842fa01d4 (PR 763, draft, updated), docs only, nothing built or run.
B1: §4 now says A keeps the cancel refusal and C and B supersede it for frames held and not yet written; judged on bytes (dropping never adds a byte; at most 1 + 3/65 ≈ 1.046 for A against 1.00 a jump at a 65-frame window, derived upper bound; 1.00 for all on dbts_a1) and on the ADRs' latency bound ((D − 1)·Tf, D = askDepth 4). Limit found here (theory): C's and B's server, holding the whole order, would write ahead up to the 6 MiB credit and so send more stale bytes after a jump than A unless it caps frames written ahead at askDepth; that cap is now part of C and B. The ordering ADR's generation sentence answered; a row added to the one-screen table; a clause added to the owner's paragraph.
M1: the files that change, listed as uncounted with the grep command (WASM client, wire.ts, contract, ts and server wire tests, telemetry, perf_counts.mjs, server README).
m1: B with `have` 64–65 B, C's 74–102 B said without `have` (example 96 B, 111 B with it). m2: 23 lab files, 59 with the method names, command given. m3: "queue row 249" replaced by its evidence file. m4: advocates said to be fresh subagents of the writing session. m5: step and steady scroll are one message under A too; the gain is on a jump and a turn back. n1: §9.5.1.
Checked: numbers recomputed (`${#s}`+4 B); scripts/check_links.py 3 unresolved, the base's 3; scratch merge onto claude/release-v0 f893d7743 (904ccf509): every line doc within 12 288 B (transport.md 12 267 B). Gate not run (docs only).
For the owner: the page now tells the team that the proposed message lets the server skip frames it has not yet sent when the reader moves on, reversing an old decision against cancelling; that saves a few frames on a jump at most, and only if the server is also told not to run further ahead than the browser asks today.
