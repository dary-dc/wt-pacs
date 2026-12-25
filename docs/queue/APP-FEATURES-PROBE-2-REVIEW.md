state: started
started: 2026-12-25 02:27 UTC
heartbeat: 2026-12-25 02:31 UTC
by: XzX3ATzJ
outputs: (none yet)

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
