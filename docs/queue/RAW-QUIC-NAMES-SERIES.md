state: done
started: 2026-12-26 06:13 UTC
heartbeat: 2026-12-26 06:21 UTC
by: fwEC49NT
outputs: claude/raw-quic-series, 424445bfd, PR 969

## Plan

Decides: the smallest server change that lets the app's relay open a series; the owner approves.
1. The server today, by line: what a WebTransport session brings (path, `Origin`, `:authority`) and what a raw one
   brings (nothing: `serve_raw` reads `store_for("")`); there is no token today.
2. The ways, simplest first: (a) WebTransport from the relay's Rust, no server change; (b) the first message on a raw
   stream; (c) HTTP/3 with a plain request; (d) the name at the handshake. One table: server lines, what a proxy or
   balancer sees, what the page and its records keep, 0-RTT's replay, how it is refused.
3. Rules out: a sourced hard constraint (a plaintext name, a protocol the server cannot route); for (a), any cost
   that matters (round trips, bytes as sent per byte needed, code the app ships), from the measured wire parity and source.
4. Recommend one, its tests named; if (a), say plainly no server change is owed. Reading only, no product code.

## Resume

2026-12-26 06:20 UTC: page pushed at 424445bfd on claude/raw-quic-series; next: gate (--quick, docs only), draft PR into claude/release-v0, done
2026-12-26 06:13 UTC: claimed. Next: the brief.

## Result

Proposal at `docs/design/raw-quic-series.md`, read only, no product code. Draft PR 969 into claude/release-v0, at 424445bfd.
Recommended: no server change. The app's relay dials the server's WebTransport from its own Rust, with the page's address (series, digest, exact, ask) as the path, the way a browser does. `--raw-quic` stays off.
Ways weighed in one table: (a) WebTransport from Rust, 0 server lines; (b) the first message on a raw stream, about 20 lines (theory) plus a second path in the deployment; (c) a plain HTTP/3 request, hundreds of lines, ruled out on cost (RFC 9114 §6.1); (d) the name in ALPN or SNI, ruled out because Initial packets are not secret (RFC 9001 §5.2, §7).
Cost of (a): time measured as a tie (native-client-wire-parity, 2026-10-28: one 4-vCPU container, 80 ms, 20/50 Mbit, one 13.2 MB series, no phone). Bytes derived: 3 per frame stream (1.00015× on a 20 kB frame), about 300 per session (theory). The relay's added size is not measured: the first check named.
Today there is no token and no 0-RTT (read). Four tests named, each with its mutant.
Gate not run: its prerequisites need the transport WASM, and there is no wasm-pack here (nothing installed). The line-doc size, checked by hand, passes. CI not started.
Nothing to act on until the owner approves. The raw QUIC path (about 40 server lines) then has no planned user; removing it is a protocol removal for the owner, so no row was queued.
For the owner, plainly: a phone app's network part can speak to our server exactly as the browser does, over WebTransport. That works today, is just as fast in the lab, and costs a few bytes per picture. So the server needs no new way to be told which series to send. Owner: approve (a), or ask for (b).
