# MIGRATION-WHAT-DECIDES-IT-FIX-REVIEW: findings

*2026-12-31, blind (the reviewer wrote neither the work, nor its review, nor its fix). Reviewed
`claude/migration-what-decides-it` from `92784a59c9` (the review's tip) to `a5a8c5d4c6` (the fix's tip, draft PR 1105).
Nothing was rerun: the fix is docs and copied rows only; every check below is at a source or a raw row.*

## Verdict

**Holds.** B1 and B2 are closed at their sources; nothing changed but the named lines; every derived figure says so.
No fix row. Two wording minors for the gathering row.

## B1, at Linux v6.18 (*source*, fetched 2026-12-31 from the `v6.18` tag)

sha256 prefixes match the page's for all four files it names: `tcp_output.c` `95ee852e925b`, `af_inet.c` `50fa460424fb`,
`ip_output.c` `3d74fc3ec79d`, `route.c` `1d27c1cd8ee7` (`tcp_timer.c`, named without one: `c191d7183843`). Each quote found
verbatim at its line:

* `tcp_output.c:3522–3523`: `if (inet_csk(sk)->icsk_af_ops->rebuild_header(sk)) {` / `err = -EHOSTUNREACH; /* Routing failure or similar. */`
* `tcp_output.c:3580`: `TCP_ADD_STATS(sock_net(sk), TCP_MIB_RETRANSSEGS, segs);`, after the refusal's `goto out`.
* `af_inet.c` `inet_sk_rebuild_header`: `ip_route_output_flow`, then on error `WRITE_ONCE(sk->sk_err_soft, -err);` and no
  SNMP counter (the function also clears `sk_route_caps`; no counter either). `route.c`'s output path increments no
  `IPSTATS` counter (its `INNOROUTES` and `in_no_route` are the input path's).
* `ip_output.c:492` ("If this fails, retransmit mechanism…") and `:540` `IP_INC_STATS(net, IPSTATS_MIB_OUTNOROUTES);`,
  both in `__ip_queue_xmit` (`:463`).
* `tcp_timer.c:677` `icsk->icsk_backoff++;` in `tcp_retransmit_timer` (`:531`); `tcp_output.c:4576` the same in
  `tcp_send_probe0` (`:4555`).

"2 runs of 5 with `unacked:1 lost:1`": `lab/migration/rows/2026-12-31.txt` lines 29–43, exactly 2 (`IpOutNoRoutes` 698,
698) against 3 with none (710, 711, 710). "698–711 in 7 s": `run.sh`'s `tcp_counts` sleeps 7 s. The address-kept rows,
`rows/2026-12-31-tcp-address-kept.txt`, are the review's `mutants.txt` lines 33–41 verbatim, and its header's command is
`mutants.sh` line 18's substitution.

## B2

`docs/native/design.md` §Decided (the 15 s ping row) and §Open 2 each name the page, say *derived*, and say not run at
15 s; the Decided row also names the 1.5 s keep-alive measured. Page §6 holds the figure they cite (the longest wait is
the keep-alive interval, 1.5 s there). Grep of `docs/app`, `docs/native`, `docs/client` for keep-alive: no other wait
figure (see m1).

## Scope

`git diff 92784a59c9 a5a8c5d4c6`: 8 files, each line in the fix's Result list (page §2 two, §3 two, §4 TCP and the
address-kept paragraph, §7 two bullets; README rows list and `tcp` row; native design two rows; `lines/app.md`; one rows
file added, one appended, two gz removed). m1–m5 checked: `spaces.rs:651` `ack_eliciting_threshold: 1` and
`transport.rs:546` `ack_eliciting_threshold: VarInt(1)` in the quinn-proto 0.11.19 crate; RFC 9000 §13.3's sentence
verbatim. Merged onto `claude/release-v0` in a scratch tree: no conflict, line docs within 12 288 bytes (`app.md`
8 823), comment budget ok. CI on `a5a8c5d4c6`: `parts` green, the gates and deploy still running at 01:49 UTC (not waited on: a docs-only change).

## Minors (for the gathering row)

* m1. `docs/app/decision.md:97`, the *a keep-alive* row ("after a loss it leaves from the new address and moves the
  connection"), names no wait; the page's figure (up to one interval, *derived* at 15 s) belongs beside it.
* m2. Page §4, address-kept paragraph: "retransmissions … leave over `lte`" is read from `TcpRetransSegs` 2–3 (counted
  at `:3580`, before the send) and 5 packets on `lte`, which are not shown to be those retransmissions; label it
  *derived*, as its clause on the source already is. The table's `tcp` cell (§4, `IpOutNoRoutes` 698–711) could point
  to the paragraph that now says what it counts.

## For the owner, in plain words

The fix is right. I checked each line of Linux it quotes against the released 6.18 source and they are all there, word
for word, at the lines given; the counts it cites match the raw files; and the native design page now says that our
15-second ping means an idle reader may wait up to about 15 seconds after a network change, marked as worked out rather
than measured. Nothing else was changed. Two small wording points are left for the tidy-up row.
