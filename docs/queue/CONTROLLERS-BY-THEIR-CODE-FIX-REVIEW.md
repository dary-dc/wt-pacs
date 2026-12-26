state: done
started: 2026-12-26 02:39 UTC
heartbeat: 2026-12-26 02:42 UTC
by: EVzBnrqb
outputs: claude/work-ledger findings.md; PR 939 ready to merge at 212c61e99, not merged

## Resume

2026-12-26 02:40 UTC: crate cells checked (cubic, min_max, connection, bbr expiry, patch, stream-shape OK); PR pages via subagent; next: 2481/noq/s2n/QUICHE/quiche/msquic lines
2026-12-26 02:39 UTC: claimed; reading diff ba1c2db59..212c61e99 against findings.md; next: re-read changed cells at their commits
2026-12-26 02:39 UTC: claimed. Next: the brief.

## Result

Done 12-26: PR 939 (`claude/controllers-by-code` at `212c61e99`) is ready to merge: claude/controllers-by-code, 212c61e99. This was a blind review, and nothing was merged.
B1, B2 and m1-m8 are closed as the findings asked. Each changed cell was re-read at its commit. The sources were:
- the 0.11.19 crate, checksum matched;
- PR 2481 at `0ebaf7e2`, noq `main` and PR 936, PRs 3101 and 3102 (+401/−95), and the QUICHE, quiche, msquic, s2n-quic, picoquic, ngtcp2 and mvfst commits;
- `stream-shape.md` §Adopted;
- the PR pages, re-read 12-26.
Nothing else changed.
Three wording minors are for the row that gathers minors, with no fix row:
- n1: PR 3102's 0.5 s standing queue is the author's own figure, not "our arithmetic".
- n2: the policer's 20 ms is the RTT.
- n3: the 11-20 run's parameters as the post gives them.
Line docs are within size on the tree merged onto `claude/release-v0`. The gate stopped at its prerequisites (no WASM client here), and CI did not run. The change is docs only.
Findings: `docs/queue/CONTROLLERS-BY-THEIR-CODE-FIX-REVIEW/findings.md`. CONTROLLER-DECISION may now read the page as its evidence.
