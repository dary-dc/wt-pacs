# FILL-FRAMES-ARRIVAL-TEST-HELD: counts (2026-12-28, this container, 4 cores, debug build)

`claude/fill-frames-sent-twice` `029e9c79e6` (test) and `07a29782eb` (line doc); PR 1090. All *measured* here; times not quoted.

Why (a) was not taken (*read*): `FramePipeline::serve` reads a frame, then writes it, one frame a step. With a window two
frames wide the loop is held in frame 2's write, but frame 2's read lies between frame 1's write and that write: the same
race one frame later.

Taken (b): `link::written` notes `Begun(frame)` when `send_frame` starts a write (test-only, beside the existing
`Written(frame, ask)`); the test sends the ask once it has seen `Begun(1)`. From that note the loop is inside frame 1's
write, which the one-frame window holds while the server's datagrams are dropped. Precondition assertion kept.

| tree | runs | parallel | result |
| --- | --- | --- | --- |
| before, `f5b937970b` (test alone) | 48 | 6 | 3 fail "not held writing frame 1", 45 ok |
| before, `f5b937970b` (test alone) | 96 | 12 | 2 fail "not held", 94 ok |
| fix, `029e9c79e6` (test alone) | 50 | 6 | 50 ok |
| fix (test alone) | 96 | 12 | 96 ok |
| fix, the four `an_ask` tests | 20 | 1 | 20 ok |
| fix, the four `an_ask` tests | 20 | 6 | 20 ok |
| `7116106679`'s server + the tip's tests (`tests-on-parent.diff`) + this change | 10 | 6 | 10 fail "frame 0 carried 2 times" |
| `7116106679` likewise: the delivered and stopped tests | 3 | 1 | 3 ok |
| tip with `fills.ask_arrived` not called (no arrival mark) | 10 | 6 | 10 fail "frame 0 carried 2 times" |

`cargo test -p series-server`: 196 passed; `--features telemetry`: 202 passed; `--features lab-levers --tests` checks;
both again on the scratch merge onto `claude/iphone-scheme-check-stall` (`349fd91c26`, no conflict); comment budget ok;
line docs within 12 288 B. `scripts/gate.sh --quick --no-browser` stops at its prerequisites (no WASM build here): the
gate did not run whole (`gate.log`); CI not read.

Limits: one container, debug build, loopback; the parallel load is other copies of the same test.
