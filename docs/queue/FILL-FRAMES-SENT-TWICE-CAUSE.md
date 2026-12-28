state: started
started: 2026-12-28 02:01 UTC
heartbeat: 2026-12-28 02:11 UTC
by: ixN8DeTb
outputs: claude/fill-frames-sent-twice 4f5f2b0c9a

## Resume

2026-12-28 02:11 UTC: Cause: the server's (181 of 181 twice frames were fill-written then asked). Fix 971ad2cd40 (link.rs ranks_up), test mutated twice; server tests green here. Protocol pushed 4f5f2b0c9a (docs/transport/evidence/ask-for-a-frame-the-fill-wrote.md). Next: named-link.sh SERVERS pairs + workflow fill-frames-sent-twice.yml on claude/fill-frames-sent-twice, run, count with twice.py.
2026-12-28 02:04 UTC: Read: server side (2). Relay log of run 52200230052: 181 frames twice in 26 sessions, 1 fill each; server.out fill_misses=11 in session 1 = the fill wrote 0..10 into quinn before the asks, the asks wrote 2..10 again at ask rank. Next: evidence page + link.rs fix (an ask for a frame whose fill stream is still unacked raises its priority, no second write) on claude/fill-frames-sent-twice (from claude/iphone-scheme-check-stall d88c05ddec).
2026-12-28 02:01 UTC: claimed. Next: the brief.

## Result
