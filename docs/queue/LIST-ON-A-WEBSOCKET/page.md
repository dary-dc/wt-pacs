# The list on a WebSocket: keeping TCP's send buffer shallow

LIST-ON-A-WEBSOCKET, 2027-01-02, one session (by `rdZ6PXHj`). Reading of sources and code; one behaviour check on loopback
(§5), no lab run, nothing built or merged. Code read: `claude/ordered-list-only` at `eb9e5198e4` (lists only),
`claude/release-v0` at `c03da8432a` and `main` at `65cebb8e4a` (today). Spec: `LIST-DESIGN/page.md` draft 13.

**Answer, in short.** Today nothing bounds what is written and unsent on the WebSocket: the kernel takes a frame's
bytes until its autotuned send buffer is full, up to `tcp_wmem[2]`, 4 MiB by default, so a newer list is read
while megabytes it did not choose are still queued (derived: 0.2 to 1 s at 20 Mbit/s; loopback: 3.1 to 3.9 MB at every
frame boundary). One socket option fixes it: **`TCP_NOTSENT_LOWAT` = 2 × L on each accepted socket**. The kernel then
takes no more of a frame while the mark or more is unsent, so the flush that ends a frame is rule 2's wait, and the loop
does not change. W needs no code: TCP's window already stays inside the host's `tcp_wmem[2]`. The code is about
3 product lines and 1 test line.

## 1 · Sources (read 2027-01-02 by this row; verbatim)

* Linux `Documentation/networking/ip-sysctl.rst` at v6.18, `tcp_notsent_lowat`: "A TCP socket can control the amount
  of unsent bytes in its write queue, thanks to TCP_NOTSENT_LOWAT socket option. poll()/select()/epoll() reports
  POLLOUT events if the amount of unsent bytes is below a per socket value, and if the write queue is not full.
  sendmsg() will also not add new buffers if the limit is hit." … "Default: UINT_MAX (0xFFFFFFFF)".
* The same, `tcp_wmem` max: "Maximal amount of memory allowed for automatically tuned send buffers for TCP sockets.
  This value does not override net.core.wmem_max. Calling setsockopt() with SO_SNDBUF disables automatic tuning of
  that socket's send buffer size, in which case this value is ignored. Default: between 64K and 4MB, depending on
  RAM size."
* socket(7) (man7.org), `SO_SNDBUF`: "The kernel doubles this value (to allow space for bookkeeping overhead) when it
  is set using setsockopt(2) … the maximum allowed value is set by the /proc/sys/net/core/wmem_max file."
* tcp(7), `SIOCOUTQ`: "Returns the amount of unsent data in the socket send queue." The code disagrees (below).
* Kernel v6.18 source: `net/ipv4/tcp_ipv4.c` `tcp_stream_memory_free`, `return (notsent_bytes << wake) <
  tcp_notsent_lowat(tp);` under the comment "This sends EPOLLOUT only if notsent_bytes is half the limit."
  `net/ipv4/tcp.c` `tcp_sendmsg_locked` checks `sk_stream_memory_free` only before a new segment (`new_segment:`), so
  one call can overshoot the mark by up to one segment's size goal (`tcp_xmit_size_goal`, at most `sk_gso_max_size`,
  64 KiB unless the device has BIG TCP). `tcp_ioctl`: `SIOCOUTQ` is `write_seq - snd_una` (unsent **and**
  unacknowledged), `SIOCOUTQNSD` is the unsent alone. `net/ipv4/tcp_input.c` `tcp_sndbuf_expand`: the buffer grows to
  `sndbuf_expand × max(10, cwnd) × per_mss`, with "Cubic needs 1.7 factor, rounded to 2" and `bbr_sndbuf_expand`
  "Provision 3 * cwnd", capped at `tcp_wmem[2]`. `net/core/sock.c`: `sysctl_wmem_max` is 4 MiB at v6.18, and
  `SK_WMEM_MAX` (212 992 B on 64-bit) at v6.12 to v6.17.
* Crates at `Cargo.lock`'s versions (crates.io sources): socket2 0.6.5 `Socket::set_tcp_notsent_lowat` (Linux and
  Android, feature `all`, which the server enables), "If set the kernel will limit the amount of _unsent_ data in the
  sendbuffer. This differs from `set_send_buffer_size` which limits the sum of unsent and unacknowledged data."; no
  `TCP_INFO` reader. tungstenite 0.28.0 `write_buffer_size` "The default value is 128 KiB … [`flush`] will always fully
  write the buffer regardless"; its `read` answers pings "even during read" and goes on reading when the write
  blocks. tokio-rustls 0.26.5 `poll_write` returns a short count when the socket blocks; rustls 0.23.46 buffers at
  most `DEFAULT_BUFFER_LIMIT` = 64 KiB of TLS records.

## 2 · What today's code does (read)

The three trees write a frame the same way (`websocket.rs` `send_frame`): its head, then the body in 64 KiB binary
messages through tungstenite and rustls, then `flush`. `link.rs` `room()` is true on the WebSocket ("A WebSocket's
send buffer is TCP's, which is not read"), so the lists-only loop (`server.rs` `steps`) picks the next frame as soon
as the flush returns, that is as soon as the kernel has taken the last byte. The accepted socket sets only Nagle off,
keep-alive and `TCP_USER_TIMEOUT`. So what is ahead of the next choice is the kernel's unsent bytes: its buffer, less
what is in flight. tungstenite's and rustls's buffers are empty then (the flush drains both).

**How deep (derived, not measured on a real path).** A segment of 1 448 B is charged about 4.3 kB in the growth rule
(`per_mss`), while a 64 KiB segment costs about its size, so the buffer holds about 6 × cwnd of payload under Cubic and
9 × cwnd under BBR, at most `tcp_wmem[2]`. Unsent at a choice is then about 5 × cwnd (Cubic) or 8 × cwnd (BBR), at most
4 MiB less cwnd:

| link | controller, window | unsent at a choice | ahead of the newest list |
| --- | --- | --- | --- |
| 20 Mbit/s, 40 ms | Cubic, cwnd 100 to 500 kB (short to long network queue) | 0.5 to 2.5 MB | 0.2 to 1.0 s |
| 20 Mbit/s, 40 ms | BBR, cwnd ≈ 200 kB | 1.6 MB | 0.64 s |
| 100 Mbit/s, 40 ms | Cubic, cwnd 500 kB | 2.5 MB | 0.2 s |
| 100 Mbit/s, 40 ms | BBR, cwnd ≈ 1 MB | 3.2 MB (the cap) | 0.25 s |

So on the WebSocket the design's L is missing and the list loses the gain §5 of the spec credits to the shallow
buffer; today's asks wait behind the same bytes. The network's own queue comes on top, as on QUIC.

## 3 · The ways on Linux

| way | what it bounds | what our libraries expose | cost at a full link | verdict |
| --- | --- | --- | --- | --- |
| nothing (today) | unsent + in flight ≤ the autotuned buffer ≤ `tcp_wmem[2]` | — | none to the rate; up to ~4 MB unsent ahead of a list (§2) | the defect |
| **`TCP_NOTSENT_LOWAT` on the socket** | unsent ≤ mark + one segment (≤ 64 KiB); in flight untouched | socket2 `set_tcp_notsent_lowat`, safe | the writer is woken at half the mark: per session ~190 wakes/s at 100 Mbit/s for a 128 KiB mark (derived; each a task wake and a TLS write, same total bytes); the link idles only if the next frame is not ready within half the mark's drain (below) | **the one** |
| `net.ipv4.tcp_notsent_lowat` (sysctl) | the same, for every TCP socket of the host | none; a host setting | as above, for every program on the host | only where the server does not own the socket (below) |
| `SO_SNDBUF` fixed | unsent + in flight together, in charged memory | socket2 `set_send_buffer_size` | one number cannot be both L and W: small, it caps the rate at buffer ÷ round trip; large, unsent stays deep whenever cwnd is smaller. Turns autotuning off; to v6.17 capped by `wmem_max` 212 992 B (×2), a ceiling of ~52 Mbit/s at 40 ms + 25 ms | out (hard constraint: the rate ceiling) |
| poll `SIOCOUTQNSD` or `TCP_INFO` `tcpi_notsent_bytes` before each choice, as QUIC's `room()` | unsent at a choice < L, as QUIC | neither: `libc` `ioctl`/`getsockopt`, `unsafe` | a 1 ms poll, as QUIC; the whole frame still sits in the kernel while it drains | out: the same bound as the mark with more code |

Not ways: `TCP_WINDOW_CLAMP` bounds the window this side advertises (the uplink), and `SIOCOUTQ` counts unacknowledged
bytes too, despite tcp(7)'s "unsent" (§1).

**The mark's size (derived).** The writer is woken when unsent falls under half the mark, so when a frame's last bytes
go in, as little as half the mark may be left to cover the loop's wake and the next frame's read. LIST-FINISH-OR-CANCEL
asks 1.25 × R × t of margin: 16 kB at 20 Mbit/s with a cold read, 16 kB at 100 Mbit/s warm, 81 kB at 100 Mbit/s cold.
QUIC's L keeps about L itself as margin (its bound is polled every millisecond). A mark of 64 KiB (margin ≥ 32 KiB)
holds with a cold read to about 40 Mbit/s and warm to about 210; a mark of 128 KiB (margin ≥ 64 KiB, QUIC's) to about
80 and 420, as QUIC's L does. So **the mark is 2 × L, 128 KiB**, the same margin as QUIC: at a choice at most 2 × L +
64 KiB is unsent, ≤ 79 ms at 20 Mbit/s and ≤ 16 ms at 100 Mbit/s, against up to 1 s today. A mark of L would save
up to 64 KiB ahead of a list (26 ms at 20 Mbit/s) and idle the link between frames from about 40 Mbit/s with a cold read.

**W on the WebSocket (read, derived).** What is in flight is the least of TCP's cwnd, the reader's receive window and
the buffer less what is unsent; with the mark, the buffer's growth (6 to 9 × cwnd) never binds before `tcp_wmem[2]`.
So W there is the host's `tcp_wmem[2]`, 4 MiB by default: a ceiling of (4 MiB − 2L) ÷ (m + 25 ms), about 185 Mbit/s at
m = 150 ms, beside QUIC's decided 6 MiB. Nothing in the server sets it; making it 6 MiB is a host setting. A per-socket
W would be `SO_SNDBUF`, with the costs in the table.

**A proxy in front (theory).** Under `--websocket-behind-proxy` the reader's TCP connection is the proxy's. The mark on
the server's socket bounds only the hop to the proxy; the proxy's own buffer and its socket's send buffer come on top,
and only the proxy's settings or the host-wide sysctl reach them. Not read further here.

## 4 · What the loop of §4 changes

Nothing in its three rules. Rule 2 is read per wire: *what is written and not yet sent is under L* is quinn's count,
polled, on QUIC, and on the WebSocket the kernel's, which holds the write itself, so `room()` stays true there. First
written, first sent and the finish rule hold by construction: one TCP byte stream carries the frames in the order
written. The lists arrive on the other direction of the same connection, ordered, as on QUIC's one stream;
tungstenite goes on reading while a write is held (§1).

## 5 · Behaviour check (measured; loopback, a stand-in)

*Fixture:* this container, kernel 6.18.44, loopback (MTU 64 KiB), Python 3 sockets, no TLS and no WebSocket; the
receiver reads at a paced 20 or 100 Mbit/s with `SO_RCVBUF` 128 KiB, so the flow is held by the receive window, not by
a congestion controller; 6 frames of 1.64 MB written in 64 KiB non-blocking writes. Arms no mark, 64 KiB and 128 KiB,
three each, interleaved in a seeded order. *Limits:* bytes only; no time, no real path, no Cubic or BBR window; the
buffer grew to its 4 MiB cap, which a real path reaches only with a large cwnd. Script and rows:
[`check/`](check/) (`lowat.py`, `rows-20M.txt`, `rows-100M.txt`).

| arm | unsent at the frame boundaries, 9 runs × 5 boundaries | the most unsent seen |
| --- | --- | --- |
| no mark (today) | 3 083 392 to 3 880 835 B | 4 204 701 B (the 4 194 304 B buffer) |
| 64 KiB | 0 every time | 65 536 B |
| 128 KiB | 0 to 136 021 B | 196 502 B (128 KiB + 64 KiB: the one-segment overshoot of §1) |

Same at both rates. The source's bound holds; no question is left for a lab run.

## 6 · The line for the spec, and the code

Proposed for `LIST-DESIGN/page.md` §4, after rule 2: **"On the WebSocket, L is TCP's: `TCP_NOTSENT_LOWAT` = 2 × L on each
accepted socket, so the kernel holds a frame's write while that much is unsent and the loop asks nothing; the kernel
wakes the writer at half the mark, so the margin is L, as on QUIC; at a choice at most 2 × L and one TCP segment
(64 KiB) are ahead. W there is TCP's own window, inside the host's `tcp_wmem[2]`
(4 MiB by default); the server sets none."** And `docs/WIRE.md` §The list's "L does not apply there, as TCP's send
buffer is not read" becomes the same sentence.

*Code (estimated):* `websocket.rs` `accept`, one line, `SockRef::from(&tcp).set_tcp_notsent_lowat(2 * L)?`, from the same
`tuning::SHALLOW_SEND_BUFFER`; `link.rs` `room()`'s comment, one line. Test: one assertion in
`an_accepted_socket_probes_a_silent_peer` that the option reads back 2 × L, mutated by removing the line; a behaviour
test of the held write is about 20 more lines and optional. The option is equally right for today's asks path, where
it would shorten what a jump waits behind on the WebSocket by the same bytes; that is a product change, the owner's.

*Minor (m1):* `docs/ingest/link.md` gives `net.core.wmem_max` as 212 992 B; that holds to v6.17, and v6.18 has 4 MiB
(§1). A doc's wording, for the gathering row.

## 7 · For the owner

On the WebSocket the server hands every frame to the operating system as fast as the system will take it, and the
system is willing to hold up to about four megabytes that have not left yet. When the reader moves and a new list
arrives, those megabytes, chosen for the old position, still go first: at 20 Mbit/s that is up to about a second
before the new list's frame starts. QUIC does not have this problem because our server counts its own queue and keeps
it at 64 KB. Linux has a standard per-connection setting that does the same for TCP: it tells the system to hold no
more than 128 KB that has not been sent (twice QUIC's figure, because the system refills at half of it). With it, the
WebSocket behaves like QUIC: the newest list decides what goes next, with at most about 200 KB ahead of it, under a
tenth of a second at 20 Mbit/s. It is one line in the server and one line of test; nothing in the
design's loop changes. How much TCP may have in flight stays the system's, 4 MB unless the server's machine is
configured otherwise. A check on this machine's own loopback shows the setting holding the queue at 128 KB plus one
64 KB piece where it otherwise reached 4 MB. Whether to add it to today's product as well is your decision.
