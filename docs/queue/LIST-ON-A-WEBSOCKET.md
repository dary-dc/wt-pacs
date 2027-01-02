state: started
started: 2027-01-02 11:57 UTC
heartbeat: 2027-01-02 12:03 UTC
by: rdZ6PXHj
outputs: (none yet)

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
