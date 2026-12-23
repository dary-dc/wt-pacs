state: done
started: 2026-12-23 17:00 UTC
heartbeat: 2026-12-23 17:11 UTC
by: suz2suUv
outputs: claude/native-fill-close bdaa7f1a0, draft PR 765

## Resume

2026-12-23 17:07 UTC: line doc pushed (bdaa7f1a0). Running: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/NATIVE-FILL-CLOSE-FIX/gate.log. Next: commit log, draft PR into claude/release-v0, ledger done.
2026-12-23 17:07 UTC: 8eaef17f9 on claude/native-fill-close: fix + test (fails 10/10 on release-v0 code and both mutants, 0/20 on fix). Next: line doc native.md, gate, draft PR into claude/release-v0, done.
2026-12-23 17:00 UTC: claimed. Next: the brief.

## Result

Done. `claude/native-fill-close` at `bdaa7f1a0`, draft PR 765 into `claude/release-v0`, not merged; NATIVE-FILL-CLOSE-FIX-REVIEW is next.
Fix: `Session::close` is async and awaits `Endpoint::wait_idle()`, at most 1 s; `native-fill`'s work moved into `fill`, and `main` closes the session on every exit, the error path included. Nothing added beside it: one close, the same for `view.rs` and `window.rs`.
Test `client/native/tests/exit.rs`: the real binary, eight fills against a one-place server, a dial within 1 s of each exit.
*Measured* (cloud container, loopback, fixture `us_cine_smoke`, 3 frames, `--fill 0-2`, debug build): one fill per run lost the close 14/20 on `claude/release-v0`'s code and 16/20 without the wait; with eight fills, 10/10 runs failed on `claude/release-v0`'s code, on the no-wait mutant and on a dropped-session mutant; 0/20 failed on the fix. Nothing measured over a lossy or long path.
Gate: native and lab parts green (`--quick --no-browser`); the product part was not run (it needs the WASM transport build: wasm-pack and the wasm32 target are not in this container); the line-doc size and comment budget, run by hand, pass. CI's gate on PR 765 is to be read.
For the owner: when the native test client finished, it usually quit before telling the server it was leaving, so the server kept its seat and memory for half a minute. It now says goodbye and waits up to a second for that to go out. A test proves it by running the client eight times against a server with room for one.
