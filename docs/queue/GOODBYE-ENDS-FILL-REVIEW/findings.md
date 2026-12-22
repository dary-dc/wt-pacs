# GOODBYE-ENDS-FILL-REVIEW: findings

Blind review (this session wrote neither the change nor its page) of PR 629, `claude/goodbye-ends-fill` `8e83df669`
over `claude/release-v0` `822bfd511`, against its brief and plan in `docs/queue-measure-2026-12-22.md`. 2026-12-22.

## Verdict

No blocker. **Ready to merge: `claude/goodbye-ends-fill`, `8e83df669`.**

## Code (rerun on one 4-vCPU cloud container)

* The diff is the brief's option (a), the simpler one: `Ok(None) => Command::EndSession` in `forward`, the reader
  stopping after it. Option (b) would carry `try_recv`'s `Disconnected` through the planner's poll; no simpler form found.
* Files changed: `server/src/transport/server.rs`, `server/README.md` (the line the brief asks corrected), the line
  doc. `docs/WIRE.md` holds no line the change makes false. Nothing outside the brief.
* The brief's rule-out, grepped again: no client or lab tool finishes its control stream or closes while still wanting
  a fill. The TS session never closes its control writer (`client/transport/ts/session.ts`), the WebSocket session's
  `close()` is the reader leaving (`ws-session.ts`), the native client closes the connection (`client/native/src/transport.rs`),
  and every lab tool asking `stream_frames` holds its control stream until it closes the connection
  (`lab/disk-access-bench/.../server_ab.rs`, `lab/window-harness/.../{ask_during_fill,fill_load,first_ask}.rs`).
* S22's test now asks frame by frame: its old shape (a fill, then a FIN) is the behaviour the brief removes; its claim
  (frames asked before a goodbye all arrive) is kept.
* Server tests, release: 172 passed, 4 ignored, plus 13 in the other targets; `scripts/comment_budget.sh` ok;
  `node scripts/perf_counts.mjs`: 9 as in the baseline. `scripts/gate.sh --quick --no-browser` stops at prerequisites
  (no WASM pkg: `client/transport/wasm/build.sh` needs a toolchain this container lacks): `gate.log` here. CI's gate does
  not run on this branch (not `claude/release-*`).
* Mutants, each run twice: M1 the line reverted: both new tests fail (2/2). M2 `EndSession` not ending the reader: the
  loop test fails (2/2); the QUIC FIN wire test passes it (the fill still ends), so only the loop test guards the reader.
  M3 the planner ignoring `EndSession`: the loop test fails; the wire test passes, because any ask but a frame already
  clears the fill. Every mutant is caught by at least one test.

## Measurement

* Page `1f945b65f` (16:00:33 UTC) precedes the rows' commit `7ce597a47` (16:05:28); `run.mjs` is in the page's commit.
* The 48 rows are what the page says: 6 rounds × 8 units, in `lab/order.mjs`'s `order(UNITS, round)` (recomputed: equal),
  gesture `stop` only, none failed. The table, its medians, P1 (fix > 1 in 16 of 24 rows), P2, the bytes-read ratios
  (1.36–2.31 / 1.39–2.53 on s164k, 1.50–2.17 on s2500k) and frames sent (50–56 / 6) recompute exactly.
* The claim stays inside the fixtures (synthetic series, one container, loopback, WebSocket, counts) and labels the
  added trace as not pre-registered and its cause as theory.
* Arms: the rows carry no binary identity, and outcome B is also what two copies of one binary give. Rechecked
  (`recheck.md`, pushed before its rows): both arms built here, binaries differ, 2 rounds of the same protocol: the fix
  still reads up to 44 frames after `close()`. Outcome B recurs. Neither arm below its best: both release builds with
  the same features.

## Minor (no action: none costs a reader, the server or the network)

* n1 (theory, not tested): the reader now also stops after an explicit `end_session`, so its receive half is dropped
  during the finishes' grace rather than at the session's end; the peer may see `STOP_SENDING` sooner. No client sends
  `end_session` (`docs/WIRE.md` §A goodbye is not an error).
* n2: `count.mjs` rows name no binary; a later count with arms would be checkable from its rows if each row carried
  the server's sha256. A lab-tool convenience; nothing to fix in the product.
