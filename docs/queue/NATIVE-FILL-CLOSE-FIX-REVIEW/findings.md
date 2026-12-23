# NATIVE-FILL-CLOSE-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/native-fill-close` at `bdaa7f1a0` (draft PR 765 into
`claude/release-v0`), against NATIVE-FILL-CLOSE-FIX's brief in `docs/queue-measure-2026-12-22.md` and its §Reviews, 2026-12-23.

## Reruns (measured)

Fixture: cloud container, loopback, `fixtures/us_cine_smoke/us_cine_smoke.sbnd`, debug build, the branch's own test
`client/native/tests/exit.rs` (eight `native-fill --fill 0-2` runs against a server of one place, a dial within 1 s of
each exit). `cargo test -p native-client --test exit`, runs of the whole test:

| code | failed |
|---|---|
| the fix, `bdaa7f1a0` | 0/20 |
| `claude/release-v0`'s `client/native/src` (the test's own `close().await` made `close()`) | 10/10 |
| mutant: `Session::close` without the `wait_idle` | 10/10 |
| mutant: the `wait_idle` bound cut from 1 s to 0 ms | 0/10 |

The author's claim (10/10 on the parent and the no-wait mutant, 0/20 on the fix) reproduces. Nothing measured over a
lossy or long path; loopback only.

## Blocker

**B1. `lab/window-harness/src/bin/cold_fill.rs:96` no longer closes at all.** It calls `session.close();` on
`native_client::transport::Session`, whose `close` the change made `async fn close(self)`. The call now builds a future
and drops it unpolled, so `connection.close` is never called (*read*; rustc says so when the lab workspace builds:
`warning: unused implementer of Future that must be used … futures do nothing unless you .await`, *run* with
`cd lab && cargo build --locked -p window-harness --bin cold_fill`). `cold_fill` thus behaves as the fix's own
"dropped-session" mutant, which its author measured failing 10/10 (*derived*): the server holds the place to its idle
timeout after every `cold_fill` exit, worse than before the change, where the close was at least asked. The gate's lab
part builds it and passes with the warning, so nothing caught it. The fix's Result ("one close, the same for `view.rs`
and `window.rs`") missed this caller, outside `client/native`.

## Minors (none blocks)

* **m1. The test cannot tell the 1 s bound from none at all.** With `wait_idle` bounded by 0 ms it passes 0/10 failed:
  on loopback the close leaves on the endpoint driver's first turn, which the 0 ms `timeout` already yields. *Theory:*
  the bound caps the exit's wait while the endpoint drains (three PTOs, longer than 1 s on a slow path); the close
  itself leaves at once. The test proves the wait is there, not its length. Stated, nothing to do.
* **m2. The error path's close is untested.** Every fill in `exit.rs` succeeds; a mutant of `main` that closes only on
  `Ok` would pass (*read*, not run). The code closes on both paths as the brief asks.
* **m3. `view.rs` and `window.rs` still return on `?` without closing** (outside this brief, which names `native-fill`).
* **m4. No CI ran on `bdaa7f1a0`**: no workflow triggers on `claude/native-fill-close` (gate runs on `claude/release-*`),
  and neither session ran the gate's product part (no WASM build here). `scripts/gate.sh --quick --no-browser --parts native,lab`
  on `bdaa7f1a0`: GATE OK in 163 s, five steps skipped for missing tools (`gate.log` beside this file).

## Simpler form

Looked for: `fill(&args, &mut Option<Session>)` with the close in `main` is the smallest shape that closes on every
`?` exit; an async close cannot live in `Drop`. Nothing simpler found. Nothing outside the brief changed but the
mechanical `.close().await` at the callers and the moved `Duration` import.

## Verdict

Not ready to merge: B1. Fix row NATIVE-FILL-CLOSE-FIX-2 (one `.await` in `cold_fill.rs`) and its review appended.
