state: started
started: 2026-12-23 16:40 UTC
heartbeat: 2026-12-23 16:41 UTC
by: D4roNEhC
outputs: (none yet)

## Plan

Decided: whether `docs/client/evidence/one-downloader-design.md` (claude/one-downloader-design 91acf7e21, PR 761) answers
the brief of ONE-DOWNLOADER-DESIGN and is right; nothing built or run. In order:
1. Each "why" claim checked against the code at d9e6158a4 by the file and line it cites.
2. Each candidate's count (lines, files, message kinds, state, workers, sessions, decoders, tests) recounted from the code;
   added lines labelled estimate; a candidate that adds more than it removes says so first.
3. Bytes (x sent for each byte needed), J1's wait band and the disk figure rederived from their stated inputs.
4. The simpler form looked for: a candidate the page missed or dismissed without a reason.
5. The migration steps: the release works after each.
6. Nothing outside the brief changed (diff against the base); link check and line-doc size on a scratch merge.
Ends "ready to merge: branch, commit", or blockers with their fix row and its review appended to the queue file.

## Resume

2026-12-23 16:41 UTC: Reading page 91acf7e21 against code at d9e6158a4 (plan pushed 448e5b13f). Next: check cited lines, recount, findings in docs/queue/ONE-DOWNLOADER-DESIGN-REVIEW/findings.md.
2026-12-23 16:40 UTC: claimed. Next: the brief.

## Result
