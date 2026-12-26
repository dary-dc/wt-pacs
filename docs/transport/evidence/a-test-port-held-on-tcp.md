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

## Results (2026-12-26)

Fixture: `cargo test -p series-server --features lab-levers` whole (the lib's 213 tests and the integration tests), Rust
1.97.0, ten GitHub `ubuntu-24.04` runners, 20 rounds each, both arms in every round (a run's mean 19.3 s in either arm);
loopback only, nothing else running on the runner. Behaviour only: no time here is a reader's. Protocol pushed at
`7897d5912`, the commit the counted run (51868194282) ran; an earlier run at `66535681a`, started before the page, was
cancelled and is not counted.

| commit | what | runs | red |
| --- | --- | --- | --- |
| `f238db911` | before the rebind | 200 | 0 |
| `7897d5912` | the rebind (`9b5eb24c9`) | 200 | 0 |

Raw rows: [`runs.tsv`](a-test-port-held-on-tcp/runs.tsv) (runner, round, arm, green or red, ms);
[`fails.tsv`](a-test-port-held-on-tcp/fails.tsv), empty.

* *Measured (behaviour):* forced, the bind fails with `Address already in use` on one bind and serves on the second;
  both mutants red. On an idle runner the failure did not occur in 200 runs before the rebind.
* *Derived:* 0 in 200 puts the idle rate under about 1.5 % (95 %, the rule of three); it says nothing of the gate, where
  the failure was seen with other parts building and testing beside it, so option (c) is not shown and the rebind stays.
* *Not run here:* `scripts/gate.sh` (this container has no `wasm-pack`); its server steps, run one by one, green.

**Verdict, scope: the server's tests on Linux.** The cause is the tests' port 0 alone (theory, forced in behaviour);
the tests bind again, up to eight times, on `AddrInUse`. The product's bind is unchanged: a named port held on TCP is
still the start's error, as `a_server_that_cannot_listen_fails_with_its_own_error` checks.

*For the owner:* a server test asked the system for any free port, got one free for one kind of traffic (UDP) but held
by another test for the other (TCP), and failed. Only tests ask for "any port", so readers are not affected. The tests
now just ask again; 400 runs on GitHub machines were all green, before and after, so the slip is rare, and now harmless.
