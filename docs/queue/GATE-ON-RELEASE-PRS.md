state: done
started: 2026-12-25 00:45 UTC
heartbeat: 2026-12-25 01:27 UTC
by: kiTkkNao
outputs: claude/gate-on-release-prs, 850e867ae, PR 849 (draft into claude/release-v0)

## Resume

2026-12-25 01:08 UTC: Run 51697083194 on 850e867ae: lab, native, deploy green; product red on run_wire.sh 'downloader: the fill completes without being asked again (63 of 120)' (ask-during-fill.html:99), release tip 2b7610d05's push run 51678818265 green at the same code. Failed job rerun asked; next: read it, append a fix row for the flake, done.
2026-12-25 00:52 UTC: 850e867ae on PR 849 (line doc, 12 281 bytes). Container gate stops at the WASM prerequisite (gate.log); comment budget ok; check_links 3 unresolved, same 3 on the base. Waiting on the PR's CI run for 850e867ae, then done.
2026-12-25 00:50 UTC: f24dc6985 on PR 849 (README conflict clause); run 51696467482 cancelled by the 2nd push, run 51696640317 runs all three legs on a README-only push (parts from the whole diff); copies.md c1590fcc7; procedure sentence 84d9fbcb8. Next: local gate --quick, line doc release.md (size!), read run 51696640317, done.
2026-12-25 00:47 UTC: 5eca22ce1 pushed (gate.yml on: PRs into release-v0+main, push release-v0+main; README §5); draft PR 849 into claude/release-v0; its gate run 51696467482 started on pull_request though the base lacks the change. Next: wait the run, source quote, copies census (docs/queue/GATE-ON-RELEASE-PRS/copies.md), the procedure's sentence in docs/queue-2026-11-24.md, line doc.
2026-12-25 00:45 UTC: claimed. Next: the brief.

## Result

Draft PR 849 (`claude/gate-on-release-prs` into `claude/release-v0`). `gate.yml` now runs on `pull_request` into, and on `push` to, `[claude/release-v0, main]`. The older branches are removed from both lists. Their last PRs: `av1-unified-mainbase` #379 and `core` #382 (11-12), `unified` #448 (11-24), `eval-release` #506 (12-06). PR 473, still a held draft into `eval-release`, gets no CI run from here on. Nothing else needs the `claude/release-*` push rule: `image.yml` pushes on `claude/release-v0` only, and `gate-parts.sh` reads no branch name. The `on:` block is the only change, so 793's `gate-passed` job applies as written, and 784's PRs into `main` stay gated.
Shown, measured on GitHub, this PR. The PR's own runs started even though its base lacks the change, so the trigger list is read from the PR's merge commit. Docs, verbatim: "GITHUB_SHA: Last merge commit on the GITHUB_REF branch"; "Workflows will not run on pull_request activity if the pull request has a merge conflict" (now in README §5).
Shown, measured: the second push cancelled run 51696467482. Its run 51696640317 changed only README.md, yet started all three legs, so the parts came from the PR's whole diff. On the PR's tip, `850e867ae`, run https://github.com/dary-dc/wt-pacs/actions/runs/51697083194 is green on attempt 2, with all five jobs passing. Attempt 1's product leg was red in `ask-during-fill` (downloader: 63 of 120 frames). That is the release's code, not this change. The fix row FILL-NOT-ASKED-AGAIN-FLAKE and its review are appended (ledger `6ea3defa1`).
A stacked PR gets no run. Simplest: `scripts/gate.sh` and say CI did not run; once its base lands, retarget the PR onto the release and push. Retargeting alone does not fire a run, because `edited` is not a default type. The alternative, running on PRs into any branch, costs runner time and gates against the wrong tip.
README.md §5 is corrected. The procedure's sentence is at ledger `84d9fbcb8`. The copies are in `copies.md`: the 88 `claude/release-*` refs are 87 copies plus the release itself. 53 are in the release, 17 in a living branch, and 17 in no other branch (most of these are merge previews, probes or mutants). Nothing is deleted.
Container gate: it stops at the WASM client's prerequisite (`gate.log`). The comment budget is OK. The link check finds 3 unresolved links, and the base has the same 3. PR opened with `gh api`, because `gh pr` is refused here.
For the owner: until now, a PR into the release got no automatic check, so sessions pushed a copy of their branch to start one. That copy tested the branch on its own, not combined with the release. Now opening the draft PR is enough: GitHub tests the PR merged onto the release's current tip, and a newer push replaces the older run. The 87 old copies are listed and nothing was deleted; deleting them is your call.
