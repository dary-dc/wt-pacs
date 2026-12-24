state: done
started: 2026-12-24 08:54 UTC
heartbeat: 2026-12-24 09:02 UTC
by: 9rNuafvM
outputs: claude/work-ledger, 8b11313f9, findings (PR 812 read, not changed)

## Resume

2026-12-24 08:58 UTC: 09:12 UTC: rows recomputed; client tests pass, 6 mutants redone (5 killed, filter-always survives as said); next: gate --quick --no-browser on 06a6d5dcc, findings
2026-12-24 08:55 UTC: 09:05 UTC: rows recomputed (64, all medians and x reproduced, interleaving and timeline checked); next: client diff, tests, mutants, findings
2026-12-24 08:54 UTC: 08:56 UTC: claimed; reading claude/want-message-trial 35fa2d651..06a6d5dcc against findings B1, M1, m1-m3; next: timeline, rows recomputed, code and mutants, findings
2026-12-24 08:54 UTC: claimed. Next: the brief.

## Result

Done: blind review of `claude/want-message-trial` 35fa2d651..06a6d5dcc (PR 812); findings `docs/queue/WANT-MESSAGE-TRIAL-FIX-REVIEW/findings.md`, gate log beside it.
Holds: the addendum pre-registered at 788041104 (06:27), its r150 window amended at 5eb6b7e7e (06:55:06) after nine calibration and smoke visits of A, C and A+ only (no C+ seen), before the first counted row (06:55:22); 64 rows as the page says (4 arms × 2 links × 2 cells × 4 rounds, interleaved, none VOID); every median, x, range and ratio recomputed from the rows, twice (summary.py and an independent reading).
Verdict recomputed: C+'s x 1.000–1.010 within §7's 1.05 / 1.17 in every cell, so "C lost to its build" follows the brief's rule. B1, M1 and m1–m3 closed.
Code: client only, under `wantOnWire: "lessArriving"`; tests pass; 6 mutants redone, 5 fail as they should, the filter-always mutant survives as the row said.
Minors (doc wording, for the row that gathers minors; no fix row): m1 the corrected verdict says "the first outcome" where the decision table gives the third (client lines over the margin); m2 the plain words say C+ is a seventh slower on r150's scroll, but against today's messages it is a fifth (1.20; a seventh is A+ against A); m3 "ties A+ on every measure" but messages up on RETURN (27 against 20); m4 the amendment stamped 07:55 for a 06:55 commit; m5 the `arriving` set is kept on every session though commented "Lab only", and a reset stream on the default read path leaves its frame in it.
Fixtures and limits: as the page's (50 padded HTJ2K frames at dbts_b1's sizes, relay at 20 Mbit/s 40/150 ms, no loss, headless Chromium in one cloud container, times between interleaved arms only).
Gate: stops at its prerequisites here (no WASM build tool, nothing installed); the diff's steps run by hand pass; one downloader test run of 19 failed one check under load, not reproduced in 18 reruns, not attributed.
Line doc not touched: the output branch is the trial's, not this review's.
Not merged, as the brief says.
In plain words: the re-check was done honestly and its numbers hold; the one-message idea at its best sent each image once. A few sentences on the page overstate it slightly, most usefully that on the slower link's scroll it was a fifth slower than what ships today, not a seventh.
