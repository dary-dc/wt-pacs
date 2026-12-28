state: done
started: 2026-12-28 03:00 UTC
heartbeat: 2026-12-28 03:40 UTC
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

Done: draft PR 1091 (`claude/by-hand-reload-http2` at `8218b82606`, into `claude/release-v0`).
Words only, the brief's plan (1). `deploy/BY-HAND.md`'s head, §8, §8's undo and §Update now say that any `nginx -s reload` can close a new HTTP/2 connection to any of nginx's sites, if it opens just as the old workers stop. The rate is 1 in 50 to 1 in 100 reloads (*measured* on the runner's nginx 1.24.0 stand-in; none over HTTP/1.1). `deploy/README.md` line 7 is corrected the same way. Its §Renewal said "A reload drops no page"; that is corrected in place to "drops no request in flight", with what it missed, because compose's nginx serves HTTP/2 too.
Each link names `server-alone.md` and its section by name. The section arrives with PR 1089, which is not in `claude/release-v0` yet.
No reload is needless (*read*). §8 takes the site, its undo drops it, and an update or a way back reloads only when `cmp` finds the site changed. The renewal hook restarts the server and reloads nothing. No flag or retry was added, and the proof's check stays strict.
The proof's watch now records each probe's start time (epoch s) and curl's exit code, as in `by-hand-reruns.diff`, and §What the proof ran describes it.
PR 1087 is not in `claude/release-v0`, so §Update's text is otherwise left to it.
Checks:
- The whole by-hand matrix ran once on this branch, run 52213891253 at `40e4864f15`. The trigger was set to this branch for that commit and put back in `fbe452cee0`. All 10 cells are green. The managed cell's first attempt failed on a 503 from raw.githubusercontent.com, not on this change, and its rerun was green. 6,458 watched probes, all curl exit 0.
- Link check: 3 unresolved, the same as on `claude/release-v0`.
- CI's gate on `8218b82606` is green (product, lab, deploy, parts). The local gate could not run: the WASM client is missing and its build fetches tools.
For the owner: the by-hand page used to promise that nothing else on the host is disturbed. That is not quite true. Every nginx reload, ours or anyone's, can now and then drop a browser connection that opens in the very instant of the reload, on any HTTP/2 site of that nginx. The pages now say so where they reload. Nothing was added to work around it, because reloading is the only way nginx takes a new site.
