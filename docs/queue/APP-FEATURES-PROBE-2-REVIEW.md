state: done
started: 2026-12-25 02:27 UTC
heartbeat: 2026-12-25 02:32 UTC
by: XzX3ATzJ
outputs: claude/app-features-by-route, a35fbc49b, PR 838; findings docs/queue/APP-FEATURES-PROBE-2-REVIEW/findings.md

## Plan

Blind review (§Reviews) of APP-FEATURES-PROBE-2 at claude/app-features-by-route 80ced4531 (PR 838), reading only; no rerun on CI unless a cell cannot be checked from its committed rows.
1. Pins: each WebKit, aioquic, wtransport and IETF-draft quote in probe.md §Protocol 2 / §Results re-fetched at its named tag or commit and compared verbatim.
2. Pre-registration: protocol commits (ebe144246, df867b9a9 and amendments) precede the counted runs' commits (1ac5d469f, 7c4304892) and the runs' start times; each amendment dated before its run.
3. Cells: each result cell against its protocol line and the raw rows committed under probe/<run>/ (counts 3 of 3, 32 frames, errors), recomputed by script.
4. Server named in every iOS row (aioquic stand-in vs series-server, its flags).
5. Code: the probe's changes (wt_server.py, features.js, ios-webtransport.sh, workflow) inside the brief; workflow rules (permissions, pins, trigger); comment budget.
6. Findings to docs/queue/APP-FEATURES-PROBE-2-REVIEW/findings.md; blockers append a fix row and its review; ends "ready to merge" or the fix rows.

## Resume

2026-12-25 02:31 UTC: 02:55 all cells recomputed (agree), pins re-read (WebKit 7624.2.5.10.5/7624.5.3.10.4, drafts 07/14/15, aioquic 1.2.0, wtransport 0.7.2: verbatim), order and pre-registration ok. Found B1 (by-hashes claim with CA trusted; brief's m1 not run), m1, m2, n1, n2. Next: findings.md, fix rows, line doc, done
2026-12-25 02:28 UTC: 02:40 plan pushed; read probe.md Protocols 2-3, Results; pre-registration order checked against run times (ok; amendment text stamped 01:45, committed 01:35). Next: rows recomputed, quotes at pins, code/workflow, findings.md
2026-12-25 02:27 UTC: claimed. Next: the brief.

## Result

Blind review of APP-FEATURES-PROBE-2 (claude/app-features-by-route 80ced4531, PR 838): no blocker.
Pre-registration before each counted run (commit vs run times); every cell of runs 51702958574 and 51706396155 recomputed from the raw rows, 3 of 3; seeded order regenerated; the servers' logs agree with every count quoted; each iOS row names its server.
Quotes re-read verbatim at their pins: WebKit-7624.2.5.10.5 and 7624.5.3.10.4 (no .10.4 tag published), drafts -07/-14/-15, aioquic 1.2.0, wtransport 0.7.2.
Minors for the gathering row (docs/queue/APP-FEATURES-PROBE-2-REVIEW/findings.md): m1 "by hashes" ran with the CA trusted, the no-CA arm not run; WebKit's source (127-128) says hashes alone decide, so it stands as *source*; m2 P2/P3 not judged against their lines (two identifiers sent); m3 the Lockdown fall-through quote is from another setter, APIWebsitePolicies.cpp 85 is the source; n1 an amendment's stamp; n2 a derived claim unlabelled.
Fixtures: the row's own (macos-26 runner, iOS 26.5 simulator, behaviour only); this review read, ran no CI job. CI's gate does not run on a PR into claude/app-options.
Ready to merge: claude/app-features-by-route, a35fbc49b (80ced4531 plus the line doc).
For the owner: the work holds up; recounted from the raw records the numbers match, the tests were written before they ran, the sources say what is quoted. An iPhone app's built-in browser uses our fast connection with our real server once the app's address is accepted, and Lockdown Mode switches off what the viewer needs. Five wording points go to the final tidy-up; none changes an answer.
