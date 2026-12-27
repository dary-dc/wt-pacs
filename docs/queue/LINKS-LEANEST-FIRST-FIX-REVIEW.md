state: done
started: 2026-12-27 15:52 UTC
heartbeat: 2026-12-27 15:55 UTC
by: k6Y8mWyR
outputs: findings docs/queue/LINKS-LEANEST-FIRST-FIX-REVIEW/findings.md; reviewed claude/links-leanest-first acd58ce3c6, PR 1067; fix rows appended

## Plan

Blind review of `claude/links-leanest-first` 390b08a33c..acd58ce3c6 (PR 1067) against findings B1, m1 and the fix brief. Text only, nothing run.
1. Diff 390b08a33c..acd58ce3c6: only the sentences the brief names change (page-kept-whole §In plain words, §The decision's *Answer*; features-by-route l. 272, routes-without-a-link l. 94; docs/lines/app.md).
2. B1: the old words quoted, the socket given as fallback, the recommendation the row's not the owner's; each figure traced to §1's table.
3. *Done when*: grep page-kept-whole outside §2-§7 for the socket as leanest or the design.
4. m1: WebView 159 against §1's table.
5. Scratch merge onto claude/app-docs-gather: check_links.py, line-doc sizes (app.md under 12 288), comment budget.
Ends "ready to merge: branch, commit" or fix rows; not merged.

## Resume

2026-12-27 15:54 UTC: findings pushed (B1 plain words' §8 paragraph and closing still the socket as iPhone design; B2 socket's peak-memory and renderer lead understated); next: append FIX-2 and its review to the queue file, then done
2026-12-27 15:52 UTC: claimed. Next: the brief.

## Result

Done 2026-12-27, blind, text only, nothing run: `claude/links-leanest-first` `390b08a33c..acd58ce3c6` (PR 1067), not merged; two blockers.
* Closed: the prior B1's *Answer* (counts said to be the loopback's, §1's pieces named) and its two plain-words paragraphs (old words quoted, recommendation the page's); m1 (WebView 159 and 162, not 133). Every new figure is a cell of §1's table (0.367, 0.771 × `wt`; 0.45, 0.79 × `ws`; the port between).
* B1: §In plain words' "app away and back" paragraph still says the iPhone app must reopen its inside socket (about 30 lines), against the new recommendation; "Nothing here ran on a real phone" stands beside the S23 sitting.
* B2: "the socket is the leaner only on the screen thread and, decoding on, peak memory" (also §1 l. 89–90 and 115): §1's table has `ws` lower in peak memory decode off too (254.5 against 266.25 MiB) and on the renderer's main thread decode off (0.569 against 0.648).
* m1: the plain words omit that `wt` stalled in 3 of 4 visits.
* Scratch merge onto `90916d34fe`: clean; links 3 unresolved as the base; `docs/lines/app.md` 12 277 bytes; CI did not run.
* Appended LINKS-LEANEST-FIRST-FIX-2 and its review. Findings: `docs/queue/LINKS-LEANEST-FIRST-FIX-REVIEW/findings.md`.
In plain words: the fix put the right recommendation in, but one paragraph further down still tells you the iPhone app reopens a socket it no longer has, and the page undersells where the socket does better on memory; a short text fix is queued.
