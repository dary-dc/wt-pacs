state: done
started: 2026-12-23 05:16 UTC
heartbeat: 2026-12-23 05:20 UTC
by: kjNWf7JW
outputs: claude/work-ledger: docs/queue/QUIC-PART-LEVERS-REVIEW/findings.md; PR 711 reviewed at dac30f484, not merged

## Plan
Decided: review PR 711 (`claude/quic-part-levers` dac30f484) blind against its brief; nothing built, nothing merged.
1. Re-fetch each external source (quinn-proto 0.11.19 crate, RFC 9000, socket(7), sock_reuseport.c v6.12, LB draft -21), check the sha256 prefixes and every quoted line and line number.
2. Re-read each repository quote at base d38be878b (disk-access §8, transport-conclusions §5/§6/§9, ARCHITECTURE, CLIENTS, quic.md §6/§7.6/§7.7, WIRE, native-migration §2, migration-arms-emulated I3).
3. Check the brief's entries R66, R114, R119, R144, C10, N47, N52 all map to a lever; check theory/derived labels.
4. Sweep RULED-OUT-RECHECK's areas and docs/ for other levers closed for want of a browser peer or a raw door; name any missed.
5. Findings as blockers (a wrong quote or verdict, a missed lever) / minors; blockers append the fix rows. End "ready to merge" or the fix rows.

## Resume

2026-12-23 05:16 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23: PR 711 (`claude/quic-part-levers` dac30f484) reviewed blind; not merged; one blocker. Findings: `docs/queue/QUIC-PART-LEVERS-REVIEW/findings.md`.
Holds: all five sources re-fetched, sha256 prefixes match; every quinn-proto 0.11.19 line cited, every RFC 9000 / socket(7) / sock_reuseport.c / draft §9.1 quote, and every repository quote at d38be878b found as written; the brief's seven entries (R66, R114, R119, R144, C10, N47, N52) all mapped; labels in place; merges cleanly, line doc 9 348 bytes.
B1: the client's keep-alive (R10, closed because "the WebTransport API exposes no keep-alive knob") is missed. quinn has `keep_alive_interval`, and migration-arms-emulated.md already says (theory) a keep-alive would rescue C0's fill on Wi-Fi lost, 78 of 80 stalled: the lever most likely to change a move's outcome.
M1: the steering design's encrypted IDs cannot be decoded in a reuseport program at v6.12 (BPF crypto kfuncs: SCHED_CLS, SCHED_ACT, XDP, SYSCALL only); the cost and the owner's line understate it.
m1–m3, n1: FEC and a forecasting receiver missed; RESET_STREAM_AT (no frame in quinn 0.11.19) and the client's controller stay closed; two wording points.
Appended QUIC-PART-LEVERS-FIX and its review. Line doc not touched: the output branch is the author's.
Limits: sources and reading only; nothing run; no phone, no real network change.
For the owner: the page is accurate in what it says, but it leaves out one setting a phone app could use that a browser cannot — keeping the connection alive with small pings — and that is the one most likely to decide whether a moving phone keeps its connection. It also makes the server-side routing idea sound simpler than Linux allows today. A fix row adds both.
