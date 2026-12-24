# SERVER-TEST-PORTS-REVIEW: findings (2026-12-24)

Blind review of `claude/server-test-ports` at `24da600da` (PR 819, draft into `claude/server-bound-address` at `7145fc00b`,
its merge base, so the merge is a fast-forward). The reviewer wrote none of it.

**Verdict: no blocker. Ready to merge: `claude/server-test-ports`, `24da600da`.**

## Read

* Nothing outside the brief changed: two files, every hunk of `server/src/transport/server.rs` inside `mod tests {` (line 593 on),
  plus two lines of `docs/lines/native.md` (11 639 bytes, under the 12 288 limit). Comment budget ok.
* Every probe and port-only retry is gone from `server/`: no `free_port`, `free_port_for_both`, `until_bound` (nor its own test);
  `dial`, `connect_tcp` and the held-dial test each dial once with their old deadline (5 s, the OS's connect, 2 s). The sleeps left
  in the tests are pacing inside a session (asks, fills, samplers), none a wait for a port (each read at its line).
* `serving` binds with `BoundServer::bind` on `wt_port: 0` and reads the port back before spawning `serve`, so a dial can only
  follow the bind; the stop test does the same through a oneshot from its own runtime. The two tests whose start must fail keep
  `run_server` and hold their own port-0 socket.
* No test's claim weakened; one is stronger. The key-file test used to look after the failure for QUIC's port still free, which a
  bind-then-drop passes; now it holds the UDP port first, so a bind before the key read fails with the bind's error (mutant K).
  The held-dial test keeps its claim (a timeout, not an answer and not an error); it never showed the CONNECT was taken, before or
  now (pre-existing, outside this brief).

## Rerun (measured; behaviour only, no times)

Fixture: a cloud container, x86_64, 4 cores, loopback, `cargo test -p series-server` debug build at `24da600da`.
Three runs each of default (168 passed), telemetry (174), lab-levers (187), lab-classify filtered `classify` (1): all green
(`reruns.txt`). Thirty more runs of the lab-levers library binary: 30 of 30 green, 187 each (`stress.txt`). CI's gate run
51602074861 on `claude/release-server-test-ports` at `24da600da`: parts, product, native, lab, deploy all success. The local gate
was not run: the worker's container stopped at its WASM prerequisite; CI's run is the gate read here.

## Mutants (measured)

| Mutant | Change | Result |
|---|---|---|
| K | `BoundServer::bind` binds UDP `127.0.0.1:wt_port` before reading the key | `a_key_file_without_a_key_fails_the_start_naming_it` fails; **passes on the parent `7145fc00b`** |
| W | WebSocket bound on port 0, not QUIC's port | 12 WebSocket tests fail, `a_server_that_cannot_listen_fails_with_its_own_error` among them |
| H | `hold_sessions` ignored (lab-levers) | `a_held_dial_neither_connects_nor_fails` fails at its assert |

The single dials pass 3×4 feature sets and 30 stress runs with no retry: the brief's "no longer needed" check.

## Minors (no fix row; why)

* **m1 (theory).** `a_server_that_cannot_listen_fails_with_its_own_error` holds the TCP port only; QUIC binds first, so if another
  socket already has that UDP port the test fails with QUIC's bind error. Ephemeral ports are drawn from ~28 000; with tens of
  sockets alive in a test run the chance is of order 0.1 % a run (derived, not measured: 0 in 45 runs). Nothing to do: the only
  remedy without a product change is the probe this row removed.
* **m2 (theory).** The ~12 WebSocket tests now rely on the base row's `--port 0 --websocket` (TCP bound on the UDP-chosen port, no
  retry); a TCP socket already on that port fails the bind with a clear error. Same order of chance per test; the old fixture probed
  both. It is the product's own path for `--port 0`, reviewed with SERVER-BOUND-ADDRESS; a retry in `bind` for a test-only path
  would be one more branch for a rare failure, so nothing is done unless CI shows it.

## For the owner

The server's own tests no longer guess a free port and retry until the server is up: each test starts the server on port 0,
reads the port it got, and dials it once. That removes the race and about 60 lines of retry code. Every test still checks what
it checked before, one checks more, and breaking the server on purpose still fails them. Two very unlikely collisions remain
in principle (another program holding the same port number at that instant); neither has shown up in 45 runs or CI.
