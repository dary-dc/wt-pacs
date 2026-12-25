state: started
started: 2026-12-25 23:31 UTC
heartbeat: 2026-12-25 23:35 UTC
by: YQ6KxZiL
outputs: (none yet)

## Plan
Decides: is LINK-CARRIER-OFF-MAIN (claude/link-total-cost 1a4657c71..ef67a53ec, PR 908) right; ends "ready to merge" or fix rows (not merged).
(1) Pre-registration 1a4657c71 before run 51845614987's first counted visit (commit time vs the run's start; rows at 4066f7253).
(2) Sources: the quoted androidx.webkit @AnyThread and Chromium AppWebMessagePort lines checked at their tags.
(3) Code aeadd76c2: Carrier.post only, Handler gone, nothing else changed; simpler form looked for; ordering of posts from one relay thread vs several.
(4) Rows: recompute UI thread (tid = pid) and CrRendererMain apart from the raw samples, independent of apart.py/read.py; numbers against the page.
(5) No message lost or reordered: the contract's app-link clauses, every decode-on visit 896/896 exact, sequence in the rows.
(6) Claims inside the fixtures (one emulator, WebView 162); arms below their best; verdict and plain words.

## Resume

2026-12-25 23:35 UTC: 2026-12-26 00:10 UTC: findings pushed (docs/queue/LINK-CARRIER-OFF-MAIN-REVIEW/findings.md): no blocker, m1-m6; next: ledger.py done
2026-12-25 23:34 UTC: 2026-12-25 23:58 UTC: pre-registration before run (20:45:16 < run 20:45:42), sources checked at tags, UI thread (tid=pid, comm acs.viewershell) and CrRendererMain recomputed independently from both runs' visits, equal to the page; next: docs diffs, §Names, order/close race, findings into docs/queue/LINK-CARRIER-OFF-MAIN-REVIEW/findings.md
2026-12-25 23:31 UTC: claimed. Next: the brief.

## Result
