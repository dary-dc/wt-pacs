state: done
started: 2026-12-23 16:23 UTC
heartbeat: 2026-12-23 16:29 UTC
by: ei36tFQ3
outputs: lab host at d38be878b published (jobs 20261223-1624-deploy, -1625-health); net-check run 51381710866 at claude/net-check 7795cf6a1; ledger 3507c2cd8; no PR, nothing merged

## Resume

2026-12-23 16:29 UTC: 2026-12-23 16:29 UTC: VERDICT: d38be878b FIT. Deploy published exit 0, health exit 0, net-check run 51381710866 0 of 4 failed (ts and ws, 2 rounds, 64/64 exact and drawn each); host left at d38be878b, freed. Next: the Result and done
2026-12-23 16:27 UTC: 2026-12-23 16:27 UTC: net-check asked on claude/net-check 7795cf6a1 (check.mjs as at d38be878b). Next: read its run (gh api actions runs?branch=claude/net-check), then host.py free
2026-12-23 16:27 UTC: 2026-12-23 16:27 UTC: deploy d38be878b published exit 0 (job 20261223-1624-deploy), health exit 0 (-1625-health). Next: net-check on claude/net-check, arms ts and ws, usb_cine, 2 rounds
2026-12-23 16:23 UTC: 2026-12-23 16:23 UTC: host held; image run 51222214239 green at d38be878b. Next: host.py run LAB-HOST-EARLIER deploy deploy.sh d38be878bec8abc4a3deb817327e7824cc1a50d5 published --commit d38be878b
2026-12-23 16:23 UTC: claimed. Next: the brief.

## Result

**Fit.** `d38be878b` (`claude/release-v0` before PR 741, image run 51222214239 green) can be deployed elsewhere today: no fault of the product's found, so `0318beb2d` was not put back. Verdict pushed 16:29 UTC, before this text.
1. **Deploy** on the lab host, `published` mode, holding the host 16:24 to 16:29 UTC: job `20261223-1624-deploy` exit 0, server and web healthy (*measured*).
2. **`health.sh`**, job `20261223-1625-health`: exit 0 (*measured*).
3. **Net-check from a GitHub runner**, run 51381710866 at `claude/net-check` `7795cf6a1` (the viewer check and its page hooks as at `d38be878b`): `usb_cine` htj2k, WebTransport (`ts`) and the WebSocket chosen by hand (`ws`, through nginx), 2 rounds interleaved (ts ws, ws ts): **0 of 4 failed**, 64/64 exact and drawn each; first exact frame 1.71 to 2.13 s, fill 2.06 to 2.45 s, one ws fill 7.0 s (*measured*, one run, not compared). Rows: `docs/queue/LAB-HOST-EARLIER/net-check-51381710866.txt`.
4. **Against `0318beb2d`, by effect (*read from the diffs*, not measured):** the shipped server code is unchanged but for tests (the port-change tests; telemetry moved into the product as an opt-in build feature, off by default). The client: a frame that fails its exactness check now also withholds its slice's lower-quality picture (no wrong preview shown); a lost decode whose re-dial fails is reported lost; the step timing leaves cine cleanly; network-change answers added but off unless configured. The ingest receiver's four fixes and the image pushes' retry are outside what a reader sees. A reader should notice nothing.
5. **Left:** the host at `d38be878b` published (it was at `0318beb2d`); the hold freed 16:29. Nothing merged, no PR, no release branch touched; no line doc changed (the output is this status file).
6. **Fixtures and limits:** one small host, one runner's path (TCP connect about 123 ms), headless Chromium with a software renderer, one 16 MiB series, 4 opens; nothing under load, no network change tested. `d38be878b` lacks PR 741's WebSocket fallback, so the Wi-Fi-loss fault WIFI-LOSS-WEBSOCKET-FIX repairs is present in it, as the brief says.

**For the owner, in plain words.** The earlier release commit works on the lab host as it would ship: a browser on a GitHub machine opened a demo series over both the fast path and the WebSocket path, and every frame arrived exact and drawn, four times out of four. Compared with what ran there before, a reader should see no difference; the changes are fixes behind the scenes and switches that are off. It still has the Wi-Fi-loss fault that the later fix addresses. Deciding to deploy it elsewhere is yours.
