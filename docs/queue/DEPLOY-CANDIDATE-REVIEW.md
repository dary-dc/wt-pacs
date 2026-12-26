state: started
started: 2026-12-26 20:07 UTC
heartbeat: 2026-12-26 20:09 UTC
by: PNECidW4
outputs: (none yet)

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
