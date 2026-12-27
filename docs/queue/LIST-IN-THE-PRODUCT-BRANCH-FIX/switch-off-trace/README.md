# The switch off: frames and FoD messages at both ends, the fixed tip against the base

Run 2026-12-27 00:05–00:12 UTC by LIST-IN-THE-PRODUCT-BRANCH-FIX. **Behaviour, not time** (no time here is quoted).

* Trees: the base `1a5f52324` (`claude/release-next`) and the fix's tip `83930c241` (B1, B2, M1, M2), each with
  `trace.py` applied and nothing else: it logs the server's dial address, frames written and FoD read and written
  (`eprintln!`), and the TS client's FoD sent and received and frames delivered (`console.log`, forwarded by
  `client/viewer/check.mjs`). Server built `--release`; `dist/session.js` rebuilt with the trace.
* Fixture: the gate's series (`client/viewer/run_check.sh`): `client/contract/frames/grey-16.j2c` three times, HTJ2K,
  16-bit grey, 38 331 B a frame. Headless Chromium (Playwright's), TS client, loopback, SwiftShader; one machine.
* Arms: `--cine` (the default preset, nearby) and `--preset on-demand`, twice each, interleaved base, tip, tip, base.
  Every run: "every frame complete, exact and drawn".
* Result: every frame and every FoD message, both ends, the same in the same order in all four pairs; the one
  difference is the dial address, `?ask=fill:A-B` against `?ask=fill:A-B&list=default` (the M1 fix: a new page says
  it reads `list`, and a server without `--list-default` tells it nothing). Normalised diff: `grep wire-trace X.trace
  | grep -v 'wire-trace worker' | sed -E 's/127\.0\.0\.1:[0-9]+//'`.
* Also, the list on (`tip-*-list.*`, the tip's check.mjs given `--list-default` by `LIST_DEFAULT=1`, a local edit):
  both arms exact. The trace showed an empty `want` sent at the server's word when nothing was owed; removed in
  `dac7d3784` (tested, mutated) after these rows, so these list-on rows hold it.
* Limits: three identical small frames on loopback; no loss, no phone, no WASM client (its package is not built here),
  no WebSocket; the trace sees the TS client's own calls, not the bytes QUIC put on the wire.
