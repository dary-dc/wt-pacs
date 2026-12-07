state: started
started: 2026-12-07T21:56Z
heartbeat: 2026-12-07T22:13Z
by: 6tpEkTWB
outputs: claude/ws-nginx-443 (from claude/release-v0)
## Resume
Built in the working tree of claude/ws-nginx-443 (not yet pushed; the gate is running, then commit and push). Done: client
`ws_url` (viewer, downloader incl. re-dial, ws-session), deploy (compose published/host, nginx/websocket.conf, entrypoint,
server-start, series-root), check.mjs CHROME_ARGS, gate.yml step "The WebSocket through nginx on 443, TCP 4433 closed",
server_start_test cases, dispatch-rig restart check, README §The WebSocket on 443, WIRE/CLIENTS lines. Run here: the new
deploy step green on images built locally (3/3 exact over ws via nginx 443; TCP 4433 refused); mutants killed: 4433/tcp
re-published, Host header dropped, ws-session ignoring wsUrl, re-dial dropping ws_url (dispatch 783/785), series-root and
server-start ignoring WS_URL. Next: gate result, commit, push, draft PR into claude/release-v0, finish this file.
## Result
