state: done
started: 2026-12-31 01:47 UTC
heartbeat: 2026-12-31 01:50 UTC
by: U7NSwMHt
outputs: claude/work-ledger, findings, PR 1105 reviewed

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

Holds, 2026-12-31, blind: `claude/migration-what-decides-it` 92784a59c9..a5a8c5d4c6 (draft PR 1105), no fix row, not merged.
B1 closed at Linux v6.18 (*source*, the v6.18 tag fetched 2026-12-31): all four sha256 prefixes match; `tcp_output.c:3522–3523` (`rebuild_header`, `-EHOSTUNREACH`), `:3580` (`TCP_MIB_RETRANSSEGS`, not reached), `af_inet.c` (`sk_err_soft` only, no counter), `ip_output.c:492`/`:540` in `__ip_queue_xmit`, `tcp_timer.c:677` and `tcp_output.c:4576` (`icsk_backoff++`) found verbatim. "2 of 5 with `unacked:1`" and "7 s" match the rows and `run.sh`; the address-kept rows are the review's `mutants.txt` verbatim.
B2 closed: `docs/native/design.md` §Decided's 15 s row and §Open 2 name the page, say *derived*, not run at 15 s.
Scope: 8 files, every changed line in the fix's list; m1–m5 checked (quinn-proto 0.11.19 `spaces.rs:651`, RFC 9000 §13.3 verbatim). Merged on `claude/release-v0` in a scratch tree: clean, line docs within 12 288 bytes, comment budget ok. CI: `parts` green, gates still running (not waited on).
Minors for the gathering row: m1 `docs/app/decision.md:97`'s keep-alive row names no wait; m2 page §4's "retransmissions leave over `lte`" wants *derived*. `docs/queue/MIGRATION-WHAT-DECIDES-IT-FIX-REVIEW/findings.md`.
For the owner: the fix is right; each Linux line it quotes is in the released source as written, the counts match the raw files, and the native design now says the 15 s ping can mean up to about 15 s of waiting after a network change (worked out, not measured). Nothing else changed.
