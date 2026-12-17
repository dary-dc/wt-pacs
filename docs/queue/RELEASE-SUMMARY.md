state: started
started: 2026-12-17 00:34 UTC
heartbeat: 2026-12-17 00:37 UTC
by: zezu592P
outputs: claude/release-summary c1ed5df17, draft PR 562; docs/queue/RELEASE-SUMMARY/pr-509-body.md

## Plan

*Decided by the brief:* `docs/lines/release.md` §V0 and PR 509's body made true of `claude/release-v0`'s tip
(`b5c093c3f`), the body's text in this file. *Options, simplest first:* (1) rewrite §V0 in place from the tip's
own documents (each claim traced to the file and commit that carries it), and draft the body from the rewritten
§V0; (2) regenerate from the merge log alone, ruled out: merge subjects are not sources and miss what was dropped.
*Rules out:* any host fact, any private name; new measurement (only what `docs/` already holds, labelled).
*Check:* every number traced to its source on the tip; every pointer resolves (the link check); `git diff
origin/main..tip --stat` matches "what the branch carries"; the gate on the branch; CI read after the push.

## PR 509 body

The text, byte for byte, is `docs/queue/RELEASE-SUMMARY/pr-509-body.md` beside this file (its own `##` headings would
split this file's sections). RELEASE-SUMMARY-REVIEW writes it to PR 509 with no blocker, e.g.
`gh api -X PATCH repos/dary-dc/wt-pacs/pulls/509 -F body=@docs/queue/RELEASE-SUMMARY/pr-509-body.md`.

## Resume

2026-12-17 00:37 UTC: 01:10 draft PR 562 (claude/release-summary c1ed5df17 into claude/release-v0); PR 509 body in docs/queue/RELEASE-SUMMARY/pr-509-body.md; next: done
2026-12-17 00:36 UTC: 01:00 §V0 rewritten, claude/release-summary c1ed5df17 pushed; next: PR 509 body draft into this file, draft PR into claude/release-v0
2026-12-17 00:34 UTC: 00:45 plan pushed; branch claude/release-summary from b5c093c3f (local); gathering facts for §V0 and PR 509 body
2026-12-17 00:34 UTC: claimed. Next: the brief.

## Result
