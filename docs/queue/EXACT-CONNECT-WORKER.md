state: done
started: 2026-12-22 20:02 UTC
heartbeat: 2026-12-22 20:05 UTC
by: NTaY7Ayb
outputs: claude/exact-connect-worker 0fec116e6, PR 662

## Resume

2026-12-22 20:03 UTC: a9deb5014 pushed: the test (client/view/view.test.mjs) fails before the fix, 16/17. Next: move terminate() into #join's rejection in client/view/view.js, mutants, stale-port.mjs, line doc, PR.
2026-12-22 20:02 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22. `claude/exact-connect-worker` at `0fec116e6`, draft PR 662 into `claude/list-connect-worker` (PR 634); not merged.
The fix (`597fc8f29`): the `terminate()` moves from `View.connect`'s `catch` into `#join`'s rejection, so a failed `connectExact` stops
its downloader as a failed `connect` does. No joined downloader has to outlive a failed join (read: the view worker holds it only once joined).
Test first (`a9deb5014`, `client/view/view.test.mjs`, stand-in workers): a refused connect or exact connect stops that downloader and
not the other; joins that succeed keep both (n1). Measured on PR 634's tip: 16/17, the exact case failing; after: 17/17.
Mutants killed: the move undone (16/17); `.finally(() => terminate())` for `.catch` (14/17).
Checked: every `client/*/*.test.mjs` passes; `lab/page-open/stale-port.mjs` three cases ok, 0 downloaders left (one headless Chromium
on loopback, a synthetic AV1 view, no series server); comment budget ok. Not run: the whole gate — `--quick --brief` stops at its
prerequisites (no WASM client build here; `docs/queue/EXACT-CONNECT-WORKER/gate.log`); CI's gate runs on the merge's push.
Line doc: `docs/lines/release.md`. EXACT-CONNECT-WORKER-REVIEW is next.
For the owner, in plain words: when the lossless copy of a series failed to connect, the page kept a background download worker
alive and idle until the view closed. Now any failed connection, main or lossless, shuts its own worker at once; a connection that
works keeps its worker. Nothing changes on screen.
