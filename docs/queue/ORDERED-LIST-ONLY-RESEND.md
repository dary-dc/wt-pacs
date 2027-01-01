state: started
started: 2027-01-01 02:31 UTC
heartbeat: 2027-01-01 03:44 UTC
by: 6gbuRRLF
outputs: claude/ordered-list-only, 27eebeff2a, PR 1110

## Plan

Decided by the brief: merge the release, drop a passed frame, rename `forget` to `resend`, the why in `WIRE.md`.
1. Merge `origin/claude/release-v0` (PR 1102 in it) into `claude/ordered-list-only` `--no-ff`; resolve conflicts keeping both sides' intent; push.
2. Page: when a newer list leaves out a frame still waited for, settle that wait as passed (no error); the newest list's own frames always come; a passed frame that lands anyway is kept. Read the viewer for any need of the passed frame first (stop if one).
3. Retire the check's "a replaced want keeps the frame it asked" (evidence page line corrected, dated); add "the last step always lands", repeated enough to catch 1 in 5 (theory: 20 runs miss with p=0.8^20 ~ 1%), mutated.
4. Rename `forget` -> `resend` on wire, page, server, WASM, tests, docs; `git grep -i forget` checks none is left in these.
5. `docs/WIRE.md` §The list: why `resend` exists, a few lines.
6. Gate here (`--quick --no-browser`, what the container runs), push, read the CI product job on the PR.

## Resume

2027-01-01 03:44 UTC: 2027-01-01 03:44 UTC: waiting on CI run 53082900938 gate (product) on 27eebeff2a; run_wire.sh ts/ws arms pass here (wasm arms need pkg/). Then the result and done
2027-01-01 03:34 UTC: 2027-01-01 03:34 UTC: CI run 53080797161 on 3ae3ac31e9: product passed every viewer check over ts and wasm, then red at perf_counts (client asks 24 -> 0: the counter counted request_frame/stream_frames only). Counter ported to want at 27eebeff2a, 9 as in the baseline here. Next: read gate (product) on it, then done
2027-01-01 03:32 UTC: 2027-01-01 03:32 UTC: waiting on CI run 53080797161's gate (product) on 3ae3ac31e9; then the result and done
2027-01-01 03:14 UTC: 2027-01-01 03:14 UTC: CI on 3567e25599 red at the line-doc bound (transport.md 12341 B), trimmed at 3ae3ac31e9 (12276 B). Next: read gate (product) of the run on 3ae3ac31e9 (gh api 'repos/dary-dc/wt-pacs/actions/runs?head_sha=3ae3ac31e9...'), then done
2027-01-01 03:06 UTC: 2027-01-01 04:55 UTC: line doc at 3567e25599. CI run 53078407349 (1b4ff975c0): deploy, parts success; native, lab failure (not ported); product running. Next: read product job of 53078407349 and of the run on 3567e25599, then done
2027-01-01 02:56 UTC: 2027-01-01 04:40 UTC: local: server 206/4, node, TS, every ts browser check of run_check.sh green at 1b4ff975c0; gate here stops at the WASM prerequisite (log pushed). Next: read CI run 53078407349 on PR 1110 (gh api repos/dary-dc/wt-pacs/actions/runs/53078407349/jobs), then the line doc and done
2027-01-01 02:51 UTC: 2027-01-01 04:10 UTC: step 5 done at 1b4ff975c0. Next: step 6, scripts/gate.sh --quick --no-browser --brief --log /tmp/wt-ledger/docs/queue/ORDERED-LIST-ONLY-RESEND/gate.log, the ts browser arms of run_check.sh by hand, then CI on PR 1110
2027-01-01 02:50 UTC: 2027-01-01 04:00 UTC: step 4 done at 3b70694d49: forget renamed resend (server 206/4 ignored, TS tests, node tests pass; session.js repinned; WASM cargo check native). Next: step 5, WIRE.md §The list why resend exists; then gate --quick --no-browser and the ts browser checks, push, open CI
2027-01-01 02:46 UTC: 2027-01-01 03:35 UTC: step 2-3 done at 9e8ebedec8: store settles a passed step (node test + check on 20 fresh pages, mutant killed 3/3, 100 pages green with the fix); evidence line corrected. Next: step 4, rename forget -> resend (git grep -n -i forget -- server client docs/WIRE.md common)
2027-01-01 02:35 UTC: 2027-01-01 02:55 UTC: step 1 done: release merged at 05b9cbd0f1 (conflicts in downloader.js and its test resolved, keep guard dropped; client unit tests pass). Next: step 2, the passed frame in downloader.js sendList and the viewer's controller.show
2027-01-01 02:31 UTC: claimed. Next: the brief.

## Result
