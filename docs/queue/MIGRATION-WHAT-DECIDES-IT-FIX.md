state: done
started: 2026-12-31 01:41 UTC
heartbeat: 2026-12-31 01:45 UTC
by: Ja1R3hBy
outputs: claude/migration-what-decides-it, a5a8c5d4c6, PR 1105

## Resume

2026-12-31 01:44 UTC: B1 d4980eddda, B2 96a910b974, minors+cut 4bfac091c3 pushed; next docs/lines/app.md, gate --quick, PR 1105 body, done
2026-12-31 01:43 UTC: B1 d4980eddda, B2 96a910b974 pushed (grep of docs/app, native, client: no other keep-alive wait figure rests on it); next m1–m5 and the gz cut, line doc, gate --quick
2026-12-31 01:43 UTC: B1 done at d4980eddda (page §4, §7, README tcp row, rows/2026-12-31-tcp-address-kept.txt); next B2 in docs/native/design.md, then m1–m5 and the cut, line doc, gate --quick
2026-12-31 01:41 UTC: claimed. Next: the brief.

## Result

Done 2026-12-31 on `claude/migration-what-decides-it` (d4980eddda, 96a910b974, 4bfac091c3, a5a8c5d4c6), PR 1105 body updated. `docs/` and `lab/migration/` only; no case or mechanism added.
B1 (*source*, Linux v6.18 fetched 2026-12-31, quoted verbatim; route.c and ip_output.c sha256 match the page's): page §4's TCP paragraph rewritten, marked corrected: retransmission refused in `__tcp_retransmit_skb` (`tcp_output.c:3522` `rebuild_header`), `inet_sk_rebuild_header` only sets `sk_err_soft`, `TCP_MIB_RETRANSSEGS` (`:3580`) unreached; `IpOutNoRoutes` counts new writes in `__ip_queue_xmit`; `backoff` from `tcp_retransmit_timer` in the 2 of 5 runs with `unacked:1`, else `tcp_send_probe0` (`:4576`). Address kept: the review's 3 rows copied to `lab/migration/rows/2026-12-31-tcp-address-kept.txt` (`lte` 5 packets, `TcpRetransSegs` 2–3, `IpOutNoRoutes` 0); §7's limit closed, marked corrected. README `tcp` row annotated.
B2: `docs/native/design.md` §Decided 15 s ping row and §Open 2 name the page and the *derived* wait (up to about 15 s), not run at 15 s. Grep of docs/app, docs/native, docs/client: no other keep-alive wait figure rests on it.
m1 threshold's source `spaces.rs:651` (checked in quinn-proto 0.11.19); m2 RFC 9000 §13.3 quoted; m3 offsets count from a 50 ms poll, phase in effect random; m4 10 ms fit dropped; m5 return timing in §7. Cut: the two gz files folded into `rows/2026-12-31-gap-reader-qlog.txt`.
Changed lines: page §2 (two), §3 (two), §4 TCP paragraph and a new address-kept paragraph, §7 two bullets; README rows list and `tcp` row; native design two rows; lines/app.md one entry; one rows file added, one appended, two gz removed.
Checks: comment budget ok; links 3 unresolved, all pre-existing; no personal path; line docs within 12 288 bytes on the tree merged with release-v0. Full gate stops at the WASM prerequisite here (log on the ledger); CI's run is the gate.
For the owner: the explanation of why TCP sends nothing after Wi-Fi goes now names the right kernel code, and the native design page now says our 15 s ping means an idle reader may wait up to about 15 s to move after a network change (worked out, not yet measured at 15 s).
