state: started
started: 2026-12-28 03:00 UTC
heartbeat: 2026-12-28 03:22 UTC
by: oxosJ3b4
outputs: claude/by-hand-reload-http2 8218b82606, draft PR 1091

## Resume

2026-12-28 03:22 UTC: by-hand run 52213891253: 10 of 10 cells green (managed's first attempt a raw.githubusercontent.com 503, rerun green); 6,458 watched probes, all curl exit 0. Next: CI's gate on PR 1091 at 8218b82606 (lab, deploy, parts green; product running), then done.
2026-12-28 03:14 UTC: Draft PR 1091 into claude/release-v0, tip 8218b82606 (trigger restored fbe452cee0, line doc). Next: the rerun of run 52213891253's managed cell green, then ledger.py done with the result.
2026-12-28 03:14 UTC: by-hand run 52213891253 on 40e4864f15: 9 of 10 cells green; managed failed at curl of raw.githubusercontent.com 503 (fetching 8d8f81d40's seccomp profile), not this change; failed job rerun. Next: wait it, restore the trigger, line doc, draft PR. Local gate cannot run (WASM pkg missing, its build fetches tools); link check run: 3 unresolved, as on release-v0.
2026-12-28 03:03 UTC: Pushed 67743f23fa (docs + timed watch) and 40e4864f15 (by-hand.yml trigger on this branch, one run). Next: wait the by-hand run on 40e4864f15 green, then a commit restoring branches: [claude/deploy-by-hand-proof], the line doc, gate, draft PR into claude/release-v0.
2026-12-28 03:01 UTC: Plan (the brief's, words only): BY-HAND.md §8, its undo, §Update's cmp||site each get one clause on what any nginx -s reload does to a new HTTP/2 connection, linked to server-alone.md (PR 1089); head and README line 7 and README §Renewal's 'A reload drops no page' corrected in place; every reload the page makes checked needed; no flag or retry; the watch gets the timed lines of by-hand-reruns.diff; PR 1087 not in release-v0, so §Update's text otherwise left to it. Check: link check, the whole by-hand matrix once on claude/by-hand-reload-http2 (trigger set to it for one push, restored after), green. Next: the edits.
2026-12-28 03:00 UTC: claimed. Next: the brief.

## Result
