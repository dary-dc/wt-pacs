state: started
started: 2026-12-02 00:46 UTC
heartbeat: 2026-12-02 00:50 UTC
by: 1PZJbWrq
outputs: claude/release-ws-switch 9698fd3b8 (code and test); a draft PR into claude/eval-release to come
## Resume

Pushed 9698fd3b8: head.js `?client=ws` (CLIENTS gains `ws`, the URL before the transport file), build.sh --product
writes ws-session.js too, product_test.sh and crafted.mjs extended; 4 mutants killed (URL ignored, ws mapped to the
WebTransport bundle, --product without ws, ts mapped to the ws bundle). Next: docs (CLIENTS.md §Choosing the client,
deploy/README.md --websocket line, client/README.md, docs/lines/client.md), gate --quick, draft PR, -REVIEW row.
