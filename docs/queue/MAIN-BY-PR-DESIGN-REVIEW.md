state: started
started: 2026-12-21 00:49 UTC
heartbeat: 2026-12-21 00:52 UTC
by: 72qxch62
outputs: (none yet)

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
