state: started
started: 2026-12-24 16:03 UTC
heartbeat: 2026-12-24 16:04 UTC
by: fRiaEBEh
outputs: (none yet)

## Plan

Decided: a blind review of PR 821 (`claude/reconnect-cases` a10c465ab) against RECONNECT-CASES-HOW-OFTEN's brief and §Reviews; not merged.
1. The page against the brief: one table, a line per case (pause, app away on two Android and two iOS versions, restart planned/crash,
   address family, UDP blocked); each rate a quoted range with population and date; the wait with and without held frames; the cheaper
   remedy (keep-alive first, battery and data); ranking by seconds lost an hour; what the first native version serves; what stays unknown.
2. Quotes: each source fetched and the quoted words found verbatim; derived numbers recomputed from them (rates, seconds an hour, keep-alive cost).
3. Claims stay inside their fixtures (reading-room radiologists are not phone readers; 2016 UDP data); theory/derived/measured labelled.
4. Code: `lab/visit-report/pauses.py` test rerun, the mutants redone; the simpler form looked for; nothing outside the brief changed (diff stat).
5. CI's gate run read; the merged-tree line-doc size step.
Ends "ready to merge: branch, commit" or fix rows with their reviews appended to the queue file.

## Resume

2026-12-24 16:04 UTC: 16:10 plan pushed (994bd50e8); page read. Next: sources fetched into scratch, quotes checked, numbers recomputed, pauses.py tests and mutants, CI run read.
2026-12-24 16:03 UTC: claimed. Next: the brief.

## Result
