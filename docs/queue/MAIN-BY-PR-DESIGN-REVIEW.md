state: done
started: 2026-12-21 00:49 UTC
heartbeat: 2026-12-21 00:53 UTC
by: 72qxch62
outputs: docs/queue/MAIN-BY-PR-DESIGN-REVIEW/findings.md on claude/work-ledger; PR 578 reviewed, not merged; fix rows appended (5260ba7ad)

## Plan

*Decided:* a blind review of PR 578 (`claude/main-by-pr-design` f97866294), not merged: the owner reads the design first.
*Read against:* MAIN-BY-PR-DESIGN's brief (sourced merge methods, rebase ids, fast-forward under rules; options a-d and others,
each with its changes to `image.yml`, `deploy.sh`, `deploy/README.md` and the rule, CI time, the owner's steps, `main` ahead;
a recommendation and what decides it), CLAUDE.md §Docs, §Names, public repo.
*Checks, simplest first:* (1) every GitHub quote re-fetched from docs.github.com and compared verbatim, dates present;
(2) each claim about `image.yml`, `deploy.sh`, `deploy/README.md`, `Containerfile` checked at the branch with its path;
(3) the options' costs re-derived (CI times from the Actions API, the extra wait, registry copy cost); (4) the ruleset
claims re-read from the API; (5) no host, private name or queue-row name in `docs/`; links resolve.
*Output:* findings (B blocker, M major, m minor) in `docs/queue/MAIN-BY-PR-DESIGN-REVIEW/findings.md`; a blocker appends a
fix row and its review per the fix loop.

## Resume

2026-12-21 00:52 UTC: Checked: quotes verbatim, ruleset/repo/deploy.sh claims true, CI times reproduce, trees equal shown. Found: B1 squash conflicts on 2nd release (shown), M1 'tested bytes' overstated, M2 PR 566 'once' miscount (528,532,534,566), M3 (c) handover cost wrong. Next: findings.md, fix rows
2026-12-21 00:50 UTC: 15 GitHub quotes re-fetched 12-21: all present verbatim (link markup, one heading+text join aside); merge-queue quote only on the rendered page. Next: repo claims (image.yml, deploy.sh, README, Containerfile), ruleset API, CI times
2026-12-21 00:49 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: blind review of PR 578 (`claude/main-by-pr-design` f97866294), not merged (the owner reads it first); findings: `docs/queue/MAIN-BY-PR-DESIGN-REVIEW/findings.md`.
Checked: all 14 GitHub quotes re-fetched 12-21 and found verbatim (link markup aside); the image.yml, deploy.sh, Containerfile, gate.yml and ruleset claims true; CI times reproduce (image 5.7, gate 18.0 min median); §3's trees re-shown, rebase included.
B1 (blocker): "the PR merges with any method" fails from the second release on: a squash leaves `main` off the release's history and the next release's squash conflicts (shown, throwaway repo); a merge commit merges clean with equal trees. Fix: require the merge-commit method in the ruleset.
M1: the pushed images are not tested as images (server-tests-arm64 tests the source; the gate tests its own build), so (b) keeps "the bytes the release ran", not "tested bytes".
M2: `main` took four PRs of its own in the release's last week (528, 532, 534, 566), not "once": the deciding input is misread.
M3: (c)'s first-deploy cost is wrong: deploy.sh hands over to the target commit's own script before pulling.
m1-m3: `-stats` is server-only; (b) races the release's image run unless those checks are required; no design.html.
Appended: MAIN-BY-PR-DESIGN-FIX and its blind review, with plans. `docs/lines/release.md` left to the fix row (not this session's branch).
Plainly: the design's facts check out and its idea (give the release's images a second name for main's commit) is sound, but it must allow only the "merge commit" button, or main drifts from the release and the copy finds nothing; and main gets its own changes often, which tips the choice toward copying with a rebuild fallback.
Limits: docs as served 12-21; merges shown locally (git 2.43), not via GitHub's button; nothing changed on GitHub.
