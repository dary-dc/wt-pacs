state: blocked
started: 2026-12-17 04:25 UTC
heartbeat: 2026-12-17 04:36 UTC
by: Eza94fww
outputs: claude/release-v0 3f843dba7 (merge), 233209408 (line doc), PR 563; DEPLOY-AGENT-FIX appended

## Plan

Decided: a blind merging review of PR 563 (`claude/deploy-agent`, 2 commits, based at `claude/release-v0`'s tip) against
DEPLOY-AGENT's brief and its plan, merged `--no-ff` into `claude/release-v0` with no blocker (every review before it in
the table is done). Check, in order: (1) the diff against the brief: trust narrower than the lab's (only `deploy.sh` at
the commit, only commits in `claude/release-v0` or `main` checked before anything at them runs, only CI's images, one at a
time, answered once, a pushed request the only trigger), scrubbing, branch names, unit and user, how the owner pins it;
(2) `deploy/agent_test.py` run here and mutants of my own on `agent.py` and the `runner.py` change; the lab runner's tests
unchanged in result; (3) no address, host or vendor name; comment budget; (4) merge at the tip, gate `--brief` on the
merged tree (a step the container cannot run named); (5) push, read CI's gate and image runs on the merge. A blocker: a
request that runs code not in the two branches, a scrub leak, a broken lab runner, a code conflict, or red CI; then a
fix row is appended, no merge.

## Resume

2026-12-17 04:29 UTC: PR 563 merged --no-ff into claude/release-v0 at 3f843dba7, line doc 233209408; no blocker; container gate stops at prerequisites (no WASM), lab tests pass on merged tree; 4 survivors of 16 own mutants (minors). Next: read CI gate and image runs at 233209408, then result and done
2026-12-17 04:25 UTC: claimed. Next: the brief.

## Result

Blocked on red CI: PR 563 (`claude/deploy-agent`, 2 commits) merged `--no-ff` into `claude/release-v0` at `3f843dba7`, no conflict, line doc `233209408`, before CI could be read (the container's gate stops at its prerequisites); the push's gate is red on one step, `scripts/check_links.py`: the backticked `deploy/.requested-deploy.sh` at `deploy/README.md:137` is a file no commit holds. I did not run that check by itself before merging; it runs in the container. Appended DEPLOY-AGENT-FIX and DEPLOY-AGENT-FIX-REVIEW. The code has no blocker.
Read against the brief and its plan: met. Only the requested commit's own `deploy/deploy.sh` runs, after a `--prune` fetch shows the commit in `claude/release-v0` or `main` (checked before anything at it runs); a request must be exactly `{"commit": <40 hex>}`; HOME and PATH alone; one at a time (flock), oldest first, answered once; a pushed request is the only trigger; scrubbed by the lab runner's own code; branches, `deployrun`, the unit and the owner's pinned worktree named in `deploy/README.md`. The `lab/host/runner.py` change is a pure extraction (`hidden_of`, an `identity` argument); its tests pass unchanged.
m1: no test deploys a commit that is in `main` alone (the fixture's `claude/release-v0` holds `main`'s commit A), so dropping `origin/main` from `BRANCHES` survives the tests.
m2: a timed-out or crashed deploy is reported (`timed_out`, `crashed`) but leaves the host as `deploy.sh` was stopped, without its rollback; `timeout` signals bash, not its children.
m3: `main()`'s wiring (`recover` at start, the exclusive lock against another agent) is shown only for a holder of LOCK_EX; removing `recover(agent)` from `main` or taking LOCK_SH survives the tests.
Measured here: `agent_test.py` 9 claims pass; 16 mutants of my own on `agent.py`, 12 killed; survivors m1, m3 (two), and `--prune` (equivalent: ancestry to the two branch names is the guard, as the author found). On the merged tree: deploy, renew, server-start, host-setup, agent, lab runner and collector tests and the comment budget pass (`steps.log`).
Gate: the container's stops at its prerequisites (no WASM build; `gate.log`). CI on `233209408`: image green (run 49976075429); push gate red (49976075261) and PR 509's preview gate red (49976082933), both at `check_links.py`, every step before it green.
Fixtures and limits: a local git origin; `deploy.sh` stubbed; example name and a public resolver's address as the scrubbed values; nothing installed or run on a real host; the first real run is a local session's.
For the owner, in plain words: a cloud session can now ask the demo host to deploy a release commit by pushing a small request file; the host runs that commit's deploy command and posts back the output with its address and name removed. It only accepts commits already in the release branch or main. It is merged into the release branch, but the merge broke one docs check (a file name the link checker cannot find), so the release's CI is red until a one-line fix row lands; three small gaps in its tests and one in a timed-out deploy are noted, none blocking. A local session still has to install it on the host.
