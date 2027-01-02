# LIST-ON-A-WEBSOCKET-REVIEW: findings

Blind review (the reviewer wrote none of the row), 2027-01-02, of `docs/queue/LIST-ON-A-WEBSOCKET/page.md` at `eaa4e8f577`.
**Verdict: holds.** No blocker; no fix row. Three minors, none changes the spec line or the fix row's decision.

## What was redone

* **Sources (read 2027-01-02 by this review, at the versions the page names).** Kernel v6.18 from the tagged tree:
  `ip-sysctl.rst` `tcp_notsent_lowat` ("sendmsg() will also not add new buffers if the limit is hit") and `tcp_wmem`;
  `tcp_ipv4.c` `tcp_stream_memory_free`, `return (notsent_bytes << wake) < tcp_notsent_lowat(tp);` under "This sends
  EPOLLOUT only if notsent_bytes is half the limit."; `tcp.c` `new_segment:` then `if (!sk_stream_memory_free(sk)) goto
  wait_for_space;` (the one-segment overshoot); `tcp_ioctl` `SIOCOUTQ` = `write_seq - snd_una`, `SIOCOUTQNSD` the
  unsent alone; `tcp_input.c` `tcp_sndbuf_expand` (`roundup_pow_of_two(per_mss)`, "Cubic needs 1.7 factor, rounded to
  2"), `tcp_bbr.c` `bbr_sndbuf_expand` returns 3; `sock.c` `sysctl_wmem_max __read_mostly = 4 << 20` at v6.18 and
  `= SK_WMEM_MAX` at v6.17. All as the page quotes. Added (read): `tcp_output.c` `tcp_event_new_data_sent` calls
  `tcp_check_space`, so the writer is woken as bytes leave, not only on an ACK; the page's wake at half the mark holds
  under pacing too. This container (kernel 6.18.44): `wmem_max` 4 194 304, `tcp_wmem` 4096 16384 4194304,
  `tcp_notsent_lowat` 4294967295.
* **Crates** (`cargo fetch` at `Cargo.lock`): socket2 0.6.5 `set_tcp_notsent_lowat(&self, lowat: u32)` under
  `cfg(all(feature = "all", any(target_os = "android", target_os = "linux")))`, doc text as quoted; the server enables
  `all`. tungstenite 0.28.0 `read`: "we need to reply to the messages even during read", and on `WouldBlock` "If
  blocked continue reading"; `write_buffer_size` "The default value is 128 KiB", "flush … will always fully write the
  buffer regardless". rustls 0.23.46 `DEFAULT_BUFFER_LIMIT: usize = 64 * 1024`. As quoted.
* **Code** (read at `claude/ordered-list-only` `fa12ca67a`; no change under `server/` since the page's `eb9e5198e4`):
  `send_frame` feeds 64 KiB messages and flushes; `room()` is `true` off QUIC; `accept` sets Nagle off and keep-alive;
  `TCP_USER_TIMEOUT` is set on the listener. The lists are read by a separate future on the split stream
  (`session`'s `read`), whose `BiLock` the writer holds only during a poll, so a write held by the mark does not stop the
  lists being read. As the page says.
* **Numbers recomputed (derived).** §2: per_mss ≈ 4.3 kB per 1 448 B → buffer ≈ 6 × cwnd (Cubic), 9 × (BBR); unsent
  0.5–2.5 MB = 0.2–1.0 s at 20 Mbit/s; BBR 1.6 MB = 0.64 s; 100 Mbit/s 2.5 MB = 0.2 s and 3.2 MB = 0.26 s. §3:
  425 984 B ÷ 65 ms = 52 Mbit/s; 12.5 MB/s ÷ 64 KiB = 190 wakes/s. The mark: t = 1 ms warm, 5.2 ms cold
  (`LIST-FINISH-OR-CANCEL/page.md` §rate table); 32 KiB of margin holds to 40 (cold) and 210 (warm) Mbit/s, 64 KiB to
  80 and 420; 2 L + 64 KiB = 196 608 B = 79 ms at 20 Mbit/s, 16 ms at 100. W: (4 MiB − 128 KiB) ÷ 175 ms = 186 Mbit/s.
  All agree.
* **§5 rerun (measured; behaviour only).** The page's `check/lowat.py` unchanged, same fixture (this container,
  kernel 6.18.44, loopback MTU 64 KiB, no TLS, no WebSocket, receiver-window-held, paced receiver; one run checked at
  3.86 s for 9.84 MB at 20 Mbit/s, so the pacing holds), same seeded interleaving, 20 and 100 Mbit/s. Rows:
  `re-20M.txt`, `re-100M.txt`. Per arm, 6 runs × 5 boundaries:

  | arm | unsent at the boundaries | most unsent seen | page |
  | --- | --- | --- | --- |
  | no mark | 3 083 392 to 3 880 835 B | 4 204 701 B | same |
  | 64 KiB | 0 every time | 65 536 B | same |
  | 128 KiB | 0 to 138 346 B | 196 502 B | 0 to 136 021, 196 502 |

  The bound (mark + one segment) holds. Limits as the page's: bytes only, no time, no real path or congestion window.
* **Simpler form looked for.** `TCP_NOTSENT_LOWAT` set on the listener is inherited by accepted sockets (checked here,
  `inherit.py`: listener 131072, accepted 131072, client 0), which would sit beside `TCP_USER_TIMEOUT` in `bind`. Same
  size; `accept` is what the existing test reaches. No simpler way than one option.

## Minors (for the gathering row; none blocks)

* **m1** §5's table says "9 runs × 5 boundaries"; per arm it is 6 runs (3 at each rate) × 5 = 30, as the rows show.
* **m2** For WEBSOCKET-UNSENT-MARK: socket2 takes a `u32` and `tuning::SHALLOW_SEND_BUFFER` is a `u64`; the
  compiler will ask for the conversion. The listener is an equal place for the line (above); `accept` keeps the
  test's reach.
* **m3** The page's own m1 (`docs/ingest/link.md`'s 212 992 B) is confirmed: v6.17 `SK_WMEM_MAX`, v6.18 4 MiB.

## For the owner

The row's answer stands on everything rechecked: the kernel rule, the libraries, today's code, the arithmetic and the
loopback check all say the same. On the WebSocket nothing today stops the server from piling megabytes of old frames
into the operating system, and one standard Linux setting per connection caps that at about 128 KB plus one 64 KB
piece, as QUIC already is. The next row (WEBSOCKET-UNSENT-MARK) can build it as briefed.
