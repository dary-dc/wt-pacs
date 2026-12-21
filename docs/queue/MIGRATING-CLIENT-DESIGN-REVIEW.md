state: started
started: 2026-12-21 16:55 UTC
heartbeat: 2026-12-21 16:57 UTC
by: 4skYhnb4
outputs: (none yet)

## Plan

Decided by the brief: a blind review, documents only, nothing merged; findings here (B blocker, M major, m minor, n nit).
1. Read `docs/native/design.md` and `docs/native/evidence/migrating-client.md` at the tip of `claude/migrating-client-design`
   (PR 587), the glossary lines it adds, and the evidence each claim links (at the commits it names).
2. For each candidate it weighs (the browser with a fast reconnect; the page in an app over a native QUIC part; a shell over
   the OS's stack; a full native client), argue as its advocate: written below its best? dropped or handicapped without a
   sourced hard constraint? predicted from a number with no theory/derived/measured label?
3. Check each quoted source line verbatim where it is load-bearing for a ranking or an elimination (fetched or at its tag).
4. Check the shape against CLAUDE.md §Docs (design.md sections; Open holds the choice) and §Names (no queue words in docs/).
5. Findings here; blockers append a FIX row and its FIX-REVIEW to the queue file; result with the plain-prose explanation.
Checked by: each finding names the line it is about and the source or rule it rests on.

## Resume

2026-12-21 16:57 UTC: read PR 587 at 86ee4cb6d and the evidence at the commits it names; next: findings into this file, FIX rows, line doc
2026-12-21 16:55 UTC: claimed. Next: the brief.

## Result
