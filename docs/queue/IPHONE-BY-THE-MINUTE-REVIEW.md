state: done
started: 2026-12-25 14:08 UTC
heartbeat: 2026-12-25 14:12 UTC
by: NpYQWiDh
outputs: docs/queue/IPHONE-BY-THE-MINUTE-REVIEW/findings.md (claude/work-ledger 216e40286); reviewed claude/iphone-by-the-minute 44fec3bc3, PR 881, not merged; line doc 74823dbe1; fix row IPHONE-BY-THE-MINUTE-FIX

## Resume

2026-12-25 14:08 UTC: 2026-12-25 14:08 UTC: claimed; reading PR 881 at 44fec3bc3. Next: reopen every met/price URL (curl raw, grep the quotes), check decision.md §Owed 3, write the review
2026-12-25 14:08 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25: blind review of `claude/iphone-by-the-minute` 44fec3bc3 (PR 881), findings in docs/queue/IPHONE-BY-THE-MINUTE-REVIEW/findings.md.
Sources reopened (measured): 79 of 79 quoted phrases on 54 pages are there today (curl raw HTML; Apple's docs via their JSON; Kobiton and the forum by a summarising fetch).
Prices drift a little: Back Market's iPhone 11 now $170 (was $173); TestMu's $49 is month-to-month, $39 billed annually.
Blockers: B1 the page says Shell.swift has no webViewWebContentProcessDidTerminate; it has (line 213), writing to the app's own JSON, not the device log,
so the "device log every service returns" path for N5/N6 is not what the code does. B2 the verdict says AWS "meets all but N4" while its table has N1 not found,
N5/N8 partly, UDP not found: the page's own not-found rule broken. B3 "a return after 30 s away" (decision.md §Owed 3) has no need row.
Minors M1–M5 (prices, the Mac's macOS for Xcode 26/27, AWS's 150-min automated cap, the let way's runner not yet existing).
What the cheapest way (a borrowed iPhone and a Mac) cannot answer (theory): a true peak (Instruments samples; a jetsam report only at a kill), any other
phone's limit, Safari's control driven by script, iOS 27 on an older Mac, a figure beyond one sitting.
Appended IPHONE-BY-THE-MINUTE-FIX and its review. Not merged. Line doc updated (74823dbe1). No gate run: docs only on the ledger and one line-doc line.
Plain words: every quote the page rests on is true, but it misreads our app's crash note, calls AWS better than its own table shows, and forgets the 30-second return; a short fix corrects the page.
