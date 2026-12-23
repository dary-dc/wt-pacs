state: done
started: 2026-12-23 08:02 UTC
heartbeat: 2026-12-23 08:07 UTC
by: 8aKCqB94
outputs: claude/work-ledger 19ccb3fa2 (docs/queue/TCP-CONTROLLERS-REVIEW/findings.md); reviewed claude/tcp-controllers 21063ded1, PR 723, not merged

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

Not ready to merge: one blocker. PR 723 (claude/tcp-controllers 21063ded1), read blind: the page (§1–§9 at ad45c52f5) was pushed before the pilot and the counted run (51258674562 at 1b10625d1); §1–§6 did not change after that. The 1 440 rows are what the page says: 144 cells of 10 rounds, none VOID, every controller read back per socket. Every median and ratio in §10 was recomputed from the rows with my own script and matches. summary.py reproduces summary.md byte for byte. Both new tests fail under their mutants. Nothing outside the brief changed. The scratch merge onto claude/fast-link-run has no conflict and its line docs are within size.
B1: §10's outcome, §11 (the owner's text) and design.md T6 say WebTransport filled 1–7 % ahead of the WebSocket under the same controller family. Under CUBIC the rows show the opposite: WS-cubic took 0.93× WT-cubic's time on the policer (a confirmed `better`) and 0.81–0.84× on bursty loss (a tie by the A/A rule). §1's verdict stands: the controller, not the transport.
Minors m1–m3 (bytes owed 34.3 MB not 36.4; the resent share 120 % not 113 %; two rounding points) are in docs/queue/TCP-CONTROLLERS-REVIEW/findings.md.
Action: TCP-CONTROLLERS-PAGE-FIX and its review appended (19ccb3fa2). The line doc is left to that fix row: this review pushed nothing to the branch it reviews.
Fixtures: GitHub ubuntu-24.04 runners, 4 cores, the relay's TUN plane, 20–50 Mbit/s, one reader, 2 MB HTJ2K frames. A runner's times are compared only between interleaved arms.
For the owner, in plain words: the measurement was done right, and its main answer holds: the congestion controller sets how fast a series fills on a lossy link, not QUIC against TCP. One sentence you would read is wrong. "QUIC finished 1–7 % ahead" is true under BBR only. Under CUBIC the WebSocket was as fast or faster. A small fix row corrects the text.
