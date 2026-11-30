state: done
started: 2026-11-30 17:27 UTC
heartbeat: 2026-11-30 18:25 UTC
by: BMukuXH5
outputs: claude/cache-design-1130 at f753deef (branched from claude/cache-plan 70aba834; extends
  docs/client/evidence/cache-plan.md with §11, and docs/lines/client.md); no PR
## Resume
Done. §11.1 refetch paths, §11.2 reasons tested, §11.3 criteria (before the choice), §11.4 options, §11.5 choice and
proof chain, §11.6 Friday build brief, §11.7 after Friday, §11.8 page view, §11.9 Firefox, §11.10 owner prose,
§11.11 owner's yes or no. Next row: CACHE-DESIGN-1130-REVIEW (blind).
## Result
Run by an Opus session: the row is marked Fable, which cannot run on this account; the coordinator assigned it.
Choice (cache-plan.md §11.5): the downloader keeps each frame's coded bytes once its decode checks true, in OPFS by
createWritable a file a frame (memory where OPFS refuses); a kept frame is dispatched from them, never asked of the
wire. The decoded 256 MiB window stays. It closes refetch paths 1, 2, 4, 5, 6 of §11.1 (rock, keyframe re-ask,
decoder loss, reopen, exact frame); path 3 and the backward waits stay WINDOW-REFETCH-DIAGNOSIS's.
Why coded: a fill writes ~10 MB/s coded against ~358 MB/s decoded (derived); phones promise 5-150 MB/s (source), so
decoded frames slow the fill or are fetched again; coded writes wait on nothing. Revisit = today's refetch minus the
wire (derived). Owner reasons: server, network, radio, simplicity survive; decode work does not (it re-decodes).
Premise changed: the cache lives in the downloader, not the view worker, so it serves both views (VIEW-DECISION moves
nothing). Build brief §11.6: ~1 000 lines out, ~250 in (derived), 9 mutated tests, timed cells named.
Nothing built or timed; Firefox cells unrun (assumptions §11.9).
Owner: (1) lift "no re-decoding" (2026-10-10) for the cache, recommended yes; (2) keep the exact frame too
(design.md "never cached"), recommended yes.
