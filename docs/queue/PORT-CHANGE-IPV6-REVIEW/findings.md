# PORT-CHANGE-IPV6-REVIEW: findings (2026-12-22, blind: this session wrote none of PR 609)

Reviewed: `claude/port-change-ipv6` at `517c43bc9` (PR 609, over `claude/server-port-change-window-review`), against the
brief in `docs/queue-measure-2026-12-22.md` §PORT-CHANGE-IPV6 and the file's §Reviews.

## Checks (each measured or read here, unless marked)

* **Scope**: six files, all the brief's: four `#[ignore]`d tests and a three-socket test helper in
  `server/src/transport/server.rs` (tests only), `lab/port-change/run.sh`, `.github/workflows/ipv6-port-change.yml`, the
  evidence §IPv6, one Decided row of `docs/transport/design.md`, the transport line doc. No product code, no patch change.
* **Workflow vs the file's CI rules**: push to its own branch only, `permissions: contents: read`, no secret,
  `persist-credentials: false`, actions pinned by commit (checkout at gate.yml's commit; upload-artifact v4.6.2 by commit).
* **Page before run**: protocol `20f8d682f` (00:31:23) is an ancestor of the run's commit `4a427f523`; run 50935843171
  created 00:31:36. Same push as the workflow, but before the first counted run.
* **Rows recomputed** from `docs/queue/PORT-CHANGE-IPV6/rows/rows.txt`: every cell of the evidence's table as written
  (patched IPv4 port-only kept 5/5, before 3 694 272 to 7 132 980 B; unpatched reset 5/5; the three reset cells reset 5/5
  in both arms; peers `[::ffff:127.0.0.1]`, `[::ffff:127.0.0.2]`, `[::1]`, `[fd00::2]` in all 12 runs each). Mutants as
  stated: keep-ipv6 fails the IPv6 port-only test alone (kept, 3 906 518 B); keep-always fails the other three.
* **Claim inside the fixtures**: one GitHub ubuntu-24.04 runner, loopback, no NAT, Cubic, no time quoted; the IPv6
  port-only reset is stated as quinn's choice with its frequency marked *theory*. Holds.
* **Reruns here** (cloud container, no IPv6): the two IPv4 move tests pass at `517c43bc9`; mutants redone: dropping
  `port-only-mapped` fails `an_ipv4_clients_port_change_keeps_the_congestion_window`, keeping the window always fails
  `an_ipv4_clients_new_address_resets_the_congestion_window`. The four ignored tests, forced here, fail at once on the
  label assertion (no `[::]`), not by hanging.
* **CI gate**: the producing row ran the gate by hand (no WASM build in its container). This review pushed `517c43bc9`
  to `claude/release-port-change-ipv6` (network-change file §Merges); gate run 50945826718: gate and deploy green.
* **Simpler form**: none found. The `Listener` enum replaces a bool because there are now three sockets; `dial_raw_from`
  takes the server's address because an IPv6 client must dial `[::1]`.

## Minor (none blocks)

* m1. Run 50937752587 of the same workflow at `517c43bc9` (fired by the results push) is not named in the evidence. Its
  rows, recomputed here, agree cell for cell (patched 4/4 ×5, unpatched 3/4 ×5, mutants as above). A line under
  Results naming it, or a `paths:` filter on the workflow, would close it.
* m2. The protocol and the workflow went up in one push; "pushed before the first counted run" holds in order and
  time, not as a separate push.

ready to merge: claude/port-change-ipv6, 517c43bc9
