state: started
started: 2026-12-23 08:02 UTC
heartbeat: 2026-12-23 08:05 UTC
by: 8aKCqB94
outputs: (none yet)

## Plan

Decides: whether PR 723 (claude/tcp-controllers 21063ded1) can be merged as measured, or needs fix rows.
Blind (§Reviews, measurement): (1) the page's predictions and rule pushed before the first counted run (commit order vs the
counted run's start); (2) the rows are what the page says (arms, cells, rounds, Williams order, VOID rule); (3) §10's numbers
recomputed from the committed rows by a script of my own, not summary.py; (4) each claim inside its fixtures (runner, emulated
links; controllers vs transport only from crossed arms); (5) any arm below its best (WS socket setup, quinn arms' config).
Code: summary.py's tests rerun, one mutant; nothing outside the brief changed (diff vs its bases). Simplest first: read, recompute,
then rerun. Ends "ready to merge: branch, commit" or fix rows appended with their reviews; not merged.

## Resume

2026-12-23 08:05 UTC: §10 medians, ratios and summary.md recomputed from rows/counted (match); checks.test 28/28, mutant fails; summary_test mutated. Found: §10 outcome/§11/design.md T6 say WT 1-7% ahead under same family, rows show WS-cubic ahead 7% (police, better) and 16-19% (b1-40). Next: scratch merge gate steps, write findings
2026-12-23 08:03 UTC: page ad45c52f5 (04:51) before pilot 0a1d13e03 and counted run 51258674562 at 1b10625d1 (05:42); predictions unchanged since. Next: recompute §10 from rows/counted with own script
2026-12-23 08:02 UTC: claimed. Next: the brief.

## Result
