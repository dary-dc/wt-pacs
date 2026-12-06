state: done
started: 2026-12-06 01:46 UTC
heartbeat: 2026-12-06 02:16 UTC
by: ZExW8XEu
outputs: claude/endpoint-origin at f35ed571e (from claude/release-2026-12-07 at 972b5fe3b), not merged; no PR (refused, below), its body ready in docs/queue/ENDPOINT-ORIGIN/pr-body.md
## Resume

Done 2026-12-06 02:16 UTC. Owed: the draft PR. This session's attempt was refused by its permission check, so nothing was opened. To open it, from any session allowed to:
gh api repos/dary-dc/wt-pacs/pulls -f title="Server: admit a session's Origin on both wires (ENDPOINT-ORIGIN)" -f head=claude/endpoint-origin -f base=claude/release-2026-12-07 -F draft=true -F body=@docs/queue/ENDPOINT-ORIGIN/pr-body.md
ENDPOINT-ORIGIN-REVIEW can read the branch without the PR.

## Result

* **Built** (`claude/endpoint-origin`, 7 commits, +355/-13): `server/src/transport/origin.rs` and the check in `handle_incoming` and `websocket::session`. No `Origin` is admitted, since it means the client is not a browser. An `Origin` whose host is the host the session dialled (`:authority`, or `Host`) is admitted on any port. Anything else gets 403. `--allow-origin ORIGIN` (repeatable) replaces that default with a list. Each refusal is logged at WARN with the origin and the authority. The deploy needs no setting.
* **Sources, quoted** in `docs/WIRE.md` §Which pages may dial: draft-ietf-webtrans-http3-17 §3.2 (MUST verify, SHOULD 403); RFC 6455 §4.2.2 (MUST answer an HTTP error and abort) and §4.2.1 (no `Origin` means not a browser); W3C WebTransport CR 2026-07-30 (a failed establishment is a `WebTransportError` with source "session" and no status).
* **Departure from the brief**: the page cannot name this refusal. Over WebTransport no status or close code reaches it (the second was measured 2026-10-26). Over a WebSocket, naming it means accepting and then closing with a code, which RFC 6455 forbids. The log names it, and `deploy/README.md` §What goes wrong says what to do.
* **Tests**: 3 unit tests and 1 end-to-end test on both wires, with the default and with a list. 9 of 9 mutants killed. The full server suite is green (157 + 8). `scripts/gate.sh --quick` is green at `f35ed571e` (57 steps, exit 0), and its product-page checks in Chromium ran with no refusal logged. Skipped by name: the ingest build, nginx, Firefox, lavapipe, the fetched stacks.
* **Measured** (*measured*: headless Chromium 158, one host on loopback, the smoke series, one dial per page and wire; `lab/origin/`). With the default, a page on 127.0.0.1 opens on both wires. A page on localhost gets "Opening handshake failed." over WebTransport and close 1006 over the WebSocket. `--allow-origin http://localhost:8799` swaps the two. The parent commit opened all four. No other browser was run. Nothing was timed: the check is a string comparison per session, *theory*.
* **What a native or lab client meets**: the raw-QUIC native client is routed by its ALPN before the check. Clients that send no `Origin` are admitted, which covers the Rust tests, the Go and h3 lab clients and `curl`.
* **Removes**: nothing.

**For the owner, in plain words.** A browser lets any website open a WebTransport session or a WebSocket to any server. The browser does not stop that, as it would a normal cross-site request. What the browser does is tell the server which site's page is asking, in the `Origin` header. Until now our server ignored that header. A page on someone else's site could make a visitor's browser read our series and use our bandwidth. Now the server serves a page only if it comes from the same host name the page dialled. In the deployment the page is `https://DOMAIN` and the transport is `DOMAIN:4433`, so nothing has to be configured. A page from another site gets a 403. A different allowed list can be given with `--allow-origin`. Two limits. First, the browser shows the refused page only a generic "handshake failed", so the reason appears only in the server's log. Second, this is not a password. A program that is not a browser can claim any origin. Deciding who may open a series is a separate question, ACCESS-OPTIONS.
