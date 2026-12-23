state: done
started: 2026-12-23 19:58 UTC
heartbeat: 2026-12-23 20:05 UTC
by: ie2KxxwH
outputs: docs/queue/OPENING-RUN-SENT-TWICE-FIX-REVIEW/findings.md at 8b5c846c6; reviewed claude/opening-run-sent-twice 51664e7c3, PR 774 not ready (B1)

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

Done, not ready to merge: one blocker. Reviewed `claude/opening-run-sent-twice` at `51664e7c3` (PR 774) blind; findings in `docs/queue/OPENING-RUN-SENT-TWICE-FIX-REVIEW/findings.md`.
Holds: the code is the brief's (a) plus a load-bearing guard; its test passes and kills the old trigger; every client test passes on `claude/release-v0` `f893d7743` merged with the branch; comment budget and line-doc size hold; the protocol (`faba648f8`, 19:43) precedes the first counted row (19:49); the rows recompute (twice 10/12 against 0/12, 1.050x against 1.002x sent for each byte needed, refill FIX - REL -151.5 ms [-177.5, -129.0]). No CI run on the branch (none runs there).
B1: the FIX arm was the trial's tree (`2f051f131`) with `19cec357c`'s whole `downloader.js`, which is the release's downloader (184 insertions, 94 deletions against the trial's), so the rig compared two downloaders, not the fix; the page, the design row and the Result give the numbers to the fix. The fix's hunk alone applies cleanly to the trial's file.
m1: two of the fix's conditions survive mutation (the `owed` guard; `owes`' lower bound); two probes in the findings kill them. m2: a line wrap in `docs/ARCHITECTURE.md`.
Appended: OPENING-RUN-SENT-TWICE-FIX-2 (rerun with the hunk only, the page corrected in place, the two tests) and its review. No line doc touched: this row owns no branch; the fix row updates `docs/lines/client.md`.
Fixtures named by the reviewed page: one series `dbts_b1-q8-g8`, the LTE stand-in, cell X, a 4-core cloud container, headless Chromium; this review ran no visit.
For the owner, in plain words: the fix itself looks right and its test shows the bug it removes, but the measurement compared the old viewer code with the whole newer viewer code plus the fix, not with the fix alone, so its numbers cannot be credited to the fix yet. A short rerun with only the fix changed is queued, along with two missing tests.
