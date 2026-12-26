state: blocked
started: 2026-12-26 18:47 UTC
heartbeat: 2026-12-26 19:02 UTC
by: De2zSC4b
outputs: claude/release-next 6bbd26c74, PR 1021 (draft); docs/queue/DEPLOY-CANDIDATE/

## Resume

2026-12-26 18:57 UTC: image run 51992614095: server-tests-arm64 fails peer_ack_every_ten_cuts_a_quinn_client_s_acks (default 52, every 10 52; same on 501e042fd's run), so no manifest yet. Running the test locally on release-next and gather 13 to see whether #959's default causes it
2026-12-26 18:51 UTC: tip 6bbd26c74 (line docs trimmed under 12 288); image.yml re-dispatched, run 51992614095 (501e042fd's cancelled); PR 1021 gate running. Next: wait both, pull anonymous from ghcr, run the image's series-server with --congestion bbr (no docker daemon here: extract the binary from the layer)
2026-12-26 18:49 UTC: PR 1021 draft into claude/release-v0 at 501e042fd; image.yml dispatched, run 51992389113. Next: CI gate on PR 1021, wait the image run, pull without credential, --congestion bbr on the built image, BY-HAND.md's flag path
2026-12-26 18:48 UTC: claude/release-next 501e042fd: gather 13 f85ee6319 + PR 959 --no-ff, three doc conflicts resolved. Next: draft PR into claude/release-v0, CI gate, image.yml dispatch, --congestion bbr on the image
2026-12-26 18:47 UTC: claimed. Next: the brief.

## Result

`6bbd26c74c838ea550cbfb5ba4d892baf0639e55` (`claude/release-next`, draft PR 1021 into `claude/release-v0`); images: no (per-platform tags only, no manifest).
Blocked: CI is not green at the tip. The server test `peer_ack_every_ten_cuts_a_quinn_client_s_acks` (from gather 13, `a954a07f0`) fails under #959's default. CI: gate (lab) and image.yml's server-tests-arm64 (run 51992614095) fail; gate (native) passes; gate (product) had not finished at 19:05.
Measured (`docs/queue/DEPLOY-CANDIDATE/ackruns.tsv`; one 4-core cloud container, debug build, trees interleaved, 6 rounds): the client's ACKs over 8 MiB at its default are 1 145–1 744 under gather 13's `bbr` and 68–99 under `cubic-restart`. With `peer_ack_every: 10` they are 73–93, so the check fails every time on `release-next` and passes every time on gather 13. Pinning `bbr` in the test passed 3 of 3; that was tried and not pushed.
Done: `claude/release-next` fast-forwarded to gather 13 `f85ee6319`; PR 959 merged with `--no-ff` (`501e042fd`); the three document conflicts resolved to both sides; both line docs trimmed under 12 288 B (`6bbd26c74`). `claude/release-v0` is an ancestor of the tip.
Flag (measured on the built amd64 image under its own loader, no docker daemon here; `flag.md`): the banner prints `congestion=cubic-restart` by default and `congestion=bbr` under `--congestion bbr`, and under `bbr` a probe handshake succeeds. On a `deploy/BY-HAND.md` host it is appended after `--websocket` in `start()`.
Appended: PEER-ACK-TEST-UNDER-DEFAULT, its review, and DEPLOY-CANDIDATE-AGAIN (steps 3–5 at the fixed tip). The rows that needed DEPLOY-CANDIDATE now need DEPLOY-CANDIDATE-AGAIN.
Minor, not in scope ("nothing else goes in"): docs/design/wire.md:157, docs/transport/link-conditions.md:138 and docs/surface-census/server.md:27 still call `bbr` the default.
For the owner, in plain words: the candidate commit is built and switching the controller works as a start flag. One server test, though, was written when the other controller was the default, and it now fails, so CI is red and the combined images were not published. Changing that test is a small fix, and it is queued. After it is reviewed, the candidate's CI and images are redone.
