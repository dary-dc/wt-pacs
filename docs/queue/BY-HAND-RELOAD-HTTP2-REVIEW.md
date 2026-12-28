state: done
started: 2026-12-28 03:42 UTC
heartbeat: 2026-12-28 03:46 UTC
by: KntmgC9g
outputs: review of claude/by-hand-reload-http2 8218b82606, PR 1091; findings docs/queue/BY-HAND-RELOAD-HTTP2-REVIEW/findings.md

## Plan

Blind review (§Reviews) of PR 1091, `claude/by-hand-reload-http2` at `8218b82606`, against the brief and its plan (1)-(2).
1. Read `server-alone.md` §The other site's one miss (PR 1089's branch): what it measured and what it read.
2. Each clause the diff adds or changes in `deploy/BY-HAND.md` and `deploy/README.md` checked to say only that.
3. The watch's line in `by-hand.yml` against `by-hand-reruns.diff`'s watch lines; read in run 52213891253's rows (logs/artifacts): timed probes, curl exit codes, the 6,458 count recomputed.
4. Every reload the page makes checked needed; no flag or retry; the proof's check still strict; nothing outside the brief changed.
5. Link check; merge-preview onto `claude/release-v0` and the gate's line-doc size step there; CI's gate on the PR read.
Ends "ready to merge: branch, commit" or fix rows (appended with their reviews). Not merged.

## Resume

2026-12-28 03:46 UTC: Findings pushed (docs/queue/BY-HAND-RELOAD-HTTP2-REVIEW/findings.md): no blocker, ready to merge 8218b82606 after PR 1089; m1-m3 minors. Next: ledger.py done.
2026-12-28 03:42 UTC: claimed. Next: the brief.

## Result

Done: no blocker. **Ready to merge: `claude/by-hand-reload-http2`, `8218b82606`** (draft PR 1091, into `claude/release-v0`), after PR 1089, which brings the section its new links name. Not merged.
Blind review, read against the brief and its plan. Each new clause in `deploy/BY-HAND.md` (the head, §8, §8's undo, §Update, §What the proof ran) and in `deploy/README.md` (line 7, §Renewal) says only what `server-alone.md` §The other site's one miss measured (1 in 50 to 1 in 100 reloads on the runner's nginx 1.24.0, none over HTTP/1.1) or read (a new connection whose request is not yet read is closed). Each is labelled. "Drops no page" is corrected in place.
Every reload the page makes is needed (*read*). No flag or retry was added, and the strict check is unchanged. The watch's lines are the same as in `by-hand-reruns.diff`.
The watch in run 52213891253: 6,458 probes, all curl exit 0, one answer per cell (recomputed from the job logs). Each line carries its epoch time, 0.255 s apart on average (`listen-http2-bbr`'s `watch.log`). A mutant log with one exit-55 miss is caught.
CI is green on `8218b82606`. The merge preview is clean, the line docs fit (`release.md` 12,196 B), and links show 3 unresolved, as on the base. PR 1087 merges on top cleanly. PR 1089 conflicts only on one line of `docs/lines/release.md`; the one-sentence fix is in the findings (12,226 B). The local gate was not run.
Minors for the gathering row: m1 "0.2 s apart" is really about 0.25 s, and the exit code is the other site's probe only; m2 §8's "as any of nginx"; m3 README's indent. Findings: `docs/queue/BY-HAND-RELOAD-HTTP2-REVIEW/findings.md`. The row has no branch of its own, so no line doc was changed.
For the owner: the pages now say plainly, where they reload nginx, that a reload by anyone can sometimes drop one browser connection that is just opening on a site served over HTTP/2. Each statement matches what was measured and read. The change is safe to take once PR 1089 is in.
