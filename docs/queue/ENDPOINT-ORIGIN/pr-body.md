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
