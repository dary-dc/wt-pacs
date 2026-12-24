state: done
started: 2026-12-24 00:36 UTC
heartbeat: 2026-12-24 00:40 UTC
by: KQj6fTc2
outputs: docs/queue/REPORTS-IN-SERVER-DESIGN-REVIEW/findings.md; fix rows REPORTS-IN-SERVER-DESIGN-FIX(-REVIEW); reviewed claude/reports-in-server 6654ffa76, PR 783

## Plan
Blind review (§Reviews) of PR 783, `claude/reports-in-server` 6654ffa76: ADR telemetry-in-production §10 and the sketch lab/reports-in-server.
1. Each of the brief's asks answered in §10 (five options in one frame, the seven columns; each (1) sub-question; nginx/entrypoint counted; the switch; later data; a yes/no).
2. Sources: quotes checked against Beacon, Fetch, HTML, WebTransport, CSP text as fetched; mislabelled theory/measured named.
3. Counts recomputed from the tree (nginx/entrypoint/tests lines; today's handshake 29 vs 19); the sketch rebuilt and rerun, a mutant redone.
4. Each option at its best: is any (esp. 3, 5) argued below its best; the simpler form looked for.
5. Nothing outside the brief changed; line-doc size step on the merged scratch tree.
Ends "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-24 00:38 UTC: 00:55 sources checked verbatim (Beacon, Fetch §2.4, HTML unloading: all match); counts read (visit-report.conf 20, tests 25+39, template 18 not 17); finding B1 drafted: option (3) not at its best (the host-mode hop priced as absent, README H2/H3); next: rebuild and rerun the sketch in /tmp/claude-0/rs/lab/reports-in-server, a mutant
2026-12-24 00:36 UTC: claimed. Next: the brief.

## Result

Done: two blockers, fix rows appended; not ready to merge. Findings: `docs/queue/REPORTS-IN-SERVER-DESIGN-REVIEW/findings.md`, on PR 783 `claude/reports-in-server` `6654ffa76`.
Holding: every brief item placed; the Beacon, Fetch and HTML quotes fetched again and verbatim, so (2)'s refusal stands; the sketch rebuilt and rerun (Node 22, loopback, plain TCP, behaviour only): every row reproduced, a mutant (automated kept) caught; the counts of nginx's receiver and tests, the limits, admission and the origin rule read and true; line docs and comment budget pass on the merged tree; no CI ran (not a `claude/release-*` branch).
B1: option (3) judged below its best: the host-mode hop is called absent, but UDP-PORT-REACH's H2/H3 (web on the host network, or a bridge rule) already design it, and with it the 443-only reader's report still arrives, the very loss §10.6 asks the owner to accept.
B2: "19 lines against 29" compares a sketch without the origin check, the message-size config and the deadline against code with them; like for like about equal (derived). "One parser, hyper" holds.
Minors m1-m3 (a count of 17 for 18, the report's path, `from` at schema 4) for the gathering row.
Appended: REPORTS-IN-SERVER-DESIGN-FIX and its review, not before 12-24 00:40. The line doc moves with the fix (this review owns no branch).
In plain words: the design is sound in its sources and its sketch works, but it asks you to accept losing reports from readers whose network passes only port 443 without saying that the hop already sketched for the WebSocket on 443 would keep them. The fix row puts that choice in the frame so your yes or no is between the two real options.
