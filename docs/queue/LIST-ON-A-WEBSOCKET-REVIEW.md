state: done
started: 2027-01-02 12:16 UTC
heartbeat: 2027-01-02 12:21 UTC
by: Upko6mw7
outputs: claude/work-ledger, docs/queue/LIST-ON-A-WEBSOCKET-REVIEW/findings.md (4c13dd036d), no PR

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

2027-01-02 12:19 UTC: sources re-read (kernel v6.18/v6.17 from GitHub raw, crates from cargo fetch) all verbatim; code re-read at ordered-list-only fa12ca67a (no server change since eb9e5198e4); numbers recomputed, hold; listener inheritance checked. Next: §5 rerun (scratchpad lowat.py 20e6/100e6), then Result.
2027-01-02 12:16 UTC: claimed. Next: the brief.

## Result

**Holds.** Blind review of `docs/queue/LIST-ON-A-WEBSOCKET/page.md` (eaa4e8f577): no blocker, no fix row; findings in `docs/queue/LIST-ON-A-WEBSOCKET-REVIEW/findings.md` (4c13dd036d).
Sources re-read verbatim at the named versions: kernel v6.18 (ip-sysctl `tcp_notsent_lowat`, `tcp_stream_memory_free`'s half-mark wake, `tcp_sendmsg_locked`'s check before a new segment, `tcp_ioctl`, `tcp_sndbuf_expand`, BBR's 3), `wmem_max` 4 MiB at v6.18 against `SK_WMEM_MAX` at v6.17; socket2 0.6.5, tungstenite 0.28.0, rustls 0.23.46 as quoted. Added: `tcp_event_new_data_sent` wakes the writer as bytes leave, so the mark holds under pacing.
Code at `claude/ordered-list-only` fa12ca67a (no server change since eb9e5198e4): as the page reads it; lists are read by a separate future, so a held write does not stop them.
Every derived number recomputed and agrees (§2 table, 52 Mbit/s SO_SNDBUF ceiling, 190 wakes/s, the mark's 40/80 Mbit/s cold limits, 79 ms, W's 186 Mbit/s).
§5 rerun (measured, loopback stand-in, kernel 6.18.44, no TLS, bytes only): no mark 3.08–3.88 MB unsent at boundaries; 64 KiB 0; 128 KiB 0–138 346 B, peak 196 502 B: the page's bound holds.
Minors: m1 §5's "9 runs" is 6 per arm; m2 socket2 takes u32, SHALLOW_SEND_BUFFER is u64 (for WEBSOCKET-UNSENT-MARK; the listener is an equal place, inherited, checked); m3 the page's link.md m1 confirmed.
For the owner: the row's answer stands; WEBSOCKET-UNSENT-MARK can build the one-line setting as briefed. Whether today's product gets it stays yours.
