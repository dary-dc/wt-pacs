state: done
started: 2026-12-21 04:16 UTC
heartbeat: 2026-12-21 04:18 UTC
by: 3GbUxgDY
outputs: claude/main-by-pr-design, 558d88bbf, PR 578

## Resume

2026-12-21 04:17 UTC: Fix pushed 558d88bbf on claude/main-by-pr-design (PR 578): B1, M1-M3, m1-m3 closed; next: read CI on the push, then ledger.py done.
2026-12-21 04:16 UTC: claimed. Next: the brief.

## Result

Done: one commit `558d88bbf` on `claude/main-by-pr-design` (PR 578), docs only: `docs/deploy/evidence/main-by-pr.md`, `docs/deploy/design.md`, `docs/lines/release.md`.
B1: §4's ruleset requires the merge type "merge"; §3 shows why (re-shown here, git 2.43, local merges: a second `--squash` of a long-lived release conflicts, `UU a`; `--no-ff` trees equal); §6, §7 and `design.md` say it.
M1: (b)'s gain is "the bytes the release already ran"; §1 says `server-tests-arm64` tests the source and the gate's `deploy` job its own unpushed build; (a)'s loss is sameness, not a test.
M2: four PRs into `main` in the release's last week (528, 532, 534, 566; `gh api`, 12-21); §6 re-read: today "often", recommended (b) with `main` merged into the release before each release PR, (i) tooling through the release branch as the owner's alternative.
M3: (c)'s first-deploy cost removed (deploy.sh lines 55-59 hand over to the target's script); the rollback limit kept.
m1 `-stats` server only; m2 image checks required under (b), or the copy waits; m3 a line on why no `design.html` yet.
Fixtures: GitHub's API that hour; throwaway repositories with local merges, not GitHub's button; no new GitHub quote.
Gate: not run here (the container has no WASM build; `--quick --no-browser` stops at prerequisites); no CI runs on a PR into `claude/release-v0` for docs; nothing built.
Plain words for the owner: the design now says only the "Create a merge commit" button works release after release, that CI tests the source and not the images, and that because `main` took four changes of its own last week, each release first merges `main` in, so the copy always finds the release's images.
