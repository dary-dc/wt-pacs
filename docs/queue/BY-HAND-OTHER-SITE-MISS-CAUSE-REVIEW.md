state: started
started: 2026-12-28 02:58 UTC
heartbeat: 2026-12-28 02:58 UTC
by: YMe2GKjF
outputs: (none yet)

## Plan

Decided: whether BY-HAND-OTHER-SITE-MISS-CAUSE's cause (nginx's own reload fails a new HTTP/2 connection) stands on its rows.
1. The original miss: re-read run 52204511224's `listen-http2-bbr` rows against the trace; recompute where the `000` fell and whether it was fast.
2. The reruns: recount probes, failures and reloads from the raw rows of every by-hand run.
3. The stand-in: recount each arm's probes and failures, curl exit codes and the gap from reload to failure, from its raw rows; check the arms were interleaved and nothing of ours ran.
4. The source reading: open nginx 1.24.0's `ngx_http_v2.c` and check the idle-connection claim.
5. The evidence section and the fix row's brief against what 1-4 found; claims beyond the fixtures.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-28 02:58 UTC: claimed. Next: the brief.

## Result
