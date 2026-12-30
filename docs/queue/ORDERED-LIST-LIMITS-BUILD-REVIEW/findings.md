# ORDERED-LIST-LIMITS-BUILD-REVIEW: findings

Blind review, 2026-12-30, of `claude/ordered-list` at `2b7c5af0da` (PR 1101, draft into `claude/release-v0`), the work of
ORDERED-LIST-LIMITS-BUILD from `a974573ffc`. This session wrote none of it, nor either of the two pages it builds.

**Verdict: ready for the trial: `claude/ordered-list`, `2b7c5af0da`.** No blocker; three minors, none needing a fix row.

## What was checked (measured, one cloud container, 2026-12-30)

* **Scope.** `8d7b79a5be` against `LIST-MESSAGES-UNDER-OVERLOAD/way.diff` applied to `36a13101a6`: the same 240 added and
  20 removed lines, line for line. `2554dd1197` is LIST-UNDER-WAY-LIMIT §6's proposal and nothing more: `UNDER_WAY` 2 MiB
  as quinn's send window under `--shallow-send-buffer` only, `--send-window-bytes` overriding it, and the body in 64 KiB
  `Bytes::slice` pieces (`link.rs` `pieces`). `25e5f66c51` and `2b7c5af0da` touch only the line doc. The diff's lines
  agree with the result's count: 372 code lines added and 54 removed (product +130 −19, test +242 −35).
* **Off by default.** Without the shallow buffer, `send_window()` is the lab lever or `None` (quinn's own window), and
  `pieces` gives `[head, body]` as before. The WebSocket is untouched.
* **quinn's count, read from quinn-proto 0.11.19's source** (`connection/send_buffer.rs`, as the build patched it):
  `buffered()` is `unacked_len + front_trimmed`, and `front_trimmed` returns to 0 only when `ack` pops a whole segment
  (`self.unacked_segments.pop_front(); self.front_trimmed = 0;`). `write_limit` (`streams/state.rs:847`) is
  `.min(self.send_window.saturating_sub(self.buffered_data))`. So a written chunk counts until it is acknowledged
  whole, which is what `list_model.rs` models (a chunk freed a round trip after its last byte).
* **The claims, rerun.** `cargo test -p series-server --lib`: 228 passed, 5 ignored. CI on `2b7c5af0da` (read): gate
  product, lab and native, deploy, parts and gate-passed all succeeded.
* **Mutants, redone, each alone and reverted** (`mutants.py`, `mutants.log`), against the transport tests:
  M1, the body whole under the shallow buffer: the pieces' unit test and the model fail.
  M2, no window under the shallow buffer: the tuning unit test and the model fail.
  M3, 1 MiB pieces: the model fails. M4, an 8 MiB window: the model fails (see m2).
  M5, the last partial piece dropped: the pieces' test, the model and `a_want_is_served_once...` fail.
  M6, pieces with the switch off: the pieces' test fails. M7, the model's links past the window: the model fails.
  M8, the model ignoring the window on a write: the model fails.
* **Simpler form, looked for.** Threading `shallow` into `write_frame` is the least that keeps today's writes byte
  for byte with the switch off. Always writing pieces would leave the bytes on the wire unchanged, but it would change
  the off path's writes. No simpler form was found.

## Minors (no fix row)

* **m1. The model's window check cannot fail from a product change.** `write_chunk` takes
  `left.min(self.window - self.under_way)` itself, so `under_way > window` is reached only when the model is broken
  (M8). What holds the window in the product is quinn, given the window by `send_window()`, and that is checked by
  `the_shallow_buffer_holds_what_is_under_way_to_its_window`. The check that does test the product is the idle check:
  M1, M3 and M7 trip it. The test's doc could say that the window check guards the model.
* **m2. The model test pins no window size, and its floor of writes is narrow.** With `UNDER_WAY` at 4 MiB (the other
  size still open, which the trial can set with `--send-window-bytes`) or 8 MiB, the test fails only on
  `writes > enough`: seed 15, 4.8 MB frames, 5 writes, 0 broken. M4 is therefore killed by the count, not by a promise.
  At 4 MiB no promise broke on any of the 16 visits.
* **m3. WIRE.md §The list, the shallow buffer's line:** "a message arriving is taken in the meantime" is true of the L
  wait only. While a frame's pieces wait on the window inside `write_frame`, the loop takes no message. Nothing is lost:
  the newest list waits beside the channel (`asks.rs`), and the frame chosen next is chosen from it. But an ask by name
  begins only after the frame being handed over is entirely in quinn's buffer. That is about the frame's size less the
  window: on 4.8 MB frames, about 2.8 MB of acknowledgements. This is **theory**, read from the code, and not timed here.
  The trial's jumps on 4.8 MB frames are where it would show.

## Fixtures and limits

Read and run in one cloud container. The model is `list_model.rs`: a pretend link of 8 to 100 Mbit/s, round trips of
10 to 310 ms with the rate capped so the window fills it, no loss, paused tokio time, no QUIC, no disk, no browser. The
quinn source read is 0.11.19 as the build patched it. Its one patch to these files,
`unsent-stream-bytes`, adds only accessors (`unsent_len`, `unsent_bytes`) and changes neither `ack`, `buffered` nor `write_limit`. Nothing was timed, `scripts/gate.sh` was not run here (CI's gate was read), and no
code was pushed.
