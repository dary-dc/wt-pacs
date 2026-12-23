state: done
started: 2026-12-23 04:40 UTC
heartbeat: 2026-12-23 04:45 UTC
by: x2UhhPkK
outputs: claude/ruled-out-corrections, 3abe41d99, PR 706

## Resume

2026-12-23 04:43 UTC: pushed 5 commits on claude/ruled-out-corrections; next: check_links, line doc, line-doc size check, draft PR
2026-12-23 04:42 UTC: pushed av1/codecs and client commits; next: D51 D52 (decode/README), D83 (ingest/link), D99, Q2 Q8 (lines/codecs), Q11, N43 (native/design)
2026-12-23 04:40 UTC: claimed; branch claude/ruled-out-corrections from release-v0 d38be878b; next: correct each entry's source line in place, one commit per document
2026-12-23 04:40 UTC: claimed. Next: the brief.

## Result

Done: draft PR 706, `claude/ruled-out-corrections` at `3abe41d99` into `claude/release-v0`, docs only, six commits.
Corrected in place (old claim kept, a dated *Corrected 2026-12-23* and the later decision's link beside it): D2, D44, C30,
Q2, C31, C41, C69, R143 (ARCHITECTURE.md, adr/client-window-depth.md, and a new client *Open* item: whether a stall reads
the stack's RTT), D51 (row 8 only), D52, D99, N43, and the added default-controller line (client design §Decided:
`bbr` since 12-11, checked against the server's own test).
Left, each said in the PR body: D83 (already corrected 2026-10-28 in link.md); Q8, Q11 (their stale lines are in the
ledger's dated queue files; the current decode docs already carry the reopened state); CLIENTS.md:72 (names only
`congestionControl`); htj2k-progressive-delivery.md:10 and D12's row (still hold).
Found but not listed, left for the review: design/wire.md:157 also names `cubic-restart` the default; the client
design's Open "Where the cache keeps frames" still calls coded bytes excluded by the 10-10 rule.
Checked: check_links.py 3 unresolved, the same 3 as on the base; line-doc sizes within 12 288 B on the merged tree.
The gate was not run: no code changed.
In plain words: fifteen places in the docs still said an idea was ruled out after a later decision had brought it back.
Each now says so where it stands, with the date and a link to that decision. Nothing about the product changed.
