state: done
started: 
heartbeat: 2026-12-08T00:28Z
by: cKwGPJhJ
outputs: findings in this file; claude/ws-nginx-443 line doc only (docs/lines/release.md); nothing fixed, nothing merged; PR 510 left as is
## Resume
Done 2026-12-08T00:28Z. Nothing owed by this row: no blocker, so no -FIX row. The minors below are for whoever next touches deploy/.
## Result
Blind, by a session that did not write WS-NGINX-443: `claude/ws-nginx-443` (5afa0e764, cbfaecd96) against `claude/release-v0` 77ee2a51e. **No blocker.**
Re-run from the branch, images built here: the gate's new deploy step by hand (ws_url named, TCP 4433 refused, `check.mjs ?client=ws` 3/3 exact
through nginx); a foreign Origin through nginx answered 403; mutants killed: Host header dropped, ws-session ignoring wsUrl (both 1006), re-dial
dropping ws_url (dispatch rig 783/785 ts, 101/103 wasm). Unset ws_url changes nothing: ws-session falls back as before (`??`), the downloader
passes no option, start() skips an undefined field; ts and wasm exact on the no-TLS published deploy; server/ untouched. Host mode unchanged:
its compose config differs by two empty variables, no ws_url even with WS_URL set, no /id/ in nginx, ws on TCP 4433 exact. Gate --quick OK (636 s).
m1 WS_URL defaults to wss://127.0.0.1/, apart from WT_URL and TLS_PORT: a published host that sets WT_URL alone names loopback to ?client=ws.
Not a regression (published mode had no WebSocket listener before); ts and wasm ignore it. m2 `resolver 127.0.0.11` is Docker's: under README
§With podman, /id/ would answer 502, and its TLS_PORT=8443 needs WS_URL with the port (*derived*, no podman here). n1 a hand-made dialling link
with &client=ws dials wss://h:4433 first, closed when published, and reaches ws_url on the re-dial that reads the file (*derived*).
Fixtures: the gate's 3-frame 16-bit grey HTJ2K series, a 1-day self-signed cert for 127.0.0.1 (QUIC refuses it, so ts/wasm ran on no-TLS 8765), loopback
in one cloud container, NOFILE/MEMLOCK lowered to its hard limits, server stage on the Rust base (Debian's mirror unreachable); nothing timed.
For the owner: the change does what it says. In the standard deploy the backup connection now goes through the web server on 443 and the old port
is shut; the page finds it from one new line in the file it already reads, and without that line it behaves exactly as before. Your host-network
deploy is untouched. Two small things to know: set WS_URL with your public name when you publish (as the README's example does), and the
backup through nginx is Docker-only until someone points nginx at podman's resolver. No decision is asked of you.
