state: done
started: 2026-12-22 19:36 UTC
heartbeat: 2026-12-22 19:39 UTC
by: 2GTHJByw
outputs: claude/mended-frame-test, 2f5319713, PR 660

## Resume

2026-12-22 19:38 UTC: PR 660 open; line doc pushed; gate stops at prerequisites here (WASM client unbuilt); next: read CI on PR 660, then done
2026-12-22 19:36 UTC: test pushed on claude/mended-frame-test at a5a49b189, six mutants fail it; next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/MENDED-FRAME-TEST/gate.log, then draft PR into claude/release-v0
2026-12-22 19:36 UTC: claimed. Next: the brief.

## Result

Done 12-22: `claude/mended-frame-test` at `2f5319713`, draft PR 660 into `claude/release-v0`; tests only, no product change.
Added: one block in `client/decode/decoder.test.mjs` with a stub codec whose route follows `avoid`. When the first route
misses and the second matches, the consumer gets the second picture, `exact: true`, `mismatchOn: "first"`. When both miss,
`exact: false` and the reason names both routes.
Measured (this container, Node, the test alone, 12-22): the unchanged code passes. Each of six mutants of `checked` fails
the test: first route's picture returned as exact (2 checks), `exact` flipped (1), `mismatchOn` dropped (1),
avoided route not passed (4), a second miss returned as exact (2), the second route left out of the reason (1).
Checks: all 28 `client/**/*.test.mjs` pass; `scripts/comment_budget.sh` ok. Not run: `scripts/gate.sh --brief` stops at
its prerequisites here (`client/transport/wasm/pkg/transport_wasm_bg.wasm` is not built, and `build.sh` downloads
binaryen, a tool install the procedure forbids; log `docs/queue/MENDED-FRAME-TEST/gate.log`). No CI to read: `gate.yml`
runs neither on this branch nor on PRs into `claude/release-v0`. The review row, or a merge into a `claude/release-*`
branch, runs the full gate.
For the owner: when a frame's pixels don't match their checksum, the viewer decodes the frame a second way and shows that
picture if it matches. Until now no test checked this. A test now does, and each of six ways of breaking it fails the test.
