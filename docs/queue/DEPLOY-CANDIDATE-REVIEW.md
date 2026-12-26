state: done
started: 2026-12-26 20:07 UTC
heartbeat: 2026-12-26 20:14 UTC
by: PNECidW4
outputs: docs/queue/DEPLOY-CANDIDATE-REVIEW/review.md; reviewed claude/release-next 1a5f52324, PR 1021; appended DEPLOY-CANDIDATE-DOCS(-REVIEW)

## Plan
Blind (by: of DEPLOY-CANDIDATE, -AGAIN, PEER-ACK-* differ from this session). Decides: whether `claude/release-next` at `1a5f52324` is the commit to deploy.
(1) History: `release-v0..1a5f52324` first-parent; the fast-forward to gather 13 `f85ee6319` exact; the only merges after it are PR 959's `--no-ff` (`501e042fd`); `f85ee6319`, `50aacdd88` and `release-v0` ancestors.
(2) Each merge read against its parents: `501e042fd` diffed against both parents; every file differing from both is a conflict resolution, read for "what both sides say"; nothing else in. Then `6bbd26c74` (line-doc trims, reports-schema page fix) and `1a5f52324` (the test pin) read for scope.
(3) Claims rerun: CI check runs on `1a5f52324` read; image run 51999453563 read; the manifest list pulled anonymously and its digests matched; the flag's banner claim read against the code (`--congestion` default) and `flag.md`.
(4) Mutant: the peer-ack test with the pin removed fails (cheap: one cargo test, debug).
(5) BY-HAND.md line 74 `--websocket` placement checked against the file.
Ends "ready to merge" (nothing to merge: on the branch) or fix rows; not merged.

## Resume

2026-12-26 20:09 UTC: 20:25 UTC: history and the merge 501e042fd read against both parents: code auto-merged unchanged, three docs resolved to both sides; brief's deploy/README.md schema 1-6 correction not done. Next: CI on 1a5f52324, manifest pull, flag, BY-HAND line, mutant
2026-12-26 20:07 UTC: claimed. Next: the brief.

## Result

Ready to deploy: `claude/release-next`, `1a5f523243b4f87f1013ac2853f1e0a3dcb445a9` (draft PR 1021; nothing to merge, it is the tip). Not merged. Page: `docs/queue/DEPLOY-CANDIDATE-REVIEW/review.md`.
History: `f85ee6319`, `50aacdd88`, `claude/release-v0` ancestors; the old tip `19b9465fa` fast-forwarded; one merge (`501e042fd`), then `6bbd26c74` (line docs only) and `1a5f52324` (the test and §5.5 only).
The merge against its parents: conflicts in exactly the three documents named; the code auto-merged and was not edited by hand (the merge's tree differs from `git merge-tree`'s only in those documents); each resolution keeps both sides' facts, #959's controller row superseding gather 13's.
Rerun: CI all green on the tip, `image.yml` run 51999453563 included; manifest list pulled anonymously, digests match the platform tags; on the amd64 image the banner reads `cubic-restart` by default and `bbr` under `--congestion bbr` (BY-HAND.md line 74, after `--websocket`); mutant (ACK_FREQUENCY not sent) fails the peer-ack test, restored it passes.
M1 (does not hold the deploy): the brief's `deploy/README.md` correction was not done (says schema 1 to 6; the server keeps 1 to 7). m1: three docs still call `bbr` the default. Appended DEPLOY-CANDIDATE-DOCS and its review, after PEER-ACK-COUNT-WORDING-REVIEW; neither image needs rebuilding.
Limits: one 4-core cloud container, debug build, loopback; arm64 pulled, not run; no browser, no host, nothing timed. Line doc not touched: a commit would move the deployed tip.
For the owner, in plain words: the commit to deploy is what it says it is. It is gather 13 plus the controller change, joined with no hand edits to code, and both sides' facts kept in the three documents that conflicted. Every check and both images are green, and the controller switch works on the published image. One small doc fix the coordinator asked for was missed (the operator guide's report versions). It is queued for after the deploy and does not touch the images.
