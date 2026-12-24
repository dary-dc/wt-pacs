state: done
started: 2026-12-24 16:03 UTC
heartbeat: 2026-12-24 16:07 UTC
by: fRiaEBEh
outputs: docs/queue/RECONNECT-CASES-HOW-OFTEN-REVIEW/findings.md on claude/work-ledger fdc671c0f; PR 821 not merged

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

Done: blind review of PR 821 (`claude/reconnect-cases` `a10c465ab`); one blocker, not merged; findings in `docs/queue/RECONNECT-CASES-HOW-OFTEN-REVIEW/findings.md`.
* Every quote found verbatim in sources fetched 12-24; the PDFs' and RFC's hashes match the page's; every derived number recomputed and holding but B1.
* B1: [Y24] gives medians for three of four interruption kinds (179 of 225), not "every kind's", so pauses past 30 s are 2.1–5.2 an hour (*derived*), not 2.6–5.2; also in `docs/native/design.md` Open 2. Seconds lost an hour (0–1.6) and the ranking unchanged.
* m1 a phone's screen lock moves much of the "in front" pause into the absence case (no keep-alive serves it); m2 two test gaps (the per-hour rate; reports after the fill all carry `fillMs`); m3 rank 1 mixes clients (incl. small MTU) with networks; m4 iOS 18/26 not read.
* Code: `pauses_test.py` passes; 12 mutants redone, 8 killed, 4 survive (one named by the page, one equivalent, m2's two). CI run 51616927419 green at `a10c465ab`; line docs within size; links' 3 unresolved are release-v0's own.
* Fix row RECONNECT-CASES-HOW-OFTEN-FIX and its review appended to `docs/queue-measure-2026-12-22.md`.
Plain words: the page's answer stands (pauses are common but cost a reader at most a second or two an hour; the real gap is a second route for networks that block the product's traffic), but its lower count of long pauses leaned on a sentence the study does not say; corrected, it is about two to five an hour instead of two and a half to five.
