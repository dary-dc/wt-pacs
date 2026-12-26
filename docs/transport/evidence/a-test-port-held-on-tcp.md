# A server test's port held on TCP by another socket: product or test?

## Decision

`cargo test -p series-server --features lab-levers` failed once inside `scripts/gate.sh --parts lab,native` on
`a_websocket_session_of_a_paired_view_reads_the_exact_file`: `bound: WebSocket listener (TCP) on 127.0.0.1, port 35111
... Address already in use (os error 98)`; the same test passed 3 of 3 alone. It decides whether the release's server
tests can fail for a port they did not choose, and where that is fixed:

| outcome | leads to |
| --- | --- |
| the cause is port 0's free UDP number held on TCP, the tests' bind alone | the tests' helper binds again on that error (chosen, the simplest) |
| a product start on a fixed port is affected | the server's own bind changes (not expected: a fixed port's taken TCP is an error to report) |
| the failure is under one in several hundred runs and cannot be forced | left, with the count |

## Protocol (pre-registered 2026-12-26, by the worker that runs it)

* **Reading (theory).** With `wt_port: 0`, `BoundServer::bind` takes a free UDP port for QUIC, then `websocket::bind`
  binds TCP on the same number (`server/src/transport/websocket.rs`); the kernel's choice of a free UDP number knows
  nothing of TCP, so a number another test's TCP socket holds fails the second bind. Every server test binds
  127.0.0.1 with port 0; a production start names its port.
* **Forced (behaviour).** `a_bind_that_finds_its_port_taken_binds_again` holds a TCP port and makes it the first bind's
  port, as port 0's number would be when held; with one bind (the code before) it fails with `Address already in use`,
  with the rebind the second bind on port 0 serves. Mutants: one bind only; the error never read as taken: both red.
* **Predictions.** Before the rebind, red runs are rare on an idle runner (the gate ran other parts beside it) and
  each names `Address already in use` on a WebSocket listener; after it, 200 runs green. *Refuted by:* a red run after
  the rebind naming a taken port, or a red run before it with another cause counted as this one.
* **Runs.** `.github/workflows/server-test-port-pair.yml`: ten standard Linux runners (`ubuntu-24.04`, Rust 1.97.0), each
  20 rounds of the whole `cargo test -p series-server --features lab-levers`, before (`f238db911`) and after in each
  round, the first arm alternating by round and runner. Rows: one per run (runner, round, arm, green or red, ms) and
  every `panicked at`, `FAILED` or `Address already in use` line.

## Results

Not yet run.
