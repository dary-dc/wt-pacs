state: started
started: 2026-12-26 18:47 UTC
heartbeat: 2026-12-26 18:57 UTC
by: De2zSC4b
outputs: claude/release-next 6bbd26c74, PR 1021

## Resume

2026-12-26 18:57 UTC: image run 51992614095: server-tests-arm64 fails peer_ack_every_ten_cuts_a_quinn_client_s_acks (default 52, every 10 52; same on 501e042fd's run), so no manifest yet. Running the test locally on release-next and gather 13 to see whether #959's default causes it
2026-12-26 18:51 UTC: tip 6bbd26c74 (line docs trimmed under 12 288); image.yml re-dispatched, run 51992614095 (501e042fd's cancelled); PR 1021 gate running. Next: wait both, pull anonymous from ghcr, run the image's series-server with --congestion bbr (no docker daemon here: extract the binary from the layer)
2026-12-26 18:49 UTC: PR 1021 draft into claude/release-v0 at 501e042fd; image.yml dispatched, run 51992389113. Next: CI gate on PR 1021, wait the image run, pull without credential, --congestion bbr on the built image, BY-HAND.md's flag path
2026-12-26 18:48 UTC: claude/release-next 501e042fd: gather 13 f85ee6319 + PR 959 --no-ff, three doc conflicts resolved. Next: draft PR into claude/release-v0, CI gate, image.yml dispatch, --congestion bbr on the image
2026-12-26 18:47 UTC: claimed. Next: the brief.

## Result
