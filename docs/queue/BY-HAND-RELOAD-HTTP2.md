state: started
started: 2026-12-28 03:00 UTC
heartbeat: 2026-12-28 03:03 UTC
by: oxosJ3b4
outputs: claude/by-hand-reload-http2 40e4864f15

## Resume

2026-12-28 03:03 UTC: Pushed 67743f23fa (docs + timed watch) and 40e4864f15 (by-hand.yml trigger on this branch, one run). Next: wait the by-hand run on 40e4864f15 green, then a commit restoring branches: [claude/deploy-by-hand-proof], the line doc, gate, draft PR into claude/release-v0.
2026-12-28 03:01 UTC: Plan (the brief's, words only): BY-HAND.md §8, its undo, §Update's cmp||site each get one clause on what any nginx -s reload does to a new HTTP/2 connection, linked to server-alone.md (PR 1089); head and README line 7 and README §Renewal's 'A reload drops no page' corrected in place; every reload the page makes checked needed; no flag or retry; the watch gets the timed lines of by-hand-reruns.diff; PR 1087 not in release-v0, so §Update's text otherwise left to it. Check: link check, the whole by-hand matrix once on claude/by-hand-reload-http2 (trigger set to it for one push, restored after), green. Next: the edits.
2026-12-28 03:00 UTC: claimed. Next: the brief.

## Result
