state: done
started: 2026-12-17 04:16 UTC
heartbeat: 2026-12-17 04:24 UTC
by: 39XmKNWM
outputs: claude/deploy-agent d02b84ad6, PR 563

## Plan

*Decided by the brief:* a request is the commit alone, pushed to a branch the host watches; the host runs `deploy/deploy.sh`
at that commit and pushes a scrubbed result. *Options, simplest first:* (a) a small `deploy/agent.py` reusing the lab
runner's scrubber, answering, crash recovery (imported from `lab/host/runner.py`); (b) the lab runner itself with a
deploy-only mode (ruled out: its trust is "any script at any branch", a flag on it widens the code that guards the narrow
case); (c) a webhook or self-hosted runner (ruled out by lab-host.md §4). Taking (a).
*Narrowing:* request file exactly `{"commit": "<40 hex>"}`; the commit an ancestor of `origin/claude/release-v0` or
`origin/main` after a `--prune` fetch, checked **before** any code at it runs; runs only `git show <commit>:deploy/deploy.sh`,
placed in the deploy clone's `deploy/` so its own checkout and rollback work unchanged; images: deploy.sh's own pull by
commit (the image workflow's); one at a time (flock), oldest first, a request answered once (`results/<id>/` exists);
a fixed timeout. Branches `deploy-host/requests`, `deploy-host/results`; unit `wt-pacs-deploy.service`, user `deployrun`;
the agent from its own worktree pinned by the owner (`git checkout --detach <commit>` + restart), as the lab runner.
Scrubbed: deploy/.env's DOMAIN (and parents), PUBLISH_ADDR, and what the machine calls itself.
*Check:* `deploy/agent_test.py` (refusals, ancestry, scrubbing, withheld, one at a time, answered once, crash), each
mutated; gate `--brief`. Not installed or run on a host here (a local session's).

## Resume

2026-12-17 04:23 UTC: 2026-12-17 04:55 UTC: unit, README §Deploying from a session, gate line, line doc pushed (d02b84ad6). Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/DEPLOY-AGENT/gate.log, then draft PR into claude/release-v0.
2026-12-17 04:22 UTC: 2026-12-17 04:45 UTC: deploy/agent.py and its tests pushed (81853e47c on claude/deploy-agent), 12 of 13 mutants killed (--prune equivalent: ancestry to the two branches is the guard). Next: the systemd unit, deploy/README.md §Deploying from a session, gate.sh line, line doc, gate --brief, draft PR.
2026-12-17 04:16 UTC: claimed. Next: the brief.

## Result

Done: `claude/deploy-agent` d02b84ad6, draft PR 563 into `claude/release-v0`.
`deploy/agent.py`: a request `{"commit": "<40 hex>"}` on `deploy-host/requests` is deployed by that commit's own
`deploy/deploy.sh`, only after the commit is shown in `origin/claude/release-v0` or `origin/main` (fetched `--prune`);
images are deploy.sh's pull by commit; HOME and PATH only, 30 min cap, one at a time (flock), each answered once;
results on orphan `deploy-host/results`, scrubbed and withheld by the lab runner's own code (`runner.hidden_of` added,
`answer` takes an identity). Unit `deploy/wt-pacs-deploy.service` (user `deployrun`, agent pinned in its own worktree);
`deploy/README.md` §Deploying from a session; gate line; release line doc.
Check: `deploy/agent_test.py` 9 tests pass against a local origin with deploy.sh stubbed (fixture limit: no docker, no
GitHub, no real host); 12 of 13 mutants killed, the 13th (`--prune` dropped) equivalent. The full gate stops at its
prerequisites here (no wasm-pack; log in `docs/queue/DEPLOY-AGENT/gate.log`); CI runs it only after the merge into
`claude/release-v0`. Review point: product tooling in `deploy/` imports `lab/host/runner.py`.
In plain words: a session can now ask the demo host to deploy a reviewed commit by pushing one small file, and read
back what happened, without ever seeing the host's address; nothing is installed on a host yet.
Owner: installing it on the demo host (deploy key, user, unit) is a local session's step, README §Deploying from a session.
