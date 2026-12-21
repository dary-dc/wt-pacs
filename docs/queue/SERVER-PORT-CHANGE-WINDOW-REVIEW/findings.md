# PR 589 (`claude/server-port-change-window` cb9cb82ca), blind review, 2026-12-21

No blocker. Merge-ready; the merge commit `7ace2abb4` (`--no-ff` onto `claude/release-v0` aa8e4958e, no conflict) and a
docs commit on top wait on `claude/server-port-change-window-review`: the push to `claude/release-v0` was refused here.

## What was re-run (measured, loopback, one container without IPv6, dual-stack emulated by the PR's DualStackView, Cubic)

* The two tests on the PR branch, 5 runs: pass 5 of 5. IPv4 socket kept the window 5/5 (e.g. 568 346 -> 568 346); dual-stack
  kept 5/5 (401 172 -> 401 172 ... 2 224 150 -> 2 224 150). Rows: `pr-run1..5.txt`.
* The control (the patch's line reverted to quinn's), 5 runs: port-only test fails 5 of 5 on the dual-stack socket only
  (e.g. 1 213 961 -> 12 000), after the IPv4 socket passed in the same run. Rows: `mut-R0-no-fix*.txt`.

## The fix, read line by line

* quinn-proto 0.11.19 `migrate()` (source, the built copy): the patch replaces `remote.is_ipv4() && remote.ip() ==
  self.path.remote.ip()` with the same test on `to_canonical()` of both. `IpAddr::to_canonical` unmaps `::ffff:a.b.c.d`
  only (not the deprecated IPv4-compatible form), so a real IPv6 peer is unchanged: still reset, as upstream chose.
* quinn-udp 0.5.16 `decode_recv` passes an `AF_INET6` source through as `SocketAddr::V6` (source): the cause holds on a
  real `[::]` socket; quinn-proto upstream `main` (fetched 2026-12-21) still has the unpatched line.
* RFC 9000 §9.4 permits keeping state on a port-only change; the patch changes nothing for a new IP (second test).

## Mutants of my own (`mut.sh`; each a rebuild and both tests)

| mutant | result |
| --- | --- |
| R1 canonicalise the new address only | killed: dual-stack port-only test |
| R2 drop the `is_ipv4()` term (an IPv6 peer's port-only change kept too) | **survived** |
| R3 keep on an unchanged port instead of an unchanged IP | killed: IPv4 port-only test |
| R4 the emulation stops mapping received addresses | killed: DualStackView's send panics |

## Findings

* m1 (R2): nothing pins that an IPv6 peer's port-only change still resets; no IPv6 in this container. Belongs with the
  owed real-`[::]` run in `docs/transport/evidence/port-only-change.md` (an IPv6 client on `::1` added to that run).
* n1: the brief's measured line for `migration-mechanics.md` §3 is not placed (that file is on PR 579's branch only); it
  is written in the fixing row's status file for PR 579.
* n2: `design.md`'s Decided row said "review owed"; updated on the review branch.

## Gate on the merged tree `7ace2abb4`

`scripts/gate.sh --brief` stops at prerequisites (`gate.log`): the WASM client is not built and the container has no
wasm32 target (installing is not allowed a worker). Run by hand instead (`hand-gate.txt`), all pass: comment budget,
line-doc size, personal paths, the three crate patches' `--check`, the lab arms' patches, server notices, `series-server`
tests (default and telemetry), `native-client`, `carrier`, `sender`, and the two `cargo check` variants. The link check
reports 3 misses in files this PR does not touch (pre-existing locally; CI's gate is green on the base aa8e4958e). Not
run: client bundles and tests, browser, ingest, deploy audit, decoders. CI's gate runs on the merge once it is pushed.
