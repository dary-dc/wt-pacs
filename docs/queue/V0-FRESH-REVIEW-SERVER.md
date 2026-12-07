# V0-FRESH-REVIEW-SERVER

state: done
by: promo-V0-FRESH-REVIEW-SERVER
read: `git diff origin/main...origin/claude/release-v0 -- server/`, release-v0 `60dc748e1`, main at the merge base. Twelve files: `transport/admission.rs`,
`transport/origin.rs`, `transport/server.rs` (accept loop, ALPN routing, origin check), `transport/websocket.rs`, `bin/series-probe.rs`, `tests/probe.rs`,
`dev-server.py`, `Cargo.toml`, `lib.rs`, `mod.rs`, `README.md`. Read blind: no `docs/queue/RELEASE-*` file opened.

No blocker found. Two minors, both front-door rules that hold for the deployment they were written for and leak in another; two nits.
None tested by a failing test (product code read-only, no cargo build in the window); each is a trace against the code at the lines named.

## Findings

### m1 (minor, plausible): the default origin rule trusts the authority the page chose, so DNS rebinding passes it in the hash-pinned mode

`server/src/transport/origin.rs:27-29`: `Origins::SameHost` admits when the `Origin`'s host equals the request's `:authority` (WebTransport) or
`Host` (WebSocket). Both are the name the page dialled, which the page's author picks; nothing ties it to a name the server is known by.
Trace, minted-certificate mode (no domain, the page dials with `serverCertificateHashes`, as on a laptop or a LAN host):
1. A victim on the server's LAN opens `http://a.attacker.example:8765/`; its DNS is rebound to the server's LAN address. nginx answers any `Host`
   (`deploy/nginx/wt-pacs.conf.template` `server_name _;`), so the page's same-origin `fetch("/wt/dev-transport.json")` reads `cert_sha256` and sends it out.
2. A second attacker page, `https://b.attacker.example/` (a secure context, its own certificate), rebinds `b.attacker.example` to the server and calls
   `new WebTransport("https://b.attacker.example:4433/", {serverCertificateHashes: [the hash]})`. The browser sends `Origin: https://b.attacker.example`,
   `:authority b.attacker.example:4433`; `host()` of both is `b.attacker.example`, so `admit` returns true and the series is served to the attacker's page.
Not reached in the deployment with a CA certificate: the browser checks the certificate against `b.attacker.example` and fails, and hashes need a
certificate of 14 days or less. Not measured: whether Chromium 158's Local Network Access prompt fires for a WebTransport dial to a rebound private
address (it would put a prompt in front of step 2). Verified by reading `admit` and `host()` with the two inputs above; `docs/WIRE.md` §Which pages may
dial does not name rebinding. A rule that compares against the names the server serves (the `WT_URL` host, the certificate's SANs) closes it; the choice is the coordinator's.

### m2 (minor, plausible, not verified here): the per-address bound counts the address the socket sees, which a NAT-ing port forward makes one for everyone

`server/src/transport/admission.rs:62-68` and `server/src/transport/server.rs:134-142` key every session on `incoming.remote_address()`;
`websocket.rs` on the TCP peer. Where the publisher rewrites source addresses, every client is one key: the bound becomes 64 sessions for the whole
server, and from 32 every new QUIC dial pays a Retry round trip (`crowded`). `deploy/README.md` §With podman, rootless runs `compose.yml` without
`compose.host.yml`; rootless podman's default port forwarder (rootlessport) is documented, from memory and not re-read here, to replace the source
address with one inside the container's namespace. Docker's DNAT keeps it, and `compose.host.yml` (the internet deployment) binds the host's socket,
so neither is affected. To verify: under rootless `podman-compose -f compose.yml`, log `peer` for two clients on different hosts. `docs/WIRE.md`
§How many sessions a server admits names NAT households, not the server's own port forward.

### n1 (nit): the healthcheck fails at capacity, so a watcher restarting unhealthy servers would drop every session at the busiest moment

`server/src/transport/server.rs:134-142`: the admission check runs before the handshake, so it cannot know the ALPN and refuses `series-probe`
(`server/src/bin/series-probe.rs`) like any dial once 1024 sessions are open, or once the probe's own address (loopback, or `PUBLISH_ADDR`) holds 64.
The probe then exits 1 with a refused handshake. Nothing restarts an unhealthy container today; `deploy/README.md` §Health proposes three watchers,
and any of them would restart a full server, dropping its 1024 sessions. Verified by trace: `admit` returns `None` when `in_all >= max_sessions`
regardless of who dials; the probe's `connect_with` then resolves to `ConnectionClosed(CONNECTION_REFUSED)`, as
`one_session_past_the_bound_is_refused_on_either_carrier` shows for a WebTransport dial.

### n2 (nit, docs): "each line cost its sender a round trip" does not hold for a replayed Retry token

`docs/WIRE.md` §How many sessions a server admits: "only a dial whose address is proved is refused, so each line cost its sender a round trip".
quinn-proto 0.11.19 `token.rs` `IncomingToken::from_header`: a Retry token is checked for its address (IP and port) and its 15 s lifetime
(`config/mod.rs` `retry_token_lifetime`), with no replay log (only the NEW_TOKEN `Validation` branch calls `check_and_insert`). So a client that
got one Retry can send fresh Initials carrying the same token from the same port for 15 s, each `remote_address_validated()`, each refused and
logged at `info` (`server.rs:139`) with no round trip. The address is still genuinely proved, so the bound holds; only the log-cost claim is wrong.
Per-connection `warn` lines on the WebSocket's failed handshakes predate the release, so the log volume is not new in kind.

## Read and found sound

* `incoming.retry().expect(..)` (`server.rs:135`) cannot panic: quinn-proto 0.11.19 documents and implements "If `remote_address_validated()` is false,
  `may_retry()` is guaranteed to be true" (`validated` is false only with `retry_src_cid` None, `token.rs`).
* `Admitted`'s `Drop` gives back both counts; the place lives in the spawned task, so a panic unwinding it gives it back too. `crowded` then `admit`
  are not atomic, but QUIC's are called from the one accept loop; the WebSocket path calls only `admit`.
* An IPv4-mapped address keys as itself (`to_canonical`), an IPv6 one by its /64.
* The WebSocket origin refusal answers 403 before the upgrade and returns `Ok(())` without a warn; the refused TCP connection past the bound is dropped before TLS.
* `parse_origin` refuses paths and default ports; it takes `https://h:` and `https://u@h`, which no browser sends, so a listed one never matches (harmless).
* `series-probe` trusts exactly the served leaf, TLS 1.3, and dials the loopback of the family for an unspecified `--addr`; `PROBE_ALPN` is answered by
  a close after the handshake, with no store opened.
* `dev-server.py` admits visit reports of schema 1 and 2 only, the 4 KiB cap and the control-character filter unchanged.

heartbeat: 2026-12-07 23:20 UTC done; also read `server/tests/probe.rs` (the server child is SIGCONT-ed and killed in `Drop`, so a failed assertion leaves no stopped process) and `deploy/server-start.sh` (minted mode publishes `cert_sha256` in `dev-transport.json`, the precondition of m1). Nothing unread in `server/`.
