state: started
started: 2026-12-28 02:01 UTC
heartbeat: 2026-12-28 02:55 UTC
by: ixN8DeTb
outputs: claude/fill-frames-sent-twice 072562f9d6, run 52209410254

## Resume

2026-12-28 02:55 UTC: Run 52209410254 on its visits at 02:55Z (builds passed). Next: as before.
2026-12-28 02:26 UTC: Run 52207809574 failed at the base server's build (macos_build.py's swaps undone by the checkout); fixed 072562f9d6, run 52209410254 started 02:27Z. Next: wait for it (gh api .../actions/runs/52209410254), download artifact fill-frames-sent-twice-ios27 into docs/transport/evidence/ask-for-a-frame-the-fill-wrote/runs/52209410254-072562f9d/, count with twice.py relay.log path.jsonl visits.txt.
2026-12-28 02:15 UTC: Docs pushed (WIRE.md, transport design rule, scheme page pointer). Gate --quick stops at prerequisites here (no WASM build; not installed per procedure); server tests (default, telemetry, no-default check), comment budget, link check run by hand and pass. Waiting on run 52207809574. Next: download artifact into docs/transport/evidence/ask-for-a-frame-the-fill-wrote/runs/52207809574/, count with twice.py relay.log path.jsonl visits.txt, results+verdict, line doc, draft PR into claude/iphone-scheme-check-stall, done.
2026-12-28 02:13 UTC: Correction: protocol commit is 3981210102 (not 4f5f2b0c9a). Run 52207809574 at 577720fda4 (job fill-frames-sent-twice.yml, SERVERS='base fix', 24 visits) started ~02:58Z; later commits [skip ci] (comment only). Next: when done, gh api .../actions/runs/52207809574/artifacts, download into docs/transport/evidence/ask-for-a-frame-the-fill-wrote/runs/52207809574/, then twice.py relay.log path.jsonl visits.txt.
2026-12-28 02:11 UTC: Cause: the server's (181 of 181 twice frames were fill-written then asked). Fix 971ad2cd40 (link.rs ranks_up), test mutated twice; server tests green here. Protocol pushed 4f5f2b0c9a (docs/transport/evidence/ask-for-a-frame-the-fill-wrote.md). Next: named-link.sh SERVERS pairs + workflow fill-frames-sent-twice.yml on claude/fill-frames-sent-twice, run, count with twice.py.
2026-12-28 02:04 UTC: Read: server side (2). Relay log of run 52200230052: 181 frames twice in 26 sessions, 1 fill each; server.out fill_misses=11 in session 1 = the fill wrote 0..10 into quinn before the asks, the asks wrote 2..10 again at ask rank. Next: evidence page + link.rs fix (an ask for a frame whose fill stream is still unacked raises its priority, no second write) on claude/fill-frames-sent-twice (from claude/iphone-scheme-check-stall d88c05ddec).
2026-12-28 02:01 UTC: claimed. Next: the brief.

## Result
