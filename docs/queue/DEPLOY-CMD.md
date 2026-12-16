state: done
started: 2026-12-16 15:41 UTC
heartbeat: 2026-12-16 15:49 UTC
by: RLGiLhtN
outputs: claude/deploy-cmd 2ada053bb, PR 556

## Resume

2026-12-16 15:48 UTC: line doc pushed; the full gate stops at prerequisites (no WASM client build here); running gate --no-browser --brief, then PR and done
2026-12-16 15:48 UTC: 931a51f0a pushed: README first section, gate lines, lab-host.md corrected; running scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/DEPLOY-CMD/gate.log; then line doc, PR, done
2026-12-16 15:47 UTC: 0296c6db7 pushed: host-setup.sh + test (16 claims, mutants killed); next README first section, gate lines, lab/host/deploy.sh note, line doc, gate --brief
2026-12-16 15:45 UTC: e0d0bd5c4 pushed: deploy/deploy.sh and deploy_test.sh (24 claims, 15 mutants killed); next deploy/host-setup.sh + test, README, gate line, lab note
2026-12-16 15:43 UTC: claude/deploy-cmd from release-v0 e96de243f; writing deploy/deploy.sh, host-setup.sh and their tests; lab/host/deploy.sh kept apart (a rollback would measure the commit before), said in README
2026-12-16 15:41 UTC: claimed. Next: the brief.

## Result

done: claude/deploy-cmd 2ada053bb, draft PR 556 into claude/release-v0, not merged.
deploy/deploy.sh <commit>: refuses a non-40-hex commit, one in neither origin/claude/release-v0 nor origin/main, or a clone that cannot check it out (exit 2), and one image.yml has not built (exit 3), each before anything changes; pulls both images, keeps the running ones as :previous, checks the clone out, compose up -d --wait --no-build with compose.host.yml, then the five browserless checks of deploy/README.md §The checks from outside at DOMAIN; a failed start or check puts :previous and the commit before back, starts and checks them, exits 1 naming the check.
deploy/host-setup.sh: once a host, idempotent: folders, TCP 80/443/4433 and UDP 4433 in ufw (active) or iptables live and in iptables-persistent's rules.v4, certbot's pair and deploy hook, deploy/.env (other lines kept).
lab/host/deploy.sh unchanged, why in README §Why each step (a rollback would let a measuring row time the commit before). README's first section: setup once, series once, then deploy.sh; building on the host kept as the fallback. docs/design/lab-host.md §7 corrected in place.
Fixtures and limits: shown only with docker, git, curl, ufw and iptables stubbed (deploy_test.sh 24 claims, host-setup_test.sh 16), 30 mutants all killed; never run on a real host. That the host's checks of its own public address cross the provider's rules is theory. No shellcheck here.
Gate: the full gate stops at its prerequisites (no wasm-pack; not installed, per the procedure; docs/queue/DEPLOY-CMD/gate.log); the deploy tests, renew_test.sh, server_start_test.sh, lab/host/runner_test.py (23) and the comment budget pass (steps.log). CI's gate runs only on the merge into claude/release-v0.
For the owner: a deploy is now one command on the host, deploy/deploy.sh <commit>; it checks the site from outside and goes back to what ran before if anything fails. The first real run is the day's deploy by a local session: the existing host's deploy/.env needs a DOMAIN line, or deploy.sh takes WT_URL's host.
