state: done
started: 2027-01-02 12:33 UTC
heartbeat: 2027-01-02 12:36 UTC
by: n7ziWPJe
outputs: claude/work-ledger 2e3aaaeb55 review.md; reviewed PR 1119 at 15d4a82ce5

## Resume

2027-01-02 12:34 UTC: claimed; diff read (c78abd6b47, 15d4a82ce5). Next: build, run an_accepted_socket_probes_a_silent_peer, redo the two mutations, kernel source re-read.
2027-01-02 12:33 UTC: claimed. Next: the brief.

## Result

**Holds.** PR 1119 (`claude/websocket-unsent-mark` at `15d4a82ce5`, code `c78abd6b47`), blind; not merged.
Kernel v6.18 re-read (quoted): `tcp_stream_memory_free` is `(notsent_bytes << wake) < tcp_notsent_lowat(tp)`, "EPOLLOUT only if notsent_bytes is half the limit"; `tcp_sendmsg_locked` tests the full mark only under `new_segment:`. So unsent stays under 2 L plus one segment and the writer refills at L, as the PR says (derived).
Measured (this container, kernel 6.18.44, loopback; reads the option, no path or time): the accepted socket reads 131 072; line removed → 0 and value halved → 65 536, both fail the test. `cargo test` 206 passed, 4 ignored; comment budget ok. Gate not run (WASM client prerequisite missing here); no CI on PRs into `claude/ordered-list-only`.
Nothing outside the brief changed; no simpler form (the sysctl is host-wide; the listener would be the same one line).
Minors, wording only, for the end-of-line gathering: m1 `docs/WIRE.md` "up to one 64 KiB piece and 2 L" omits the rest of the frame being written (should be "one frame, 2 L and one TCP segment"); m2 the line doc's trim dropped "which the owner has not chosen".
Review: `docs/queue/WEBSOCKET-UNSENT-MARK-REVIEW/review.md` (§For the owner: the setting is really on, the system behaves as the change relies on, one doc sentence to correct later).
