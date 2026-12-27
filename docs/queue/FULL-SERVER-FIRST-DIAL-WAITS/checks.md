# What ran on `claude/full-server-first-dial-waits` 6be30b17cd (this container)

`scripts/gate.sh --brief` stops at its prerequisites: `client/transport/wasm/pkg/` is missing and the container has no
`wasm-pack` (gate.log here). Nothing installed. Run by hand instead:

* the gate's 51 `node` test steps: all pass but `client/contract/run.mjs`, `client/telemetry/test/run.mjs`,
  `client/telemetry/test/session.mjs`, which stop on the same missing WASM build at the parent `edf816bd5d` too;
* `lab/page-open/stale-port.mjs`: 3 of 3 (fails 2 of 3 against the parent's client, as it should);
* the browser rigs over the TS client: dispatch 287/287, downloader 46/46; with the first dial bounded by `tries` again,
  dispatch fails 2 clauses;
* `downloader.test.mjs`: pass; mutants (the first dial bounded by `tries`; no `unopened`; every failure treated as
  unanswered) fail 4, 2 and the run's timeout;
* type-check (product, contract), comment budget, link check (3 unresolved, the parent's same 3), line docs within
  12 288 bytes after a scratch merge onto `claude/release-next`, `check_lab_absent.sh`, `check_personal_paths.sh`.

Not run: the server's tests (no server change), the decoders' rebuild, the WASM rigs, `run_wire.sh`,
`check_worker_safe.sh` and `check_telemetry_absent.sh` (both need the WASM build). CI did not run on PR 1052 (no check run
on its head).
