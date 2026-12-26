# SERVER-TEST-PORT-PAIR-REVIEW: findings

Blind review of PR 946, `claude/server-test-port-pair` `4ced36228` against its base `claude/release-v0` `f238db911`
(by a session that wrote none of it). Brief: "As §Reviews: the forced failure rerun on both commits, the 200 runs read,
nothing else changed."

## Claims rerun

* **The real cause forced on both commits (measured, behaviour).** This container's ephemeral range narrowed to
  40000-40019 and TCP held on the ten even ports (`force.sh` here), then
  `a_websocket_session_of_a_paired_view_reads_the_exact_file` (it binds through `serving`, port 0, `--websocket`) run
  20 times per tree, arms alternating by round (`force.tsv`): **before `f238db911` 8/20 red, after `4ced36228` 0/20
  red**. Every red run names `Address already in use` on `WebSocket listener (TCP) on 127.0.0.1, port N` with N one
  of the held ports (40000, 40002, 40006, 40012, 40016). The author's theory (port 0's free UDP number held on TCP) is
  confirmed on the product path, not only the stand-in test. Fixture: one cloud container, 4 cores, Rust 1.100.1
  (CI uses 1.97.0), a forced range no host has; behaviour only, the 8/20 rate is the forced one, not a gate's.
* **The new test and its mutants.** `a_bind_that_finds_its_port_taken_binds_again` green on `4ced36228`; mutants
  one bind (`1..1`) and never taken (`AddrInUse` read as `NotFound`) both red. `BINDS` 8 to 2 survives (the count is
  not pinned; nothing needs it pinned).
* **The 200 runs read.** Run 51868194282: `push` on `7897d5912` (the protocol page in its tree, so pushed before it),
  success. Its ten artifacts re-downloaded: 400 rows, identical as a set to the committed `runs.tsv`; fails empty;
  each runner 40 rows; before 200 green, after 200 green, mean 19.3 s both; first arm matches `(round + runner) % 2`
  in all 200 rounds, 100 each way. Rule of three: 3/200 = 1.5 %, as derived. Runs 51868083571 (`66535681a`) and
  51870019879 (`4ced36228`) cancelled, as the result says.
* **Server tests and gate.** `cargo test -p series-server --features lab-levers` whole on `4ced36228`: green (lib 213
  passed, 4 ignored). `scripts/gate.sh --parts lab,native --brief` (the parts where the failure was seen): OK in
  169 s, five steps skipped by name for missing tools (`gate.log`). Product part not run here (no `wasm-pack`); CI's gate on
  PR 946: lab and native green; product green too (all three gate parts and deploy green on `4ced36228`).

## Nothing else changed

Six files: the workflow (a push to this branch only, `contents: read`, actions pinned, as §Rules *CI machines*), the
transport line doc (one line), the evidence page and its rows, and `server/src/transport/server.rs`, where the only
change outside `mod tests` is `#[derive(clap::Args, Clone)]` on `ServeConfig`. The product's bind (`run`, line 94) is
untouched.

## Simpler form

Looked for: none simpler. The retry sits in the tests alone (option (a), the brief's simplest); one helper serves the
three binds that take port 0 with `--websocket`; the product gains only `Clone` on a config of plain fields.

## Minors (none blocks)

* **m1** The committed `runs.tsv` is sorted (shard, round, arm), so the run order the protocol interleaves is not in
  the committed rows; it is in the artifacts and recomputable from the workflow's formula. A later page keeps the
  artifacts' order.
* **m2** The new test's `expect("the second bind failed too")` reads wrong when only one bind ran (the one-bind
  mutant prints it); "bound on neither bind" would be true in both cases.
* **m3** The protocol was pre-registered by the worker that ran it; this queue file's rule asks only that it be pushed
  before the first counted run, which it was.

## Verdict

No blocker. Ready to merge: `claude/server-test-port-pair`, `4ced36228` (PR 946), into `claude/release-v0`, by the
merge row; this row merges nothing (Rows: "not merged").
