state: done
started: 2026-12-26 19:55 UTC
heartbeat: 2026-12-26 19:57 UTC
by: f7k3KpLx
outputs: claude/release-next 1a5f52324, PR 1021 (draft); docs/queue/DEPLOY-CANDIDATE-AGAIN/flag.md

## Resume

2026-12-26 19:56 UTC: 19:58 UTC: tip 1a5f52324 = PR 1021 head; CI all green (gate product/lab/native, deploy, parts, gate-passed); image run 51999453563 (dispatched by the review on this tip) success with manifest. Next: anonymous pull of the manifest and both platform tags, run.sh on amd64 with and without --congestion bbr
2026-12-26 19:55 UTC: claimed. Next: the brief.

## Result

`1a5f523243b4f87f1013ac2853f1e0a3dcb445a9` (`claude/release-next`, draft PR 1021 into `claude/release-v0`); images: yes (amd64, arm64 and the manifest list).
The tip holds `f85ee6319` and `50aacdd88`; `claude/release-v0` is an ancestor of it.
CI on the tip: gate (product), (lab), (native), deploy, parts, gate-passed: all green. `image.yml` run 51999453563 at this tip, dispatched on the branch by PEER-ACK-TEST-UNDER-DEFAULT-REVIEW: server-tests-arm64, both images, manifest green. It was not dispatched again, since a second run would rebuild the same tags.
Pulled without a credential: the joined tag answers with a manifest list whose amd64 (`a41b908c…`) and arm64 (`4042b998…`) entries are the platform tags' own digests.
Flag (measured on the built amd64 image under its own loader, no docker daemon here; `docs/queue/DEPLOY-CANDIDATE-AGAIN/flag.md`): the banner shows `congestion=cubic-restart` by default and `congestion=bbr` under `--congestion bbr`, and `series-probe` completes a handshake under each. On a `deploy/BY-HAND.md` host, the flag goes after `--websocket` on line 74.
Limits: one cloud container, amd64 run only, loopback, no browser, nothing timed.
Line doc not touched: a commit would move the deployed tip, as the review row also found.
For the owner, in plain words: the candidate is ready. Every CI check passed on it, and both server images are published under one tag that anyone can pull. On the built image, the congestion controller can be switched back to BBR at start time, so changing the default needs no new build. The rows waiting on this one (the rehearsal, the browsers, the by-hand proof, the review) can start.
