state: started
started: 2026-12-07T23:59Z
heartbeat: 2026-12-08T00:08Z
by: cKwGPJhJ
outputs: findings in this file
## Resume
2026-12-08T00:08Z: diff read; images built from 5afa0e764 (server stage on the Rust base: Debian's mirror unreachable); re-run by hand: the gate's
deploy step (ws through nginx 3/3 exact, TCP 4433 refused, foreign Origin 403), two mutants killed (Host dropped; ws-session ignoring
wsUrl), published no-TLS ts and wasm exact, host mode unchanged (no ws_url, no /id/, ws on 4433 exact). No blocker so far.
Next: scripts/gate.sh --quick on claude/ws-nginx-443, then the result.
