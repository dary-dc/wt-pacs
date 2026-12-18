# DEPLOY-OWN-SCRIPT-REVIEW: findings on PR 571 (`claude/deploy-own-script` at `61377c690`)

Blind review, 2026-12-18, by a session that wrote none of it. Base: `claude/release-v0` at `262f2969b` (the branch's own base; the tip had not moved).

Read against the brief's option (b) and its *Rules out*:
* Runs no script from a commit before `on_branch` accepts it: the hand-over sits after `on_branch` (read; the builder's mutant "before the branch check" caught).
* A hand-over cannot repeat: `DEPLOY_SCRIPT_OF` is set on the exec; removing the guard, or not passing it, makes the failed-deploy test time out (124) — my mutants below.
* A roll back keeps `:previous` and the clone's commit before: the hand-over is before any pull, tag or checkout, so the handed-to script computes both itself; tested (fourth new check).
* `bash -c "$own" deploy/deploy.sh <commit>` from the clone root: `$0` resolves to the clone's `deploy/`, so the script's `cd` lands in the clone (read).
* Agent: runs the clone's `deploy.sh` with HOME and PATH only; `DEPLOY_SCRIPT_OF` does not pass, so the clone's script decides — one rule for both. The agent runs from its own install (`deploy/wt-pacs-deploy.service`), so an agent installed before this change runs the commit's own script, which hands over to itself once more and stops at the guard (read, not run).

Ran (measured, this container, stubbed docker and curl, real git): `deploy/deploy_test.sh`, `deploy/agent_test.py`, `deploy/host-setup_test.sh` all pass. My mutants of `deploy.sh`, each failing `deploy_test.sh`: every commit handed over; no repeat guard; guard not passed to the exec; ancestry reversed; "own" read from the clone instead of the commit.

No blocker. Minor, none needed for the merge:
* m1. "Not an ancestor of the clone's" also takes a commit on a branch that diverged (say a `main` commit after `main` and `claude/release-v0` part): it is judged by its own `deploy.sh`, even if that is older. Today `main` is inside `claude/release-v0` (0 commits apart), so the case is theoretical.
* m2. After a roll back to a commit whose `deploy.sh` predates the hand-over, the next deploy forward runs that old script with no hand-over. By hand the README's one-line run covers it; through the agent nothing does. It fails safe (old checks reject and roll back), it does not deploy unchecked.
* m3. The README's `--filter=blob:none` clone is a third of the git data (77 vs 211 MB) and about 2 s slower (15.2 vs 13.2 s, three each, interleaved, one cloud container, raw rows `docs/queue/DEPLOY-OWN-SCRIPT/clone-times.txt`). The brief asked "clearly lighter": lighter on disk, not in time. `host-setup.sh` and the agent were not run from such a clone (only `deploy.sh`'s hand-over was); theory says both read only the checked-out tree.
* m4. `deploy/README.md` names the branch `claude/deploy-own-script` to date the change; a commit or the PR number would outlive the branch.

Not run: a real host.
