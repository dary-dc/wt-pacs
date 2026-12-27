state: started
started: 2026-12-27 18:45 UTC
heartbeat: 2026-12-27 18:49 UTC
by: nYj6sM6d
outputs: (none yet)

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
