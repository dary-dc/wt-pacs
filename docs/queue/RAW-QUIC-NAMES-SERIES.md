state: started
started: 2026-12-26 06:13 UTC
heartbeat: 2026-12-26 06:20 UTC
by: fwEC49NT
outputs: claude/raw-quic-series 424445bfd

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
