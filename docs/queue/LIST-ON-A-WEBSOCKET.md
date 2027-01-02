state: done
started: 2027-01-02 11:57 UTC
heartbeat: 2027-01-02 12:09 UTC
by: rdZ6PXHj
outputs: claude/work-ledger: docs/queue/LIST-ON-A-WEBSOCKET/page.md and check/ (eaa4e8f577); no branch, no PR

## Plan

Decided: reading of sources and code; nothing merged, no default changed, no lab run. Simplest first, for keeping
unsent bytes shallow (L) and bounding what is under way (W) on the WebSocket's one TCP connection:
(1) nothing (today: the kernel's autotuned send buffer); (2) TCP_NOTSENT_LOWAT per socket; (3) the global sysctl
net.ipv4.tcp_notsent_lowat; (4) SO_SNDBUF fixed; (5) polling TCP_INFO / SIOCOUTQNSD like QUIC's room().
Ruled out only by a sourced hard constraint (kernel docs, man pages, kernel source, the crates at Cargo.lock's
versions: socket2 0.6.5, tokio 1.53.3, tokio-tungstenite/tungstenite 0.28.0, tokio-rustls 0.26.5, rustls 0.23.46).
Each: what it bounds, its cost at a full link, what our libraries expose, what the loop of LIST-DESIGN §4 changes.
Today's code read on claude/ordered-list-only (websocket.rs, link.rs room(), server.rs steps()).
Checked: a behaviour check of the kernel's write stop on loopback in this container (behaviour, no time), only
if the overshoot past the low mark is not settled by the source. Output: docs/queue/LIST-ON-A-WEBSOCKET/page.md
with the spec line and the code's size.

## Resume

2027-01-02 12:03 UTC: 12:10 UTC: plan pushed (00d25553b); sources read (kernel v6.18 ip-sysctl, tcp.c, tcp_ipv4.c, tcp_input.c, sock.h; tcp(7), socket(7); socket2 0.6.5, tungstenite/tokio-tungstenite 0.28, tokio-rustls 0.26.5, rustls 0.23.46). Next: a loopback behaviour check of TCP_NOTSENT_LOWAT in the scratchpad, then docs/queue/LIST-ON-A-WEBSOCKET/page.md.
2027-01-02 11:57 UTC: claimed. Next: the brief.

## Result

Page: `docs/queue/LIST-ON-A-WEBSOCKET/page.md` on the ledger (sources read 2027-01-02: kernel v6.18 ip-sysctl.rst, tcp.c, tcp_ipv4.c, tcp_input.c, sock.c; tcp(7), socket(7); socket2 0.6.5, tungstenite 0.28.0, tokio-rustls 0.26.5, rustls 0.23.46). Code read: `claude/ordered-list-only` `eb9e5198e4`, `claude/release-v0` `c03da8432a`, `main` `65cebb8e4a`.
Today (read): on the WebSocket `room()` is always true and a frame is flushed whole into the kernel, so what is ahead of the next choice is TCP's unsent bytes, up to the autotuned send buffer, at most `tcp_wmem[2]` (4 MiB by default). Derived: 0.5–2.5 MB under Cubic, ~1.6 MB under BBR at 20 Mbit/s 40 ms, i.e. 0.2–1 s ahead of a newest list. Measured (loopback stand-in, kernel 6.18.44, no TLS, receiver-window-held, bytes only): 3.1–3.9 MB unsent at every frame boundary.
The way: `TCP_NOTSENT_LOWAT` on each accepted socket (socket2 `set_tcp_notsent_lowat`, safe). The kernel adds no segment while the mark is reached and wakes the writer at half of it, so the mark is 2 × L (128 KiB) for QUIC's margin; at a choice at most 2 × L + one 64 KiB segment is unsent (loopback: peak 196 502 B; 65 536 B with a 64 KiB mark). Out: SO_SNDBUF (one number cannot be both L and W; to v6.17 capped at 212 992 B ×2, ~52 Mbit/s at 40 ms), polling SIOCOUTQNSD/TCP_INFO (same bound, unsafe code and a poll), the host-wide sysctl (not the server's; the only reach behind a proxy).
The loop of LIST-DESIGN §4: unchanged; rule 2 is the kernel's on the WebSocket. W there is TCP's window inside `tcp_wmem[2]`, no code (ceiling ~185 Mbit/s at m = 150 ms).
Spec line proposed in page §6. Code: ~3 product lines, 1 test assertion (mutable). Appended: WEBSOCKET-UNSENT-MARK (on `claude/ordered-list-only` only) and its review, after this row's review. Minor m1: `docs/ingest/link.md`'s `wmem_max` 212 992 B holds to v6.17; v6.18 has 4 MiB.
For the owner: on the WebSocket the server lets the operating system queue up to about 4 MB of frames chosen for the old position, so when the reader moves, the new list's frame can start up to a second later at 20 Mbit/s. One standard Linux setting per connection caps that queue at about 200 KB, as our QUIC path already does; nothing in the loop changes. Decisions yours: accept the spec line (mark 2 × L, or L to save 64 KiB ahead at the cost of idling from ~40 Mbit/s with a cold read), and whether today's product gets the same line.
