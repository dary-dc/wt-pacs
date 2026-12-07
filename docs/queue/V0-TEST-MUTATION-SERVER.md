# V0-TEST-MUTATION-SERVER

state: done
by: promo-V0-TEST-MUTATION-SERVER

Each mutant ran in a scratch worktree of `origin/claude/release-v0` (`cargo test -j 2 --lib`, filtered to the
module's tests unless said otherwise). The release's own tests are unchanged; a survivor names a test gap, not a
product bug. The fixture is the repo's unit and loopback tests; no device, no fixture data.

## Survivors

**S1 (minor) `server/src/transport/admission.rs:80` — the release's tests never check that a client's entry leaves
the map.** Mutant: `if *from_client == 0 {` → `if false {` (zero-count entries kept forever). All 4 admission tests
pass. Under it, every distinct client address (each IPv4, each IPv6 /64) leaves a `HashMap` entry behind, so a
server's memory grows with every client it has ever seen; behaviour is otherwise unchanged, since 0 reads as absent.
A test that admits and drops from N addresses and checks `by_client.is_empty()` (or its len) kills it.

**S2 (nit) `server/src/transport/origin.rs:46` — `?` and `#` in an `--allow-origin` value are not tested on their
own.** Mutant: `host_port.contains(['/', '?', '#'])` → `host_port.contains('/')`. All origin tests pass: the only
`?` case, `https://h/?x`, also has a `/`. Under it `--allow-origin https://h?x` or `https://h#x` is taken, a value
no browser ever sends, so the operator's page is refused with no start-up error. Adding `https://h?x` and
`https://h#x` to the `bad` list kills it.

**S3 (nit) `server/src/transport/origin.rs:53` — an upper-case scheme with its default port is not tested.**
Mutant: `scheme.to_ascii_lowercase().as_str()` → `scheme`. All origin tests pass. Under it
`--allow-origin HTTPS://h:443` is taken; a browser sends `https://h`, which the list compares case-blind but with
the port, so the page is refused with no start-up error. Adding `HTTPS://h:443` to the `bad` list kills it.

**S4 (nit) `server/src/bin/series-probe.rs` (`if args.addr.is_ipv6()`) — the probe's IPv6 branch is never run.**
Mutant: `if args.addr.is_ipv6() {` → `if false {` (an IPv6 `--addr` binds and dials IPv4). All 5 `tests/probe.rs`
tests pass: every test dials `127.0.0.x` or `0.0.0.0`. Under it `series-probe --addr [::1]:4433` fails against a live
server, so a healthcheck never passes. Reach today is small: `deploy/compose.host.yml:9,15` writes
`${PUBLISH_ADDR}:4433`, which only parses for IPv4, so only a hand-written IPv6 `--addr` takes this branch. A test
binding `::1` and probing `[::1]:<port>` kills it.

**S5 (nit) `server/src/transport/websocket.rs:163` — that a refused origin ends quietly is not tested.** Mutant:
`Err(_) if refused => return Ok(()),` → `Err(_) if false => ...`. All 108 `transport::` tests pass, including
`a_page_from_another_origin_is_refused_on_both_wires` (the client still sees 403). Under it each refused upgrade also
reaches the `warn!(... "WebSocket session ended")` in the accept loop, a second line per refusal besides
`log_origin_refusal`, so a page on another host retrying fills the log twice as fast. A test reading the server's
log after one refused upgrade (as `tests/probe.rs` `a_probe_is_not_logged` does) kills it.

## Killed (the tests hold)

* Control: `crowded`'s `>=` → `>` in all (`admission.rs:57`) — killed by `half_of_either_bound_taken_is_crowded`.
* The Retry branch at `server/src/transport/server.rs:134` made dead (`if false && ...`), whole lib suite — killed by
  `silent_initials_do_not_lock_out_an_honest_dial`.
* The probe's unspecified-address rewrite made dead (`series-probe.rs`, `if false`) — killed by
  `the_probe_reaches_a_server_bound_to_every_address`.
* The server's probe-ALPN branch made dead (`server.rs:328`) — killed by `a_probe_is_not_logged`.
* The WebSocket admission gate bypassed (`websocket.rs:113`, `Some(())`) — killed by
  `one_session_past_the_bound_is_refused_on_either_carrier`.
* `dev-server.py`'s visit-report filter widened to `[0-9]+` and to `[1-9]` — each killed by
  `test_visit_reports_of_schema_1_and_2_kept_and_no_other`.
* Read, not run (each traced to an assertion that fails): `admit`'s `>=` → `>` (third session from one address
  admitted, `admission.rs:114`); the /64 mask shifted by any amount but 64 (`2001:db8:1:2:ffff::9` or
  `2001:db8:1:3::1` cases, `admission.rs:160-161`); `to_canonical` dropped (mapped-address case); `admit` with no
  `Origin` returning false; `eq_ignore_ascii_case` → `==` on either arm (`Viewer.Example.org`, `HTTPS://...` cases);
  the `[v6]` arm of `host` dropped (`[::1]` vs `[::2]`); each of the `scheme`/`host` emptiness and default-port checks
  in `parse_origin` (`://h`, `https://`, `https://h:443`, `http://[::1]:80`); the origin check removed on either wire
  (`a_page_from_another_origin_is_refused_on_both_wires` asserts `SessionRejected` and 403).

Read and found sound, not mutated: a WebSocket `Origin` that is not visible ASCII reads as no `Origin` and is
admitted (`websocket.rs`, `to_str().ok()`); no browser sends one and a non-browser can omit the header anyway, so it
is no hole. A probe connection takes an admission place until it closes, like any dial.

Not covered in the time: the rest of the `server.rs` diff beyond the front door (240 lines), and mutants of
`crowded`/`admit` beyond those listed.

Heartbeat 12-07 23:45 UTC: done; scratch worktree and target removed.
