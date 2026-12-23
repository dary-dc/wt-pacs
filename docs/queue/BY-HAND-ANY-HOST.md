state: done
started: 2026-12-23 18:14 UTC
heartbeat: 2026-12-23 18:47 UTC
by: CQmFVtVH
outputs: claude/new-machine 0db2ceb9c, PR 769

## Resume

2026-12-23 18:40 UTC: run 51408384061 green on 3 runners; evidence, line doc, draft PR 769 pushed at 0db2ceb9c; next: the final tip's run, then done
2026-12-23 18:35 UTC: run 51406126291: undo ran; host diff only runc left (arm, x86) and the proof's own playwright packages; fixed at 532783ff5, rerunning; next: evidence doc, line doc, PR
2026-12-23 18:24 UTC: run 51405234050: every block passed on 3 runners (browser WT+WS ok), undo failed on block order; fixed at ec2658b4b, rerunning; next: evidence doc, line doc, PR
2026-12-23 18:20 UTC: workflow pushed a5b76707e, run 51405234050 in progress; next: read it, evidence docs/design/deploy-from-zero/new-machine.md, line doc release.md, draft PR into claude/release-v0
2026-12-23 18:18 UTC: page pushed 8e7f6f8ff; next: .github/workflows/new-machine.yml running its blocks, then links, evidence doc, line doc
2026-12-23 18:14 UTC: branch claude/new-machine at 98694c1e7 (release-v0 + host-by-hand merged); next: write deploy/NEW-MACHINE.md and its workflow
2026-12-23 18:14 UTC: claimed. Next: the brief.

## Result

`deploy/NEW-MACHINE.md` on `claude/new-machine` (`claude/host-by-hand` merged in), draft PR 769 into `claude/release-v0`, linked from `deploy/README.md` and `deploy/BY-HAND.md`. A fresh Ubuntu: Docker and certbot (Ubuntu's packages), ufw's ports when it is on, certbot's certificate copied with a renewal hook, the series, the io_uring profile, then the two images as they are in two `docker run` (compose's environment, mounts, ports and health checks); no nginx, clone, compose or compiler on the host. Count: 15 commands, step 1 to step 7, after 8 settings and one session paste; update 4 lines, way back 4, keep 3. Table: reports, HTTP/2, renewal, the WebSocket on 4433, several series, health checks, the way back kept; the transport on UDP 443 and the optimal-quality pair left out with reasons.
Measured (`new-machine.yml`, run 51408384061 at `532783ff5`, green again at the tip `0db2ceb9c`, run 51409384279): the page's own blocks on GitHub's x86-64 and ARM64 Ubuntu 24.04 runners with Docker and nginx removed first, Docker 29.1.3: install, renewal (the renewed leaf served on 4433 and 443), update, way back, keep, reports kept across both (3 team lines, no automated), Chromium drew a series over WebTransport and the WebSocket (3 of 3 exact each), every undo, the machine as found (every package version, the folders, listeners, ufw). Page and transport down 6.6 to 8.9 s during an update.
Corrected by the runs: step 6's undo order, and runc left after the purge (now purged by name).
Limits: loopback only (no second machine, no provider firewall); a test certificate stands for certbot's, `certbot certonly`, `delete` and `renew --dry-run` not run; smoke and 3-frame grey series. The local gate stopped at its prerequisite (no WASM client build, wasm-pack absent here); the merged tree's line docs are within size. Raw rows: `docs/queue/BY-HAND-ANY-HOST/run-51408384061/`.
For the owner: yes, a new machine and a domain get the viewer from one page of about fifteen commands, and the page was run end to end on fresh cloud runners, including the update, the way back and removing everything again. What is still unproven is the real certificate request, because a test runner has no public name: the first real machine will show it.
