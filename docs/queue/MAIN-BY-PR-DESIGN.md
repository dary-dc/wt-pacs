state: done
started: 2026-12-21 00:43 UTC
heartbeat: 2026-12-21 00:48 UTC
by: zRitGkfZ
outputs: claude/main-by-pr-design f97866294, PR 578

## Resume

2026-12-21 00:47 UTC: f97866294 pushed (docs/deploy/design.md, evidence/main-by-pr.md, docs/lines/release.md); next: draft PR into claude/release-v0, then ledger.py done
2026-12-21 00:46 UTC: Sources fetched (docs.github.com article bodies, 12-21), ruleset read (main: deletion, non_fast_forward, update; admin bypass always); writing docs/deploy/evidence/main-by-pr.md and docs/deploy/design.md on claude/main-by-pr-design
2026-12-21 00:44 UTC: Claimed; reading image.yml, deploy.sh, deploy/README.md; next: fetch GitHub docs, write docs/deploy/evidence/main-by-pr.md on claude/main-by-pr-design from claude/release-v0
2026-12-21 00:43 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: a design, nothing built, `docs/deploy/evidence/main-by-pr.md` and `docs/deploy/design.md` on `claude/main-by-pr-design` f97866294, draft PR 578 into `claude/release-v0`, not merged.
Sourced (GitHub docs, fetched 12-21, verbatim): merge commit is `--no-ff`; squash makes one new commit; rebase and merge "Always ... creates new commit SHAs", even on an ancestor; merge queues need an organization (this repo's owner is a User).
Read (API, 12-21): ruleset `main` holds deletion, non_fast_forward and update (Restrict updates) with admin bypass "always", so every move of `main`, a PR merge too, is a bypass today.
Shown (throwaway repo): with `main` an ancestor, merge and squash leave `main`'s tree equal to the release tip's.
Measured (30 runs each): image.yml median 5.7 min (4.8-6.7), gate.yml 18.3 min.
Options: (a) build on main (+~6 min, rebuilt bytes; apt openssl unpinned, Containerfile:51); (b) copy the release's images to main's commit when trees match (recommended); (c) deploy.sh looks up by tree; (d) fast-forward kept, ruled out by the goal; (e) merge queue, ruled out.
Plain words: the merge button always makes a new commit, which has no images, so the deploy refuses it. That new commit holds the release's exact files whenever main had nothing of its own, so a seconds-long job can give the tested images main's commit as a second name. Every option needs the ruleset changed to "require a pull request" (0 approvals: you cannot approve your own PR).
Limits: docs as served 12-21; ruleset effects in §4 are theory until a probe on a throwaway branch; full gate not run (docs only, links checked).
Owner: choose (b) alone or (b) with (a) as fallback (decides: how often main takes its own changes), and approve the ruleset change.
