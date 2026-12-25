# Surface census, by running

*2026-12-22, `claude/surface-census` from `claude/release-v0` `524e57ed0`. Measured: what ran, counted by coverage;
no time is quoted.* The page it serves: [`../surface-census.md`](../surface-census.md).

## How

`lab/surface-census/run.sh OUT` runs the gate's viewer checks (`client/viewer/run_check.sh`'s list, the TS client, plus
the WebSocket client and the refusals) with two counters:

* **The page and its workers.** A stand-in `playwright` module (`lab/surface-census/shim/`) launches Chromium with a
  debugging port and attaches over CDP to every page and every worker, nested ones included, paused at their start;
  V8's precise coverage (call counts, block counts) is taken every 250 ms and summed. `jsreport.py` lists, for each
  served file, the functions never run.
* **The server.** `series-server` built with `-C instrument-coverage`; a wrapper (`server-wrapper.sh`) lets each check
  kill its server as it does while the instrumented one gets a SIGTERM and writes its profile; `llvm-cov` from
  rustup's `llvm-tools`.

The tap counting each message kind is the server's per-branch line count at the FoD dispatch (`server.rs:528-534`)
and the opening ask's parse (`server.rs:456-466`); on the page, the functions never run stand for the message kinds
never handled. Fields are not tapped one by one: the reading lists carry them.

## Runs (one 4-core cloud container, headless Chromium 141 of playwright 1.56.1, SwiftShader)

The gate's 3-frame series of the contract's 16-bit grey HTJ2K frame (`client/contract/frames/grey-16.j2c`), as
`run_check.sh` makes it; `level-check`, `finger-check` and `series-check` make their own.

| run | result |
| --- | --- |
| `check.mjs --client ts` with `--cine`, `--fill 0`, none, `--telemetry`, `--strip`, `--strip --window v0`, `--strip --fill 0`, `--phones`, `--cine --tabs` | 9 of 9 passed |
| `check.mjs --client ws --cine`, `--fill 0` (server with `--websocket`, Chromium ignoring the test certificate's errors) | 2 of 2 passed; two earlier attempts failed to dial (code 1006, the certificate) and two before the WebSocket bundle was built: their coverage is in the sums |
| `level-check.mjs`, `finger-check.mjs`, `series-check.mjs`, `crafted.mjs` | 4 of 4 passed |
| `lab/page-open/stale-port.mjs` (a refusal by name) | passed |

The checks drive the page through `?check=1`, which loads `lab/viewer/` modules into the page and the view worker:
a function those modules call counts as run. Every candidate below was never run even so.

## What the server was asked (counts at the dispatch, all runs summed)

| message | count | line |
| --- | --- | --- |
| opening ask `?ask=fill:a-b` | 47 | `server.rs:463` |
| opening ask `?ask=frame:N` | 0 | `server.rs:458-461` |
| `request_frame` | 14 | `server.rs:529` |
| `stream_frames` | 6 | `server.rs:530` |
| `end_stream` | 0 | `server.rs:531`; `planner.rs:103` |
| `end_session` | 0 | `server.rs:532`; `planner.rs:101` |
| `frame_error` | 0 | `server.rs:533` |
| `--send-window-bytes`, `--initial-rtt-ms` set | 0 of 21 configs | `tuning.rs:108,119` |
| raw QUIC `wt-pacs/1` session | 0 | `server.rs:393` |

Whole files never run: `restart.rs` (`cubic-restart`), `loss_bound.rs` (`bbr-bound`), both the complexity summary item 6.
Per file: [`rows/server-coverage.txt`](rows/server-coverage.txt); every line never run:
[`rows/server-lines-never-run.txt`](rows/server-lines-never-run.txt).

## The page's functions never run (product files)

[`rows/js-never-run.txt`](rows/js-never-run.txt) whole. The ones a candidate rests on:

* `view.js` `valueAt`@142, `ledger`@146, `tick`@167, `cine`@181; `view-worker.js` `tick`@118, `valueAt`@131,
  `ledger`@132, `cine`@136; `controller.js` `valueAt`@501, `ledger`@518.
* `paint-worker.js` `self.onmessage`@251 (the view worker replaces it).
* `session.js` and `ws-session.js` `endStream`.
* `presets.js` `choosePreset`@37.

Never run but **not** candidates, each a guard or a path these fixtures cannot reach: the exact series
(`controller.js` `showExact`, `#fetchExact`, `view.js` `connectExact`: no paired series here), the downloader's
loss, resume and recycle (`downloader.js` `lost`, `resume`, `recycle`, `networkChanged`: no drop was run), the
cache's eviction (`cache.js`), every `onerror`/`onmessageerror`, most keys of `viewer.js` (no key presses but `End`,
`f`, `+`, `Escape`).

## Limits

* No exact series (no pair served), no drop or restart of the server mid-session, no cache full: what only those
  reach was read, not run.
* Chromium alone; no Firefox, no phone, no WASM client (its package is not built in this container).
* The last 250 ms of a page before its browser closes can miss the sums; a handler that runs only then would read as
  never run. None of the candidates is one.
* 124 functions of the instrumented build reported mismatched data in `llvm-cov` (its warning): their lines may be
  missing from the per-line list. The dispatch lines above are not among them (they printed counts).
