state: done
started: 2026-12-24 23:33 UTC
heartbeat: 2026-12-25 00:06 UTC
by: 8nip8fZh
outputs: claude/exact-own-file-redial 7676b9ad2, draft PR 846 into claude/exact-own-file-dial

## Resume

2026-12-25 00:02 UTC: 2026-12-25 00:42 UTC: the gate's second run in progress (log as before). Next: draft PR into claude/exact-own-file-dial, done.
2026-12-24 23:51 UTC: 2026-12-25 00:31 UTC: the gate's first run failed check_links on 3 links that resolve only with history (the clone was shallow; unshallowed, 0 unresolved); rerunning the gate, log as before. Next: draft PR into claude/exact-own-file-dial, done.
2026-12-24 23:50 UTC: 2026-12-25 00:27 UTC: prerequisites built; gate running (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/EXACT-OWN-FILE-REDIAL-FIX/gate.log). Next: draft PR into claude/exact-own-file-dial, done.
2026-12-24 23:40 UTC: 2026-12-25 00:15 UTC: gate stopped at prerequisites (no WASM client build); building README §Prerequisites, then scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/EXACT-OWN-FILE-REDIAL-FIX/gate.log; result drafted; then draft PR into claude/exact-own-file-dial and done.
2026-12-24 23:40 UTC: 2026-12-25 00:08 UTC: code ce6899bb4 and docs 7676b9ad2 pushed on claude/exact-own-file-redial. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/EXACT-OWN-FILE-REDIAL-FIX/gate.log, then draft PR into claude/exact-own-file-dial, then ledger.py done.
2026-12-24 23:39 UTC: 2026-12-24 23:58 UTC: (b) built and pushed, claude/exact-own-file-redial ce6899bb4 (downloader keepExact, websocket.rs exact_for; two tests, both mutated and failed). Next: the evidence section, design.md line, transport line doc, gate, draft PR into claude/exact-own-file-dial.
2026-12-24 23:34 UTC: 2026-12-24 23:45 UTC: form (a) ruled out — the deploy runs --root, so the server pairing every paired view alone would put the release's sessions under the exact link rules (link.rs rank, ask writes off the loop): not 'release defaults unchanged'. Building (b) on claude/exact-own-file-redial from claude/exact-own-file-dial 92f58ab4d. Next: downloader keeps exact= on re-dial and ws URL; websocket.rs reads exact_for; tests mutated.
2026-12-24 23:33 UTC: claimed. Next: the brief.

## Result

Done. Form (b) is built on `claude/exact-own-file-redial` (code `ce6899bb4`, docs `7676b9ad2`; draft PR 846 into `claude/exact-own-file-dial`).
Form (a), the server pairing alone, was ruled out by reading: the view bundle does carry `exactSeries`, but the deploy serves `--root`. Every paired view's release session would then take the exact link's rules, and a server switch to avoid that is one more flag.
Built: the downloader keeps the first dial's `exact=` on each URL a transport file gives, before every re-dial and after a failed one, and on the WebSocket URL. `websocket.rs` builds its pipeline with `exact_for`, as the WebTransport session does. This removes the WebSocket's own `None` case. Client +4 code lines, server 0 net.
Tests, each mutated and seen to fail: a re-dial after a lost session keeps `exact=` on its new `wt_url` and on its WebSocket URL; a WebSocket session of a paired view serves entry `N + 2` from the exact file.
Fixtures: the downloader's test world (Node, a fake transport, no browser) and the server's loopback tests. No timed run, because the first dial is unchanged. The raw QUIC session still serves the view alone, and no native client asks for exact frames.
Gate: OK in 863 s on `7676b9ad2`, after a first run failed `check_links` on 3 links that resolve only with git history (the clone was shallow; unshallowed, 0 unresolved). It skipped by name what this container lacks (docker, netem, lavapipe, nginx, the fetched stacks).
For the owner: under the one-downloader trial, only the page's first connection told the server which file the lossless frames are in. After a reconnect (a network change, a lost connection, a server restart) or on the fallback connection for networks that block QUIC, every lossless request was refused. Each later connection now names the file too. Today's release is untouched. No decision is asked of you here.
