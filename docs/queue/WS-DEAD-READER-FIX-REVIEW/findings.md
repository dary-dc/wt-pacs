# WS-DEAD-READER-FIX-REVIEW: findings (2026-12-23)

Reviewed: PR 779, `claude/ws-dead-reader` at `8f83250c5` (fix `399b46138`), from `claude/release-v0` `f893d7743`;
the rerun `claude/ws-dead-reader-run` at `bd9fa1ced`, run 51433431063 (head `68e2b2eb6`). Blind: this session wrote none of it.

## Checked

* **Set once, inherited (source, Linux v6.12, read 12-23).** `net/core/sock.c` `sock_copy`: `memcpy(nsk, osk, offsetof(struct sock, sk_dontcopy_begin));`
  then the rest to `prot->obj_size`, so the child gets the listener's whole `tcp_sock`, `icsk_user_timeout` included.
  `inet_csk_clone_lock` resets `icsk_retransmits`, `icsk_backoff`, `icsk_probes_out`, `icsk_probes_tstamp`, not the user
  timeout; `tcp_minisocks.c` and `inet_connection_sock.c` name `user_timeout` nowhere. The option is set once, on the
  listener in `websocket::bind`, no flag, one named constant.
* **The keep-alive's probe count removed (source).** `tcp_timer.c` `tcp_keepalive_timer`: "If the TCP_USER_TIMEOUT option is
  enabled, use that to determine when to timeout instead." and the test `(user_timeout != 0 && elapsed >= msecs_to_jiffies(user_timeout) && icsk->icsk_probes_out > 0) || (user_timeout == 0 && icsk->icsk_probes_out >= keepalive_probes(tp))`:
  with the timeout set the count is never read, so dropping `with_retries(4)` removes dead configuration and changes nothing (*theory*).
* **Test and mutants (this container, `cargo test --all-features`).** The 12 WebSocket tests pass. Mutants of the new test
  `an_accepted_websocket_socket_carries_the_user_timeout`, each killed: (1) the `setsockopt` removed (left `None`); (2) the
  banner's read-back returning `None`; (3) the option set on each accepted socket in `accept` instead of the listener
  (the test accepts through tokio, so it pins the listener form; behaviour on the real path is the run's).
* **Rows recomputed from the artifact.** Artifact `rows hold clean fix` (id 17710025183) is byte-identical to the committed
  `lab/load-by-transport/rows/fix/hold-clean-fix.jsonl`: 48 visits, WS and WT × 4 cells × 6 rounds, N = 16, seed 79, page
  `52349e82d`, `sysctl` empty, no visit `saturated`, `failed` 0 for every client. Last place back per round, min–max over
  6 rounds: WS vanished 30.730–31.049 s, killed 0.074–0.211 s, reconnect 0.305–0.341 s; WT vanished 30.029–30.195 s,
  killed 30.071–30.231 s, reconnect 0.310–0.334 s; idle 16 of 16 survive in all 12 visits; `places_open_after` 0 in all 48.
  The WS banner reads `ws_user_timeout_ms=30000`. §7.1's table matches every cell. F1 to F4 hold.
* **Pre-registered before the run.** §A4 at `52349e82d` (20:41:26 UTC), the run created 20:41:39 on `68e2b2eb6`, which
  changes only `plan.json`'s mode.
* **What ran is what is proposed.** The run branch's server diff equals PR 779's except PR 724's `TCP_CONGESTION`
  context (that branch starts from `claude/native-load-run`); the user-timeout lines are the same.
* **Nothing outside the brief.** Seven files: the option, its read-back into the banner, `socket2`'s `all` feature moved
  from dev to normal dependencies (needed), the test, `WIRE.md`, `transport/design.md`'s one rule, the line doc.
  Comment budget ok; clippy's warnings on the merged tree are all on unchanged lines; no line doc over 12 288 bytes on
  `claude/release-v0` merged with the branch (scratch merge `4202bea13`, not pushed).
* **Simpler form.** None found: one `setsockopt` on the listener is the least code that reaches every accepted socket.

## Minor (no blocker)

* **M1, two unresolved paths.** `docs/WIRE.md` lines 425 and 428 name `docs/server/evidence/load-by-transport.md`, which
  is not on `claude/release-v0` (it is on `claude/native-load-run`); next to it is a branch name, and the link check does not accept a branch name there.
  `scripts/check_links.py` on the merged tree: 5 unresolved against 3 at the base, so the step is red before and after.
  The fix is one word each: name the commit beside each (line 425: `bd9fa1ced`, §7.1's on `claude/ws-dead-reader-run`; line 428: `54e5a2383`, `claude/native-load-run`'s tip, read 12-23), or let
  `claude/native-load-run` merge first. A doc pointer: by this file's rule it goes to the row that gathers minors, no fix row.
* **n1.** The banner's `ws_user_timeout_ms=` line has no test; the run's banner shows it at 30000.

Not run here: the full gate (no wasm-pack in this container; a worker does not install it). No CI gate runs for a PR into
`claude/release-v0`.

ready to merge: claude/ws-dead-reader, 8f83250c5
