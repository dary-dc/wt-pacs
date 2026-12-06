state: started
started: 2026-12-06 02:27 UTC
heartbeat: 2026-12-06 02:28 UTC
by: PcLGtMus
outputs: findings here; not merged
## Resume
Read so far: the diff (server/src/transport/origin.rs, server.rs, websocket.rs), WIRE.md's quotes (draft-17 §3.2 checked verbatim against the IETF text; RFC 6455 §4.2.1/§4.2.2 as quoted). Found B1 (README's phone path: page at http://127.0.0.1:8765 over adb reverse, servers dialled at $LAPTOP_IP by scripts/demo-pair.sh, now refused 403). Next: server tests at f35ed571e (worktree /home/user/eo, `cd server && cargo test`), mutants, a raw reproduction of B1, then findings and the fix rows.
## Result
