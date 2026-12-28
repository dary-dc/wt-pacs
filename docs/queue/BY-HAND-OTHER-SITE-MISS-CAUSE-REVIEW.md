state: done
started: 2026-12-28 02:58 UTC
heartbeat: 2026-12-28 03:02 UTC
by: YMe2GKjF
outputs: review of claude/by-hand-other-site-miss-cause d032405d01, PR 1089: ready to merge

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

**Done: ready to merge: `claude/by-hand-other-site-miss-cause`, `d032405d01` (draft PR 1089).** Blind: this session wrote none of it. Every count recomputed from the raw rows (`1c483e60d3`), not from the page.
1. The original miss (*derived*, run 52204511224): the way back ran 6.46 s for 27 probes, 0.239 s each, the same as the other phases (0.229–0.252 s). One 2 s timeout would have left room for only about 19 probes, so the `000` was a fast failure. It was probe 19, at about 1798422568.15; the reload was sent at 568.077. The cause holds.
2. Reruns (*measured*): 18 full `listen-http2-bbr` cells, 14,766 probes, 0 not 200/exit 0, 90 reloads. Holds. The workflow change was only the watch lines and the matrix.
3. Stand-in (*measured*): none 0/40,951; same 23/40,013 (1,204 reloads); swap 21/40,269 (1,199); h2 9/26,643 (915 reloads) against h1 0/27,359. Every failure was curl 55, 0.104–0.111 s after the reload was sent. Arms were in a seeded interleave on both runs. That is 1 in 53 (same), 1 in 58 (swap) and 1 in 102 (h2) reloads. In the first, aborted run, both jobs died about 0.097 s after a reload (*inferred*: the failing row was never written).
4. Source (*read*, nginx 1.24.0 and 1.31.11): `c->idle = 1;` in `ngx_http_v2_init`, `ngx_close_idle_connections`, `if (!h2c->processing ...)` finalize. Holds. The RFC 9113 §8.7 quote is verbatim.
5. Minors (doc wording only, no fix row):
   (a) "5.7 ms each": the rows give 6.4–9.3 ms between probes (mean about 7.8 ms). "A few thousand" still holds: about 1,600–3,100 reloads.
   (b) "when the old workers stop" is not timed: `error.log` has 1 s resolution. It should be labelled *read*.
   (c) `c->idle` is never cleared. What makes the difference is `h2c->processing`, not "idle until its first stream".
6. The fix row BY-HAND-RELOAD-HTTP2 and its review are already appended. Its brief claims nothing past §The other site's one miss.
Checks on a scratch merge onto `claude/release-v0` `8f4e57e668`: clean. Line doc 12,199 B. Links: 3 unresolved, the same 3 as the base. Comment budget passes. `gate.sh --quick --no-browser` did not run: the container lacks the built WASM client (prerequisite). CI did not run. Net diff: docs only. No line doc updated: there is no branch of this row's own.
**For the owner:** the earlier finding stands. The one failed request to your other site came from nginx's own reload, not from our server or the page. I recounted every number from the raw data and read the nginx code myself. Three small wording slips in the write-up do not change the conclusion. The work is ready to merge.
