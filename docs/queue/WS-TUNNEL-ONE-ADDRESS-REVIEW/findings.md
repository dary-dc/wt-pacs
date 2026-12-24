# WS-TUNNEL-ONE-ADDRESS-REVIEW: findings (2026-12-24, blind)

Reviewed: PR 792, `claude/ws-tunnel-one-address` `ef73c46ce` (release-v0 `8d8f81d40` merged in), against the brief
(`docs/queue-measure-2026-12-22.md` §WS-TUNNEL-ONE-ADDRESS) and §Reviews. The reviewer wrote none of the work.

## Claims rerun

* CI on `ef73c46ce` (`claude/release-ws-tunnel-one-address`, run 51490333231): deploy, parts, gate (product, lab,
  native) all success. Its deploy log: `one reader: opened=16 refused=0; another reader: opened=1 refused=0; the first
  reader's 17th: opened=0 refused=1`.
* Before, run 51486715382 on `eeab8dcf4` (check alone): `another reader: opened=0 refused=1`, deploy job failure as
  expected. After, run 51488821300 on `6dabeba2c`: `another reader: opened=1 refused=0`, deploy job success (gate
  product and lab red on the telemetry literals, fixed in `ef73c46ce`). Both match `admission.md` §2026-12-24's table.
* Locally (this container, `cargo test --release --lib`): `behind_a_proxy_each_named_reader_is_bounded_by_its_own_address`,
  `a_named_reader_is_ignored_unless_behind_a_proxy`, `a_page_from_another_origin_is_refused_on_both_wires` pass;
  `deploy/compose_test.py` 5 tests OK; `scripts/comment_budget.sh` ok. The full gate was not run here; CI's is read.

## Mutants redone (`websocket.rs`, `compose.yml`)

| mutant | killed by |
| --- | --- |
| M1 behind the proxy, the header never read (no place taken) | behind_a_proxy… (third dial admitted) |
| M2 behind the proxy, the socket's address still counted before TLS | behind_a_proxy… |
| M3 a dial naming no reader admitted (as 0.0.0.0), no 400 | behind_a_proxy… |
| M5 the named reader's place dropped at the upgrade | behind_a_proxy… |
| M6 `--websocket-behind-proxy` off in `compose.yml` | `compose_test.py` |
| M7 without the flag, the header counted instead of the socket | a_named_reader… |
| **M4 without the flag, the header counted as well as the socket** | **none: survives** |

## Findings

No blocker. The code is correct as read and as run; the brief's 17-session case holds before and after.

* **m1 (test gap, M4).** `a_named_reader_is_ignored_unless_behind_a_proxy` claims "the socket's address is counted,
  whatever `X-Real-IP` says", but a server that also takes a place for the named address without the flag passes it:
  on a listener a reader dials directly (`exact`, `compose.host.yml`), that reader could then spend its own 16 to fill
  another address's 16. A test with `max_sessions: 2, max_sessions_per_address: 10` and two dials naming one reader,
  both admitted, kills M4 (tried here: green on `ef73c46ce`, red under M4). Fix row appended.
* **n1 (theory unlabelled).** `deploy/README.md` and `admission.md`: behind the proxy "TLS handshakes in flight are
  bounded by nginx's upstream connections rather than by the 256". No `worker_connections` or `max_conns` is set in
  `deploy/nginx/`; the bound is the image's default `worker_connections` per worker, each tunnel using two, and the
  handshake deadline. *Theory*, not measured: label it so and name the default, in the fix row.
* **Simpler form looked for.** The brief's option (2), nginx's address exempt from the per-address bound, also needs
  the server told which peer is nginx (a flag or an address) and lets one reader take all 256; a form with no server
  setting does not exist while the server alone counts places. §Rules' "not with one more flag": the brief's option (1)
  names "a peer it is told is its proxy", so a setting is inherent; the PR names what it adds and moves. Accepted.
* **Nothing outside the brief.** The line doc's trims (`docs/lines/transport.md`) keep it within its size bound;
  everything else is the fix, its check, its tests and docs.

ready to merge: claude/ws-tunnel-one-address, ef73c46cee1cada81635cb33e73fd96b480cf36e
