state: done
started: 2026-12-27 18:45 UTC
heartbeat: 2026-12-27 18:53 UTC
by: nYj6sM6d
outputs: docs/queue/ROUTE-A-DOWNSIDES-REVIEW/findings.md on claude/work-ledger; reviewed claude/route-a-downsides ffd7ff39d, PR 1072, not merged

## Plan

Decided: a blind reading of `docs/app/evidence/route-a-downsides.md` on `claude/route-a-downsides` `ffd7ff39d` (PR 1072); nothing run.
1. Every quote opened at its source (platform pages, WebKit's source at the cited commit) and compared word for word; a quote not found, or a claim the quote does not carry, is a finding.
2. Each derived claim (WebKit's kill threshold, the entitlement's reach) rechecked from the source lines it cites.
3. The repo claims (lab shells' handling, the first version's choices) checked against the files on the branch.
4. One more downside looked for on Android and one on iOS, sourced.
5. Theory, derived and measured labels; nothing outside the brief changed; link check and line-doc size on the merged tree.
Ends "ready to merge: branch, commit" or fix rows (blocker = a wrong or unsourced claim that moves a choice). Findings in `docs/queue/ROUTE-A-DOWNSIDES-REVIEW/findings.md`.

## Resume

2026-12-27 18:49 UTC: 19:12 UTC: quotes hold; lab and Cargo lines hold; found: iOS web content kill is MemoryFootprintMonitor (2 GB a page, 30 s poll), not MemoryPressureHandler (off on Cocoa). Next: findings.md, fix rows
2026-12-27 18:47 UTC: 18:58 UTC: every quote in the page opened (S1-S24 fetched to scratch, WebKit 283b9ea4d raw); all quotes found verbatim except those attributed to linked pages (checked there). Next: WebKit read claims, lab file claims, one more downside per system, findings.md
2026-12-27 18:45 UTC: claimed. Next: the brief.

## Result

Done 12-27: blind review of `docs/app/evidence/route-a-downsides.md` on `claude/route-a-downsides` `ffd7ff39d` (PR 1072); read, not run.
Every quote opened: all 40 verbatim at S1–S24 or WebKit `283b9ea4d`; the four from linked pages as cited there; the repo lines (lab shells, `Cargo.toml:35`, manifests) as stated.
Merged in a scratch tree onto `claude/app-docs-gather`: line doc 12 276 bytes; link check 3 unresolved before and after (none from this change); comment budget passes.
B1 (blocker): §1's iOS limit is the Linux ports' code (`ENABLE(PERIODIC_MEMORY_MONITOR)` is off on Cocoa). On an iPhone WebKit's UI process polls each page every 30 s and ends its process above 2 GB ("the jetsam limit can be 1.5GB (soft), 2GB (hard)", `MemoryFootprintMonitor.cpp:62-73`, *read*); "jetsam ends it first" and "no figure" are wrong, and `resources-by-route.md` §5 with them. The entitlement claim holds, sharpened.
m1 (the loopback's own costs not listed), m2, m3 minor. One more downside each, sourced: Android, Play refuses updates without 16 KB pages from 2027-02-01 and the lab builds pin NDK 27.1 without the flags (alignment of rustc's output not read); iOS, the page's cache gets 15 % of the disk per origin in an app against 60 % in Safari.
Not ready to merge. ROUTE-A-DOWNSIDES-FIX and its review appended: `docs/queue/ROUTE-A-DOWNSIDES-REVIEW/findings.md`. The line doc is left to the fix row (the branch is the author's).
For the owner: the page's reading holds except one number. On an iPhone, WebKit itself ends the page's process when one page passes about 2 GB, whatever extra memory the app is allowed. The page said WebKit's own limit was higher than a phone's memory. That makes the page's room on an iPhone smaller and now known, from WebKit's code but not from Apple's documents. Two more costs belong in the list: Google Play needs our Android library built for 16 KB memory pages from February, and on the iPhone the page's series cache may use a quarter of the disk space it gets in Safari.
