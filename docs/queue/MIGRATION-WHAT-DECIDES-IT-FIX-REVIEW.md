state: started
started: 2026-12-31 01:47 UTC
heartbeat: 2026-12-31 01:49 UTC
by: U7NSwMHt
outputs: (none yet)

## Plan

Decided by the brief: blind review of `claude/migration-what-decides-it` from `92784a59c9` (the review's tip) to the fix's tip.
1. B1: fetch Linux v6.18's `tcp_output.c`, `af_inet.c`, `tcp_timer.c`, `ip_output.c`, `route.c`; check each quote, line and sha256 prefix verbatim; check "2 of 5 with `unacked:1`" against the rows.
2. The address-kept rows against the review's `mutants.txt`, verbatim.
3. B2: both `docs/native/design.md` lines name the page and say *derived*, not run at 15 s; grep docs/app, docs/native, docs/client for other keep-alive waits.
4. Nothing but the named lines changed (diff 92784a59c9..tip); every derived figure labelled; minors m1–m5 checked at their sources.
5. Line-doc size step on the tree merged with `claude/release-v0`. Ends "holds" or one fix row and its review.

## Resume

2026-12-31 01:49 UTC: findings pushed (holds, m1 m2); next ledger done
2026-12-31 01:48 UTC: plan pushed; kernel v6.18 quotes and sha256 prefixes all found (tcp_output.c:3522/3580/4576, af_inet.c, tcp_timer.c:677, ip_output.c:492/540); next rows checks, B2, diff scope
2026-12-31 01:47 UTC: claimed. Next: the brief.

## Result
