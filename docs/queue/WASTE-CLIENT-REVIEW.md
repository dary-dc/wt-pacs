state: done
started: 2026-12-22 15:56 UTC
heartbeat: 2026-12-22 15:59 UTC
by: sc7iQreC
outputs: docs/queue/WASTE-CLIENT-REVIEW/findings.md at 4100c9adf; briefs of KEPT-PASS-ON-NEED and STALL-FROM-OLDEST-ASK noted; no PR

## Plan

Decided: a blind review of WASTE-CLIENT (§Reviews, measurement): the page pushed before the first counted run; the rows
are what the page says; the table recomputes from the rows; every claim stays inside the fixtures; no arm below its
best; the three appended fix rows' plans sound against the code they name. Not merged (the row says so).
Options, simplest first: (1) read git history, rerun `table.py` on the committed rows, read the named functions;
(2) rerun the harness for one round where (1) leaves a count in doubt; (3) a mutant of the probe only if a count
looks impossible. Ruled out: a phone, the lab host, timing.
Checked: findings file `docs/queue/WASTE-CLIENT-REVIEW/findings.md`, each finding with its evidence (commit, line,
command); ends "ready to merge" or blockers with fix rows appended to the queue file.

## Resume

2026-12-22 15:58 UTC: 16:15 UTC: history, table.py recompute and code read done (claude/waste-client 0acec6f46); next: findings.md, M1/M2 notes on KEPT-PASS-ON-NEED and STALL-FROM-OLDEST-ASK briefs, done
2026-12-22 15:56 UTC: claimed. Next: the brief.

## Result

Blind review of WASTE-CLIENT (§Reviews, a measurement): no blocker. Findings: `docs/queue/WASTE-CLIENT-REVIEW/findings.md`.
Page `4d3275440` pushed 15:38:57 UTC, before the counted run (15:41, harness `94178ce35`); later page edits changed clock times and a harness note only, no prediction or bar.
`table.py` on rows `8a5abc31b` (10 rows, 5 rounds × cold/reopen) reproduces every figure; the functions named (`controller.js` `#arrived`, `downloader.js` `serveKept`, `cache.js` `store`) do what the page says.
M1: KEPT-PASS-ON-NEED's option (a) would also skip the only re-rank of the decode queue by a new want (theory, from the code); note added to its brief.
M2: the R11 wake-up after the fill was left to STALL-FROM-OLDEST-ASK, which does not cover it; note added to that brief.
m1 R4's floor model (the open asks by `start`, not a want); m2 `store`'s own CPU ≈ a quarter of the downloader's busy samples cold, unquoted; m3 R9's share is inclusive (self 4.6–12 %); m4 R13 writes inferred from the listing; m5 the page's head names the earlier harness commit.
Fixtures: the page's (600 synthetic 512² CT frames, loopback, 4-core container, headless Chromium); not rerun here.
Not merged (the row says so; WASTE-CLIENT has no PR). No line doc changed: this row has no output branch.
Plain words: the count of the client's waste is right and honest. Two of the follow-up jobs needed one more sentence each so they do not break the decode order after a jump, and so the one needless wake-up after loading actually gets fixed.
