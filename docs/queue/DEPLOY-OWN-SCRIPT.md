state: done
started: 2026-12-18 14:57 UTC
heartbeat: 2026-12-18 15:18 UTC
by: U47k5JvT
outputs: claude/deploy-own-script 61377c690, draft PR 571

## Resume

2026-12-18 15:05 UTC: README + blobless test pushed (b59a2966f); next: gate --brief, draft PR, line doc, done
2026-12-18 15:03 UTC: f0deed4ac pushed: deploy.sh hand-over (b), agent runs the clone's deploy.sh, tests + 6 mutants caught; next: README paragraphs, clone timing full vs --filter=blob:none interleaved, gate --brief
2026-12-18 14:59 UTC: Started: branch claude/deploy-own-script from release-v0 262f2969b; choice (b) in deploy.sh (hand over to a non-ancestor's script after on_branch, guarded by an env var), agent runs the clone's deploy.sh; next: tests, then the clone-size timing
2026-12-18 14:57 UTC: claimed. Next: the brief.

## Result

Done: `claude/deploy-own-script` 61377c690, draft PR 571 into `claude/release-v0`; DEPLOY-OWN-SCRIPT-REVIEW next.
Chosen (b), as predicted: after the branch check, `deploy.sh` hands over once to `git show <commit>:deploy/deploy.sh` only for a commit that is not an ancestor of the clone's (`DEPLOY_SCRIPT_OF` stops a repeat), before any pull, tag or checkout. The agent now runs the clone's `deploy.sh`, so the one rule is the script's; an older commit asked of the agent is deployed by the clone's newer checks (before: by its own older ones).
Checked (measured, stubbed docker and curl, real git): `deploy_test.sh` in a real `--filter=blob:none` clone of a local origin, newer / older / off-branch / failed hand-over with `:previous` and the commit before restored; 6 mutants caught (no hand-over, no repeat guard, every commit, before the branch check, after the checkout, agent running the commit's own). `agent_test.py`, `host-setup_test.sh`, comment budget pass.
Clone (measured, 3 each interleaved, one cloud container, `main` 91c73b8b4): full 211 MB git objects in 12.4 to 13.9 s; `--filter=blob:none` 77 MB in 15.1 to 15.3 s; working tree 263 MB both. README changed on size; it is about 2 s slower from here. Raw rows: `docs/queue/DEPLOY-OWN-SCRIPT/clone-times.txt`.
Not run: the full gate (stops at the WASM client's prerequisite: no wasm-pack in this container, log `docs/queue/DEPLOY-OWN-SCRIPT/gate.log`); no CI runs on PRs into `claude/release-v0`, so the review's merge reads it. Not run on a real host.
For the owner, plainly: the deploy script now uses the new commit's own checks when you deploy forward, and keeps today's checks when you roll back, so a fix to a check takes effect on the deploy that brings it. A host whose clone predates this change needs the one-line by-hand run once (deploy/README.md). The README's clone is a third the size on disk in git data but not faster.
