state: started
started: 2026-12-25 01:15 UTC
heartbeat: 2026-12-25 01:21 UTC
by: v1ufexeT
outputs: (none yet)

## Plan

Decides: whether APP-FEATURES-PROBE's work (PR 838, `claude/app-features-by-route` 8886a7380) stands as written or needs fix rows. Not merged (the row's table line).
Checks, §Reviews for a measurement, in order: (1) the protocol (ef73e4623) pushed before the first counted run, by commit times against the runs' start times read with `gh api`; every amendment before the run it governs. (2) The raw rows of 51687240464 and 51690580765 are what the page says, cell by cell against each protocol line; the verdict recomputed from the rows (3 of 3 rounds). (3) Every claim stays inside its fixtures (emulator, simulator, behaviour only; no time or memory concluded). (4) Any arm below its best: the iOS WebTransport refusal by the aioquic stand-in, a probe that tests a name in place of a use, a driver fault read as a feature's absence. (5) For the code (lab/devices/features-probe/, the workflow): nothing outside the brief changed, CI-machine rules (push-only trigger on the row's branch, contents: read, pinned actions, no secret), the simpler form, one mutant of the verdict script.
Ends "ready to merge: branch, commit" or fix rows appended with their reviews; findings in docs/queue/APP-FEATURES-PROBE-REVIEW/findings.md on the ledger.

## Resume

2026-12-25 01:21 UTC: 01:50 checks 1-3 pass (rows = artifacts, verdicts reproduce, protocol before counted runs); found: hashes arm not isolated (--ignore-certificate-errors on Android/desktop, CA trusted on iOS). Running the desktop control locally, base and a wt_server mutant (scratch, not committed). Next: findings.md, fix row
2026-12-25 01:17 UTC: 01:35 rows of 51687240464 and 51690580765 equal to the runs' artifacts; verdict.py reproduces each verdict.md; protocol ef73e4623 pushed 23:18:52 before setup run 23:18:57, amendment before counted run 23:34:54. Next: 5b981bd10's change, Android isolation, --ignore-certificate-errors vs hashes, wt.log
2026-12-25 01:15 UTC: claimed. Next: the brief.

## Result
