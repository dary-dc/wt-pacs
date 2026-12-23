# NATIVE-FILL-CLOSE-FIX-2-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/native-fill-close` at `1b3ab9fdc` (draft PR 765 into
`claude/release-v0`, both fixes), against NATIVE-FILL-CLOSE-FIX-2's brief in `docs/queue-measure-2026-12-22.md` and its
§Reviews, 2026-12-23.

## What changed since `bdaa7f1a0` (read)

`git diff --stat bdaa7f1a0 1b3ab9fdc`: two files. `lab/window-harness/src/bin/cold_fill.rs:96` `session.close();` →
`session.close().await;`, and the `native-fill` entry of `docs/lines/native.md` extended by one clause. Nothing else.

## B1: closed

* **The warning (run, this container).** `cd lab && cargo build --locked -p window-harness --bin cold_fill`: with line 96
  as at `bdaa7f1a0`, `warning: unused implementer of Future that must be used --> window-harness/src/bin/cold_fill.rs:96:5`;
  at `1b3ab9fdc`, none; `cargo build --locked -p window-harness`, all its binaries: no warning.
* **No other unawaited close (read).** `grep -rn "\.close()" --include=*.rs`: every call on `native_client`'s `Session`
  (`cold_fill.rs:96`, `view.rs:151`, `window.rs:653`, `main.rs:62`, `transport.rs:291`, `:372`, `tests/exit.rs:50`) is
  awaited; the rest are the server's WebSocket closes (awaited) and the wasm client's synchronous ones. The three app
  cores that depend on `native_client` (`lab/compose-app`, `lab/rn-app`, `lab/flutter-app`) call no `close`.
* **The behaviour (measured, beyond the brief's check).** `check.sh` beside this file: eight `cold_fill --arm raw` runs
  back to back against `series-server --raw-quic --max-sessions 1 --max-sessions-per-address 1`, debug build, loopback,
  `fixtures/us_cine_smoke/us_cine_smoke.sbnd` (3 frames), a fresh server per batch; arms interleaved fix, unawaited,
  fix, unawaited, fix, unawaited (the first pair not alternated by script, run one after the other):

  | `cold_fill.rs:96` | runs refused ("the server refused to accept a new connection") |
  |---|---|
  | `session.close().await;` (the fix) | 0/8, 0/8, 0/8 |
  | `session.close();` (as at `bdaa7f1a0`) | 7/8, 6/8, 7/8 |

  Scope: loopback, one tiny fixture, the raw arm only (the WebTransport arm takes no `Session` and is untouched); it
  shows the place comes back, not how fast over a real path.

## Nothing else

Gate `scripts/gate.sh --quick --no-browser --parts lab,native` on `1b3ab9fdc`: GATE OK in 184 s (`gate.log` beside
this file); skipped for missing tools: the fetch's rate test, the link profile's namespace test, the native decode,
painter and window checks; product part (WASM, browser) not run here. Merged in a scratch tree onto
`claude/release-v0` (`f893d7743`, the branch's base, unmoved): clean, every line doc within 12 288 bytes (largest 12 279).
Simpler form: one `.await` is the least there is. No blocker.

## Minors (none blocks)

* **m1 (carried, m4 of the previous review).** No CI has run on PR 765's commits: no workflow triggers on
  `claude/native-fill-close`; CI's gate runs once it is pushed to a `claude/release-*` branch.
* **m2.** The new line-doc sentence runs past the file's wrap width (wording only).

ready to merge: claude/native-fill-close, 1b3ab9fdc
