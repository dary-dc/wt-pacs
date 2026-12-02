state: started
started: 2026-12-02 00:46 UTC
heartbeat: 2026-12-02 00:57 UTC
by: 1PZJbWrq
outputs: claude/release-ws-switch (code 9698fd3b8, docs b30af7f93, policy 8b543ab18); a draft PR to come
## Resume

Pushed: `?client=ws` (head.js), build.sh --product writes ws-session.js, docs; found that the deploy's CSP blocked
wss: (measured), so entrypoint.sh, dev-server.py and check_equivalence.sh name each origin as wss: too; crafted.mjs
runs the ws case under the web image's own policy. Mutants M1-M6 killed. Gate --quick running (wasm-pack installed, WASM client built). Next: the gate
(`scripts/gate.sh --quick > /tmp/gate.log`), then the draft PR into claude/eval-release, then -REVIEW row appended.
