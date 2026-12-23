state: done
started: 2026-12-23 05:56 UTC
heartbeat: 2026-12-23 05:59 UTC
by: 7SMQvXzu
outputs: findings docs/queue/QUIC-PART-LEVERS-FIX-REVIEW/findings.md (work-ledger 30a2e9ab5); reviewed claude/quic-part-levers badf76cfe, PR 711; not merged

## Resume

2026-12-23 05:58 UTC: 06:10 UTC: every new quote re-read and found (quinn 0.11.19, crypto.c v6.12, repo); merged tree within 12 288; one new defect: §1.5 option 3 (TC sk_assign) is undone by reuseport re-selection at v6.12 (inet_steal_sock). Next: findings.md, fix rows, done.
2026-12-23 05:56 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23: B1, M1, m1–m3, n1 closed on `claude/quic-part-levers` at `badf76cfe` (PR 711); one new major, N1; not ready to merge.
Re-read at the source: quinn-proto 0.11.19 (keep-alive doc :261–266, 30 s idle :376, the timer reset on receipt only :1938, the PING :1205–1207, the path rule :3068, no RESET_STREAM_AT in frame.rs), kernel/bpf/crypto.c v6.12 (sha256 42224d219be6, :383–386), and every repository quote: all found at their pins. Nothing else changed (three files).
N1: §1.5's option 3, new in the fix (a TC program decrypts the ID and assigns the socket), does not work as written at v6.12: inet_steal_sock re-runs reuseport selection for an unconnected UDP socket in a reuseport group (include/net/inet_hashtables.h, net/ipv4/inet_hashtables.c:351–367, net/ipv4/udp.c:2425), so the group's program or hash replaces the TC choice. The verdict does not move.
Fix rows QUIC-PART-LEVERS-FIX-2 and its review appended: `docs/queue/QUIC-PART-LEVERS-FIX-REVIEW/findings.md`.
Merged tree onto claude/release-v0 (d38be878b): no conflict, docs/lines/native.md 9 451 bytes, check_links the base's 3 unresolved. The line doc's "their blind review next" is FIX-2's to update (not this row's branch).
Limits: sources and reading only; nothing built or run; no phone, no real network change.
For the owner: the fix did what the first review asked, and every new quote checks out. One of the four server-side routing options it added would not work on the Linux version the page names: the kernel re-picks the socket after the early program chooses it. A short fix row corrects that one option. Nothing about the phone or the recommendation changes.
