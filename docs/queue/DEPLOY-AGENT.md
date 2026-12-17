state: started
started: 2026-12-17 04:16 UTC
heartbeat: 2026-12-17 04:23 UTC
by: 39XmKNWM
outputs: claude/deploy-agent d02b84ad6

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
