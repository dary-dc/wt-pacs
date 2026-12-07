state: done
started: 2026-12-07T21:56Z
heartbeat: 2026-12-07T22:33Z
by: 6tpEkTWB
outputs: claude/ws-nginx-443 5afa0e764 (the change), cbfaecd96 (line doc); draft PR 510 into claude/release-v0, not merged
## Resume
Done 2026-12-07T22:33Z. Nothing owed by this row; WS-NGINX-443-REVIEW is next (blind, by another session).
## Result
Published deploy (`compose.yml`): the server runs `--websocket`, TCP 4433 unpublished; nginx `location /id/` (`deploy/nginx/websocket.conf`,
on `WS_UPSTREAM=server:4433`) tunnels to it, `Host` forwarded (the origin check), resolved per upgrade, `proxy_read_timeout 1h` (not measured).
The page dialled `wss:` on the transport URL's own host and port, so the two could not differ: the smallest client change is an optional
`ws_url` in the transport file (written from `WS_URL`), passed as `wsUrl` and read again on each re-dial; ts and wasm ignore it.
Host mode (`compose.host.yml`): unchanged, the WebSocket direct on TCP 4433 - smaller than H1 or H2, whose collision needs `--port 443`.
m2 stated in the README (443 only with a certificate); m3 does not arise (web stays published). The UDP port did not move.
Tests: a gate deploy-job step (ws_url named, TCP 4433 refused, `check.mjs ?client=ws` every frame exact through nginx); six mutants
killed (4433/tcp re-published, Host dropped, ws-session ignoring wsUrl, re-dial dropping ws_url, two writers ignoring WS_URL).
Gate `--quick` OK (686 s, its listed skips: no nginx, cargo-audit, ingest build); `check_equivalence.sh` on the image OK.
Fixtures: the gate's 3-frame 16-bit grey HTJ2K series, a 1-day self-signed cert for 127.0.0.1, loopback in one cloud container,
images built here with the server stage on the pinned Rust bookworm base (Debian's mirror unreachable); no real network, nothing timed.
Open: behind nginx every WebSocket shares one address, so the 64-per-address bound is their total (PROXY protocol or nginx limit, a row);
the lab host runs host mode, so trying TCP 443 there needs published mode or H2; CI runs on this branch only once merged into release-v0.
For the owner: the backup connection (the WebSocket) now goes through the web server on 443 in the standard deploy, so a network that
lets only web ports out can still reach it. The page learns where it is from one new line in a small file it already reads. The deploy
your README runs (host network) is unchanged and keeps the backup on 4433. Nothing was deployed and no decision is asked of you.
