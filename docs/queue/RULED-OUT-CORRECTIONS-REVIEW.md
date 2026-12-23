state: started
started: 2026-12-23 04:52 UTC
heartbeat: 2026-12-23 04:54 UTC
by: FNixMMdc
outputs: (none yet)

## Plan

Decided: a blind review of PR 706 (`claude/ruled-out-corrections` at `3abe41d99`) against the RULED-OUT-CORRECTIONS
brief and `docs/queue/RULED-OUT-RECHECK/page.md` §2; not merged. Steps, simplest first: (1) the diff's file list against
`claude/release-v0`'s tip it branched from: docs only, nothing outside the listed entries; (2) each entry (D2, D44, C30,
Q2, C31, C41, D83, D99, Q8, Q11, N43, D51, D52, C69, R143, the default controller) read against its source line in
`RULED-OUT-RECHECK/areas/` and its later decision: is the old claim kept and marked, the date and link right, the link
live; (3) the entries left (D83, Q8, Q11, and the two found but not listed) checked; (4) a search for other stale lines
the same decisions make (e.g. `cubic-restart` as default elsewhere); (5) `scripts/check_links.py` and the line-doc size
on the merged tree. Rules out: changing the branch. Blockers append a fix row and its review; minors on wording only
are named as minors (§Rules of this file). Ends with the fix rows, or no blocker.

## Resume

2026-12-23 04:54 UTC: read PR 706 (3abe41d99) against each entry; check_links 3 unresolved as base; line docs within size; found B1 (C69's clause claims a WebSocket measurement not run) and missed lines (wire.md:157, client Open cache, transport/design.md:183, report-plan getStats); next: write findings, append fix row
2026-12-23 04:52 UTC: claimed. Next: the brief.

## Result
