# The switch off at the fix's final tip `13df05f20d`, against the base's committed rows

Run 2026-12-27 00:40 UTC by LIST-IN-THE-PRODUCT-BRANCH-FIX-REVIEW. **Behaviour, not time.** The fix's own rows
(`../../LIST-IN-THE-PRODUCT-BRANCH-FIX/switch-off-trace/`) were at `83930c241`, before `dac7d3784` and `e8474894c5`;
these are at the tip the review passes.

* Tree: `13df05f20d` with the fix's `trace.py` applied and nothing else; server and `pack-series` `--release`;
  `dist/session.js` rebuilt with the trace; the decoder vendor fetched by its own scripts (`client/decode/wasm/fetch_*.sh`).
* Fixture: as the fix's: `client/contract/frames/grey-16.j2c` three times, HTJ2K 16-bit grey, 38 331 B a frame; headless
  Chromium (Playwright's), TS client, loopback, SwiftShader; one container.
* Arms: `--cine` and `--preset on-demand`, twice each (cine, on-demand, cine, on-demand). Every run: "every frame complete,
  exact and drawn".
* Compared with the base's four committed runs, line kind by line kind (server frame-out, fod-in, fod-out; page frame-in,
  fod-in, fod-out): every kind identical in every run (md5 of each kind's lines). The dial address alone differs:
  `?ask=fill:A-B&list=default` against `?ask=fill:A-B`.
* Merged into one file, one on-demand run logs the server's `fod-in` of frame 2 before its `frame-out` of frame 1: two
  server tasks writing stderr, not a different exchange (each kind's sequence is the base's).
* Limits: three identical small frames on loopback; no loss, phone, WASM client, WebSocket; the trace sees the TS client's
  calls and the server's writes, not QUIC's bytes.
