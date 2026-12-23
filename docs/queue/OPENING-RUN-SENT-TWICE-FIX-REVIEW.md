state: started
started: 2026-12-23 19:58 UTC
heartbeat: 2026-12-23 20:02 UTC
by: ie2KxxwH
outputs: (none yet)

## Plan

Decides: whether `claude/opening-run-sent-twice` at `51664e7c3` (PR 774) is ready to merge into `claude/release-v0`.
1. Diff against its base: only `downloader.js`'s trigger, its test, the protocol page and `lab/next-run/` change.
2. Test rerun; mutants redone (old trigger back; `owes` off by one at `from` and at `to`); a lost-frame case read.
3. Simpler form looked for (the brief's (a) one-line move; is the helper needed).
4. Protocol page pushed before the first counted row (commit order); rows recomputed from `count-1223.jsonl`:
   twice-written visits, bytes ratio, refill difference and interval; inside the fixtures named.
5. CI read on the branch / a `claude/release-*` push; line-doc size on a scratch merge.
Ends "ready to merge: branch, commit" or the fix rows and their reviews.

## Resume

2026-12-23 20:02 UTC: Found B1: the FIX arm ran release-v0's whole downloader.js (19cec357c's file, 175+/39- over the trial's base, the trial's lab keys gone) on the trial tree at 2f051f131, against REL's trial downloader: not the fix alone; the one hunk applies cleanly to the trial's file. Next: rows recomputed, commit order, CI, then findings + fix row
2026-12-23 20:02 UTC: Code read; test passes at 51664e7c3; mutants: old trigger killed by the test, owed guard and owes' from bound survive it, both killed by two probes (in scratch, to go into findings). Next: protocol commit order, rows recomputed from lab/next-run/rows/count-1223.jsonl, CI
2026-12-23 19:58 UTC: claimed. Next: the brief.

## Result
