# WEBSOCKET-UNSENT-MARK-REVIEW: blind review of PR 1119

Reviewed `claude/websocket-unsent-mark` at `15d4a82ce5` (code `c78abd6b47`) against `claude/ordered-list-only`, 2027-01-02,
by a session that wrote none of it. Verdict: **holds**. Not merged (the row says so).

## 1 · The kernel's rule, re-read (sources, Linux v6.18, raw.githubusercontent.com/torvalds/linux/v6.18)

* `Documentation/networking/ip-sysctl.rst`, `tcp_notsent_lowat`: "poll()/select()/epoll() reports POLLOUT events if the
  amount of unsent bytes is below a per socket value, and if the write queue is not full. sendmsg() will also not add
  new buffers if the limit is hit." … "Default: UINT_MAX (0xFFFFFFFF)".
* `net/ipv4/tcp_ipv4.c` `tcp_stream_memory_free`: "This sends EPOLLOUT only if notsent_bytes is half the limit." and
  `return (notsent_bytes << wake) < tcp_notsent_lowat(tp);`, with `notsent_bytes = write_seq - snd_nxt`.
* `include/net/sock.h`: `sk_stream_memory_free(sk)` is `__sk_stream_memory_free(sk, 0)` (the full mark);
  `net/core/stream.c` `sk_stream_write_space` and `net/ipv4/tcp.c` `tcp_poll` test `__sk_stream_is_writeable(sk, 1)`
  (half the mark).
* `net/ipv4/tcp.c` `tcp_sendmsg_locked`: the test `if (!sk_stream_memory_free(sk))` sits under `new_segment:` only.

Derived from these: a write stops taking bytes once unsent reaches the mark, but only before a new segment, so it may
overshoot by one segment's size goal; a blocked writer is woken once unsent falls under half the mark. With the mark at
2 L = 128 KiB the writer is refilled at L, as the design says, and at the loop's next choice at most 2 L and one segment
are unsent. The PR's sentence and the design page's §1 agree with the source.

## 2 · The option on an accepted socket, the claims rerun (measured)

*Fixture:* this cloud container, kernel 6.18.44, loopback, `cargo test` at `15d4a82ce5`. *Limits:* reads the option back;
no path, no time.

* `an_accepted_socket_probes_a_silent_peer` reads `TCP_NOTSENT_LOWAT` back from the server's accepted socket (via
  `accept`, the product's function): 131 072. Pass.
* Mutant 1, `socket.set_tcp_notsent_lowat(UNSENT_LIMIT)?;` removed: fails, `left: 0, right: 131072`.
* Mutant 2, `UNSENT_LIMIT` = `SHALLOW_SEND_BUFFER` (halved): fails, `left: 65536, right: 131072`.
* `cargo test` (default features): 206 passed, 4 ignored; the integration binaries green. `scripts/comment_budget.sh` ok.
* Not run: `scripts/gate.sh` (the author's log names the WASM client prerequisite missing here; not rebuilt); no CI runs
  on a PR into `claude/ordered-list-only`.

## 3 · Scope and the simpler form

Five files, all the brief names or its pointers need: `websocket.rs` (`UNSENT_LIMIT`, one call in `accept`, one test
line), `link.rs` (`room()`'s comment), `docs/WIRE.md` §The list, `docs/glossary.md` (*unsent limit*), the transport line
doc. Today's product is untouched. Simpler forms looked for: the host's `net.ipv4.tcp_notsent_lowat` sysctl is host-wide
and outside the server; setting the option on the listener (as `TCP_USER_TIMEOUT` is) would be the same one line
elsewhere, no simpler. `2 * SHALLOW_SEND_BUFFER as u32` casts before multiplying: 131 072, no overflow.

## 4 · Minors (wording only, no fix row: queue-measure §Rules, *A line doc over its size*)

* m1. `docs/WIRE.md`: "So at a jump up to one 64 KiB piece and 2 L are ahead of the new frame" leaves out the rest of
  the frame being written: `send_frame` writes a frame whole before the loop chooses again, so, as the QUIC line says
  ("up to one frame and L"), it should read "up to one frame, 2 L and one TCP segment (64 KiB)". "Piece" is, in this
  section, `link.rs`'s QUIC body piece, not TCP's segment.
* m2. The line doc's trim dropped "which the owner has not chosen" after "provisional on reading B"; the fact is still
  true and worth its four words if room allows.

## For the owner

The change is one line: each WebSocket connection now tells the system to keep at most 128 KB of not-yet-sent data
queued, instead of up to 4 MB. I re-read the system's own source: it stops accepting more once 128 KB waits (give or
take one 64 KB packet) and lets the server refill when it drops to 64 KB, which is what the change relies on. The test
proves the setting is really on, and it fails when I remove the line or halve the value. Everything else is a comment
and the docs. One sentence in the wire document understates what can be ahead of a new list (it forgets the rest of
the frame already being sent); that is a wording fix for the end-of-line gathering, not a reason to hold the change.
