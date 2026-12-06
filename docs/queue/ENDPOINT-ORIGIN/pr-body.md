ENDPOINT-ORIGIN (queue row, `docs/queue/ENDPOINT-ORIGIN.md` on `claude/work-ledger`). Draft, not for merge: RELEASE-V0-GATHER carries it once reviewed.

## What it changes

`handle_incoming` and `websocket::session` read the session request's `Origin` before anything else:

| `Origin` | default | with `--allow-origin ORIGIN` (repeatable) |
| --- | --- | --- |
| absent (not a browser: the native client, the lab's clients) | admitted | admitted |
| a page on the host the session dialled, any port or scheme | admitted | admitted only if listed |
| a listed origin | — | admitted |
| anything else, `null` included | 403 | 403 |

The host is the WebTransport request's `:authority`, or the upgrade's `Host`, so the deploy needs no setting (`https://DOMAIN` dials `DOMAIN:4433`). A refusal is logged at WARN with the origin and the authority.

**Adds**: `server/src/transport/origin.rs` (about 40 lines of code), one flag, the check on both wires, `docs/WIRE.md` §Which pages may dial, a line in `deploy/README.md` §What goes wrong, `lab/origin/` (the browser probe and its rows). **Removes**: nothing.

## Sources (quoted in WIRE.md)

* draft-ietf-webtrans-http3-17 §3.2: the server "MUST verify the Origin header" and "SHOULD reply with status code 403" when that fails; a browser "MUST" send `Origin`.
* RFC 6455 §4.2.2: refusing an origin, the server "MUST return an appropriate HTTP error code (e.g., 403 Forbidden) and abort the WebSocket handshake"; §4.2.1: no `Origin` "SHOULD NOT be interpreted as coming from a browser client".
* W3C WebTransport (CR Snapshot 2026-07-30): a failed establishment is a `WebTransportError` with source "session" and no status.

## Departure from the brief

The brief asked for "a refusal the page can name". Not done: over WebTransport the page sees no status and, with this `wtransport`, no close code either (measured 2026-10-26, WIRE.md §Refusing a series). Over a WebSocket, naming it would mean accepting the upgrade and then closing with a code, which RFC 6455 §4.2.2 forbids. The server's log names it instead.

## Evidence

* Tests: `transport::origin::tests` (three: the default rule, a list, the flag's parser) and `a_page_from_another_origin_is_refused_on_both_wires` (a real server, both wires, the default and a list). Nine mutants, each killed (`if false` on either wire's check, no `Origin` refused, any host admitted, the list ignored, IPv6 brackets kept, a prefix match, the parser's path check dropped, the WebSocket accepting after the refusal).
* Measured, headless Chromium 158, one host on loopback with the smoke series and one dial per page and wire: a page on `127.0.0.1:8799` opens on both wires and one on `localhost:8799` gets `WebTransportError` "Opening handshake failed." and WebSocket close 1006. With `--allow-origin http://localhost:8799` the two swap. The parent `972b5fe3b` opened all four. No other browser was run.
* The full server suite is green, and `scripts/gate.sh --quick` at `f35ed571e`: 57 steps, exit 0, the viewer's page checks in headless Chromium among them (the product's own page, admitted by the default), no `origin not allowed` anywhere in its log; skipped by name: what needs `ingest/tools.sh`'s build, nginx, Firefox, lavapipe and the fetched stacks.

## Not covered

`Origin` is not authentication: a program can send any `Origin`, or none. Who may open a series is ACCESS-OPTIONS.

## Fix added (ENDPOINT-ORIGIN-FIX, 2026-12-06)

ENDPOINT-ORIGIN-REVIEW's blocker **B1**: README §Demo's phone (the page at `http://127.0.0.1:8765` over `adb reverse`, both servers dialled at the laptop's address by `DIAL=$LAPTOP_IP scripts/demo-pair.sh`) and `lab/viewer/frame-copy.mjs` (the same path) were refused 403, the page's host not being the dialled one.

* **Fixed where the mismatch is made**, not by widening the server's default: whenever `DIAL` differs from `BIND`, `scripts/demo-pair.sh` passes `--allow-origin` for `http://${BIND}:8765`, `http://127.0.0.1:8765` and `http://localhost:8765` to both servers (a list replaces the same-host default). With `DIAL` equal to `BIND` (the laptop alone, or the phone without adb) nothing is passed and the default holds. `frame-copy.mjs` starts its pair through the script, so it is covered too; the repository's other browser harnesses serve and dial `127.0.0.1` alike (searched: no page on `localhost` and no `wt_url` on another host in `lab/`, `scripts/`, `client/viewer/`).
* **Test first**: `scripts/demo-pair_test.sh` (in the gate) asserts, under `DIAL=10.9.8.7`, that both servers' command lines carry the two loopback origins. It failed before the fix (four `FAIL` lines, `a20f02c6f`) and fails again with `localhost` dropped from the list (mutant).
* **Reproduced as the review did** (*measured*, release build, one container, loopback, `us_cine_smoke`, raw TLS WebSocket upgrades to a server started with the script's arguments plus `--websocket`, 127.0.0.2 standing in for the laptop): `DIAL=127.0.0.2`: Origin `http://127.0.0.1:8765` → 101, `http://localhost:8765` → 101, `http://127.0.0.2:8765` → 403, `https://evil.example` → 403. `DIAL=BIND=127.0.0.1`: `http://127.0.0.1:8765` → 101, the other three → 403. WebTransport reads `:authority` through the same function (*derived*, not run on a phone).
* **m1**: the end-to-end test's doc comment now says the WebTransport refusal's status is not checked, since `wtransport`'s `SessionRejected` carries none. **m2**: `--allow-origin` refuses a scheme's default port (`https://h:443`, `http://[::1]:80`), with a test case, mutated. **m3**: the list is no longer lowercased at start; `admit`'s case-insensitive compare is the one (the uppercase test case fails when it is made exact).
* Server suite green (157 + 7 + 1); comment budget ok; `scripts/gate.sh --quick` at `f865dfd5f`: 57 steps, exit 0, no `origin not allowed` in its log; skipped by name as before (ingest/tools.sh's build, nginx, Firefox, lavapipe, the fetched stacks, the decoders' rebuild).
