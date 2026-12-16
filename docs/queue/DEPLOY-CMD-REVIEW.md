state: started
started: 2026-12-16 15:50 UTC
heartbeat: 2026-12-16 16:12 UTC
by: WC9P5ryp
outputs: claude/release-v0 1e0d613e0, PR 556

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
