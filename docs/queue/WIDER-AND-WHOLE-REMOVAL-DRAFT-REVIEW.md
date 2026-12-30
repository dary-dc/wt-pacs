state: done
started: 2026-12-30 21:56 UTC
heartbeat: 2026-12-30 22:07 UTC
by: j2ZU1yzD
outputs: docs/queue/WIDER-AND-WHOLE-REMOVAL-DRAFT-REVIEW/findings.md (ledger); PR 1102 at 88cd87ac9 reviewed, not merged; no fix row

## Plan

Blind (§Reviews of `docs/queue-measure-2026-12-22.md`): this session (j2ZU1yzD) wrote none of PR 1102 nor the page (by YKDaCQCV). Decided: not merged, never marked ready; ends "holds" or fix rows.
(1) Removal complete: grep the branch for every removed name (settings, keep part, cachedAhead, want decode count, goodput timing) to its last use; anything left that only served them is a finding.
(2) Nothing else changed: the diff's files against the brief's list; *nearby*, *on demand*, the device's cache untouched in behaviour; the tests left that cover them named.
(3) Claims rerun: client unit tests, `crafted.mjs`, server `reports` tests, comment budget, links on the branch; CI's run 52843922110 read.
(4) Mutants: two of the tests said to cover what stays, broken on purpose, seen to fail.
(5) The count recomputed from `git diff --numstat` by area; (3) and (4) of the brief checked against `claude/ordered-list` and WIDER-AND-WHOLE-WORTH.
(6) Simpler form looked for. Findings in `docs/queue/WIDER-AND-WHOLE-REMOVAL-DRAFT-REVIEW/findings.md`.

## Resume

2026-12-30 22:00 UTC: 22:10 UTC: plan pushed (ledger ea191a9055); on br 88cd87ac9: 30 client unit tests, server reports (12), comment budget pass; leftovers grepped (stale names in docs/client/design.md:160, adr/stream-shape.md:335). Next: mutants, count recompute, findings.md
2026-12-30 21:56 UTC: claimed. Next: the brief.

## Result

Holds, 12-30: PR 1102 (`claude/wider-and-whole-removal` `88cd87ac9`, draft, not merged) and the page reviewed blind. No blocker; findings in `docs/queue/WIDER-AND-WHOLE-REMOVAL-DRAFT-REVIEW/findings.md`.
Removal complete (read): no removed name is left in client/, server/src, common/ or the lab tools on today's tree. The server has no keep code. The unchanged lab harnesses are pinned to earlier trees.
Rerun on `88cd87ac9`: the gate's 30 client unit test files, the server's `reports` tests (12) and the comment budget all pass. CI run 52843922110 is green (gate product, lab and native; deploy). Not rerun here: the browser steps.
Five mutants on what stays were all caught. One, the controller's on-demand slice, is caught only by a 300 s hang (m4, predates the branch).
The count, recounted from numstat, matches §2: client −151/+50, tests −268/+32 (with reports.rs), page checks −11/+9, lab −37/+18, docs ±26. §3 was spot-checked and §4's figures match WIDER-AND-WHOLE-WORTH.
m1: test K8, a cached mid-group frame that fails its decode and is decoded again from its keyframe, was removed. That path stays under *nearby* and is now untested.
m2: `docs/client/design.md:160` and `docs/adr/stream-shape.md:335` still name `#keepAhead` and `serveKeep`.
m3: `toCache` has one caller left (a nit).
No fix row: the draft is never merged. A removal built to merge takes m1 and m2.
For the owner: the draft removes exactly what it says, and *nearby* and *on demand* behave as before. The decision stays yours, on PR 1102.
