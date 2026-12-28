state: started
started: 2026-12-28 02:58 UTC
heartbeat: 2026-12-28 03:02 UTC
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

2026-12-28 03:02 UTC: 03:30 UTC: all of 1-4 hold; PR 1089 diff read (docs only, workflows restored, reruns diff watch+matrix only); RFC 9113 8.7 quote verbatim; merge with release-v0 clean, line doc 12199 B, links 3 pre-existing. Minors: '5.7 ms each' rows give 6.4-9.3 ms; 'when the old workers stop' not timed (error.log 1 s); c->idle never cleared, the processing count decides. Next: gate --quick on merged tree, result, done
2026-12-28 03:00 UTC: 03:20 UTC: stand-in recounted from raw rows: none 0/40951, same 23/40013 (1220 reloads), swap 21/40269 (1215), h2 9/26643 (915) vs h1 0/27359 (917), all curl 55, 0.104-0.111 s after reload sent; first run's two deaths ~0.097 s after a B-C reload (inferred, row not written); nginx 1.24.0 and 1.31.11 source read: holds. Next: PR 1089 diff and evidence section, fix row brief
2026-12-28 02:59 UTC: 03:08 UTC: plan pushed; original miss re-derived (back phase 0.239 s/probe, 19th probe ~568.15 vs reload 568.077: fast failure, holds); by-hand reruns recounted 14766/0/90 reloads, 18 full cells: holds. Next: stand-in rows (runs 52209545945, 52209834848, 52210530002), nginx source, evidence section on PR 1089
2026-12-28 02:58 UTC: claimed. Next: the brief.

## Result
