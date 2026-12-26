# CLEAN-UPS-OF-THREE-REVIEW: findings

*Blind review, 2026-12-26.* This session wrote none of the work. It read `claude/clean-ups-of-three` at `ecab3babe`
against its parent, `claude/release-v0` `2c2fc1849`, and against the brief and plan in `docs/queue/CLEAN-UPS-OF-THREE.md`.
It opened no pull request and merged nothing. The contract and browser steps were not run, and CI's gate is owed.

## Verdict

**No blocker. Ready to merge: `claude/clean-ups-of-three`, `ecab3babe`**, once CI's gate is green on the draft PR the
owner opens. That run is the first to cover the contract (`client/contract/run.mjs`, `run_browser.sh`) and the
viewer's browser checks on this tree. Here, `run.mjs` stops at "transport-wasm is not built" on the parent and the
change alike: wasm-pack is not in this container, and was not installed. The range pass stays where it is until the
owner chooses (record m0 below).

## What was rerun (*measured*, this container, x86_64 Linux)

* `cargo test -p fod -p series-server`: fod 7 tests and server 192 tests (4 ignored) green, as the worker said.
* **The new wire test, mutated twice** (`an_end_stream_ends_its_session_and_the_server_serves_the_next`):
  (a) `end_stream` taken as a no-op again (`FodMsg::EndStream` restored and forwarded as `Continue`): the test fails
  at `server.rs:3040` ("the end_stream's session went on"). (b) A session that ends in error closes the endpoint:
  the next dial is refused and the test fails. Both of the test's claims are caught. The WebSocket path calls the
  same `forward` (`websocket.rs:285`), so an `end_stream` there should end the same way (*read*, not run).
* `cargo check --workspace --all-targets` (except `from-parser`, whose build script cannot run here), plus
  `lab/switch-client` and `lab/window-harness`: no error. No code left names `EndStream`, `end_stream` or
  `endStream`, apart from the new tests and aioquic's own `end_stream=` parameter (`git grep`).
* `client/transport/ts/build.sh` rebuilds `dist/session.js` to its new pin (`sha256sum -c` OK).
* Node suites green: `ts/test/run.mjs`, the telemetry tests (`test/run.mjs`, `session.mjs`), and `htj2k.test.mjs`,
  `downloader.test.mjs`, `consumer.test.mjs`, `controller.test.mjs`, `window.test.mjs`, `view-worker.test.mjs`,
  `view.test.mjs` and `one-port.test.mjs`. `scripts/comment_budget.sh` exits 0.
* **The painter-start run, recomputed.** I downloaded run 51942971326's artifact. Its `rows.jsonl` is byte-identical
  to the ledger copy (60 rows). `read.py` and my own order statistics reproduce every number in the
  `painter-start.md` table: the medians, the 4th and 12th of 15, and the slower-in counts. The protocol commit
  `22efae1f7` was pushed at 11:41:02, before both runs. The first run, at 11:41:08, failed before any rows, at
  numpy. The counted run started at 11:44:57 on `15c589ce7`, where only the series step had changed.
  `commits.txt` shows the arms were `2c2fc1849` and `cb08329de`, and that they differ only in `view-worker.js`.

## Read

* **Item 2 (the GL start)** is right. `join` dials nothing (`consumer.js:87`), and the port's `onmessage` is set
  in the constructor before `startPainter` runs. So the direct call delays no dial, and messages that arrive
  meanwhile wait in the queue. `startPainter` still awaits `settling`. The claim stays within its fixtures.
* **Item 3 (`end_stream`)** covers every part on review m2's list: both transports' methods, the parser, `wire.ts`,
  the fakes, `fetch-session.ts` and `server/README.md`. Of the contract's three uses, two clauses
  (`cancellable`, `endStreamIsAPromise`) are removed, and the third (`pushedFill`) loses its `endStream` tail. The
  server's planner tests that only exercised `EndStream` went with it. `forward`'s test now queues `EndSession`
  in its place, a fair substitute for "a fill cancelled before its first frame".
* **m0 (item 1 stopped)**: `docs/queue/CLEAN-UPS-OF-THREE/range-pass.md` is right. `dispatch-rig.ts` runs the
  package arm in `realDecoders` (3 checks) and in `aFrameCarriesItsDecodersRangeOrItsOwn`. Stopping was the brief's
  rule, and the owner's options (a) to (c) stand.

## Minor (none blocks)

* **m1.** `docs/ARCHITECTURE.md` §Capabilities, the row "a fill cancelled mid-way": both columns still cite
  `cancellable`, and the first also cites server `end_stream_stops_a_fill_on_the_wire`, as if they were proofs
  today. The 2026-12-26 sentence above the table says both went, but the row still reads as current. Mark the
  removed names in the row, or say what proves the capability now. The capability is now "any other ask ends a
  fill", which the downloader's dispatch checks and `a_data_request_during_a_fill_ends_it_and_is_served_next` cover.
* **m2.** `docs/client/design.md` has no line for the new evidence file `painter-start.md`. Under CLAUDE.md
  §Keeping it true, the result changes one line of `design.md`: a *Decided* row (the painter started at connect,
  2026-12-26, a tie) linking to it.
* **n1.** `planner.rs:118-125`: since `take_while` now admits only `Command::Frame`, the `filter_map`'s `_ => None`
  arm can never run. `map_while(|a| match a { Command::Frame(f) => Some(*f), _ => None }).filter(...)` says the same
  thing once.
* **n2.** `.github/workflows/painter-start.yml` fires only on pushes to `claude/clean-ups-of-three`. Merged into
  `claude/release-v0`, it is a workflow that never runs. The owner may want it kept as the protocol's record, or
  left out of the merge.
* **n3.** The raw-rows link in `painter-start.md` names the queue row, which CLAUDE.md §Names puts outside `docs/`.
  52 files in `docs/` on `claude/release-v0` already link `work-ledger:docs/queue/<ROW>` the same way, so this is
  the project's existing practice and is noted only.

Not done by this row: no line doc was updated, because this row has no output branch of its own and pushes to no
one else's.

## For the owner, in plain words

I checked the two finished clean-ups and found nothing that stops them. They can be merged once the usual automatic
checks pass on the pull request you open. Those checks have not run yet, and this machine could not run the part
that needs the WebAssembly build.

Drawing surface: the viewer now creates it as soon as it connects, not one step later. The reason for the delay was
already gone. I recomputed the timing run from its raw rows and got the worker's numbers exactly: no difference on
a cloud test machine, as expected.

The "stop the fill" message: it is gone from the server and from both browser clients. If an old page still sends
it, the server ends that page's connection only and carries on serving everyone else. I broke the code in two ways
on purpose, and the new test caught both.

Moving the range check to the lab was rightly stopped, because our own test suite still uses it. That choice is
yours.

Two small documentation fixes would be good before merging: one stale table row, and one missing "decided" line.
