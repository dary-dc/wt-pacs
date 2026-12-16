state: done
started: 2026-12-16 15:50 UTC
heartbeat: 2026-12-16 16:32 UTC
by: WC9P5ryp
outputs: claude/release-v0 1e0d613e0 (merge), a86e450c7 (line doc), PR 556; DEPLOY-CMD-FIX appended

## Plan

Decided: a blind merging review of PR 556 (`claude/deploy-cmd`) against DEPLOY-CMD's brief, merged `--no-ff` into
`claude/release-v0` at its tip with no blocker, out of table order. Check, in order: (1) the diff against the brief's
items 1 to 5 (refusals, `:previous`, the checks, rollback, host-setup idempotence, lab deploy unchanged, README, m1 in
`image.yml`); (2) the shell tests run here, and two mutants of my own on deploy.sh; (3) no address, host or vendor name;
comment budget; (4) merge at the tip, gate `--brief` on the merged tree (a step the container cannot run named);
(5) push, read CI's gate and image runs on the merge. A blocker: a deploy that can leave the host down without
rolling back, a refusal missing, a code conflict, or red CI; then a fix row is appended, no merge.

## Resume

2026-12-16 16:12 UTC: re-run of push gate at a86e450c7 cancelled by a7d227990 (DEMO-LICENCES-FIX-2-REVIEW's line doc, contains this merge); reading push gate 49842768892 there; then done
2026-12-16 16:11 UTC: CI at a86e450c7: image green (49838567119, and 49838505091 at 1e0d613e0); push gate 49838567103 failed installing (runner apt: a third-party package repo 403, not this change), re-run its failed job; PR 509 preview gate 49838586497 red on check_links: docs/worker-start.md's six paths, known before this merge; next: read the re-run, done
2026-12-16 15:53 UTC: line doc a86e450c7 pushed; DEPLOY-CMD-FIX and its review appended (item 5); waiting on CI gate 49838567103/49838586497 and image 49838567119, 49838505091 on claude/release-v0; then result and done
2026-12-16 15:52 UTC: 1e0d613e0 merged and pushed to claude/release-v0 (PR 556, no blocker; release.md conflict kept both); container gate stops at prerequisites, deploy/renew/server-start tests and comment budget pass; next: CI gate and image runs at 1e0d613e0, line doc, append DEPLOY-CMD-FIX for the brief's item 5 (manifest needs server-tests-arm64), done
2026-12-16 15:50 UTC: claimed. Next: the brief.

## Result

Done, no blocker: PR 556 (`claude/deploy-cmd`, 4 commits) merged `--no-ff` into `claude/release-v0` at `1e0d613e0` (a `docs/lines/release.md` conflict, both lines kept); line doc `a86e450c7`.
Read against the brief: items 1 to 4 met (refusals before anything changes, `:previous`, the five browserless checks, rollback of images and deploy files with its own checks, host-setup idempotent, lab deploy unchanged with its reason, README's first section).
M1 (major, not a blocker): item 5 is missing: `image.yml`'s `manifest` still `needs: image` only, so a red `server-tests-arm64` publishes the tags `deploy.sh` pulls. Appended DEPLOY-CMD-FIX and DEPLOY-CMD-FIX-REVIEW.
m1: the checks run on the host against `DOMAIN`, its own public address; on a host where that address is not on its interface and the provider does not hairpin, every check fails, the deploy rolls back and the rollback fails its checks too. `curl --resolve DOMAIN:443:PUBLISH_ADDR` (when not 0.0.0.0) would avoid that; README calls the crossing *theory*.
m2: the plain-HTTP check accepts curl 7/52/56 only, so a firewall that drops 8765 (curl 28, a timeout) fails it and rolls back; the README's table says the same.
Measured here: deploy_test.sh (24 claims) and host-setup_test.sh (16) pass on the merged tree; 8 mutants of my own on deploy.sh (no `previous`, no files rollback, no image put-back, rollback exits 0, no WebSocket, branch refusal, cert-hash and plain-HTTP checks) all killed; renew and server-start tests and the comment budget pass (`docs/queue/DEPLOY-CMD-REVIEW/steps.log`). No shellcheck here.
Gate: the container's stops at its prerequisites (no WASM build; `gate.log`). CI: image green at `1e0d613e0` (run 49838505091), `a86e450c7` (49838567119) and `a7d227990` (49842768985); push gate green at `a7d227990` (run 49842768892, contains this merge; the one at `a86e450c7` failed installing, a third-party package repository answering 403 on the runner, its re-run cancelled by the next push). PR 509's merge-preview gate red on `check_links`: `docs/worker-start.md`'s six paths, as before this merge (SHELVE-REVIEW).
Fixtures and limits: docker, git, curl, ufw and iptables stubbed; nothing run on a real host; the first real run is the day's deploy by a local session.
For the owner, in plain words: deploying is now one command on the host, `deploy/deploy.sh <commit>`; it starts the CI-built images, checks the site, and goes back to what ran before if a check fails. It is merged into the release branch. One thing the brief asked was left out (don't publish ARM images whose tests failed) and is queued as a one-line fix. Watch on the first real run: if the host cannot reach its own public address, the checks fail even when the site works (m1).
