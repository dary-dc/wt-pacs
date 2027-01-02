state: started
started: 2027-01-02 12:16 UTC
heartbeat: 2027-01-02 12:19 UTC
by: Upko6mw7
outputs: (none yet)

## Plan

Blind, §Reviews (queue-measure §Reviews), of `docs/queue/LIST-ON-A-WEBSOCKET/page.md` at eaa4e8f577; no code is built
or merged. Simplest first: (1) each verbatim source re-read at its named version (ip-sysctl.rst, tcp_ipv4.c
`tcp_stream_memory_free`, tcp.c `tcp_sendmsg_locked`/`tcp_ioctl`, tcp_input.c `tcp_sndbuf_expand`, sock.c
`SK_WMEM_MAX`; socket2 0.6.5, tungstenite 0.28.0, rustls 0.23.46); (2) today's code re-read on
`claude/ordered-list-only` (its tip now, and the page's `eb9e5198e4`): `websocket.rs` accept/send_frame, `link.rs`
room(), `server.rs` steps, whether lists are read while a write is held; (3) the derived numbers recomputed (§2
table, §3 ceilings, the mark's margin, W's ceiling); (4) §5's check rerun from `check/lowat.py`, interleaved, and its
rows re-read; (5) the option shown set on an accepted socket in this container; (6) a simpler form looked for.
Ends "holds" or fix rows (with their reviews, and into the needs of WEBSOCKET-UNSENT-MARK).

## Resume

2027-01-02 12:19 UTC: 12:35 UTC: sources re-read (kernel v6.18/v6.17 from GitHub raw, crates from cargo fetch) all verbatim; code re-read at ordered-list-only fa12ca67a (no server change since eb9e5198e4); numbers recomputed, hold; listener inheritance checked. Next: §5 rerun (scratchpad lowat.py 20e6/100e6), then Result.
2027-01-02 12:16 UTC: claimed. Next: the brief.

## Result
