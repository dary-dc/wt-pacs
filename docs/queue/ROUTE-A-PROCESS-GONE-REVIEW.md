state: done
started: 2026-12-27 20:45 UTC
heartbeat: 2026-12-27 20:51 UTC
by: itERM3A3
outputs: claude/work-ledger, docs/queue/ROUTE-A-PROCESS-GONE-REVIEW/findings.md; fix rows appended

## Plan

Blind review of ROUTE-A-PROCESS-GONE (by 2TWJTkWY; this session wrote none of it), `claude/route-a-process-gone` `4003359539`, PR 1077 into `claude/app-docs-gather`.
Decided: read and recompute only, no new run unless a death or mutant cannot be read from the kept rows (then a rerun of the existing workflow on a review branch).
1. Page before rows: the protocol commit `7bab70623` precedes the counted runs 52161237666 and 52166268888 (commit times, run head SHAs); later protocol edits named.
2. Each death proved: per cause and system, the rows show the process ended (a new renderer/web content pid, the system's callback logged, `am kill`/crash evidence), not only "recovered".
3. Each mutant: `recover=none` rows show the Android app ending and iOS blank as claimed, on the same build.
4. Counts recomputed from the raw rows (27 of 27, 4 to 26 of 56 unwritten, nothing re-sent, the 16 MiB ring).
5. Code: the shells' change within the brief, the simpler form looked for, comment budget.
Ends "ready to merge: branch, commit" or fix rows appended to the queue file.

## Resume

2026-12-27 20:49 UTC: rows and run 52166268888's artifact read; iOS fill deaths all after the wire (relay log), findings next in docs/queue/ROUTE-A-PROCESS-GONE-REVIEW/findings.md
2026-12-27 20:45 UTC: claimed. Next: the brief.

## Result

Done 12-27: not ready to merge, one blocker. Reviewed `claude/route-a-process-gone` `4003359539` (PR 1077) blind; findings in `docs/queue/ROUTE-A-PROCESS-GONE-REVIEW/findings.md`.
Holds (rows, logs and run 52166268888's artifact read; nothing rerun): the protocol `7bab70623` precedes both counted runs; all 27 deaths happened, each proved (ids gone or the shell's event, logcat agreeing); every asked slice painted; Android re-sent 8, 4, 26 after the fill, 0 after rest and app (recomputed); the shared session closed then freed at each death; both mutants as stated (iOS black, no new `WebContent`; Android home screen and logcat-crash's "crash wasn't handled by all associated webviews").
B1: no iOS kill was in a fill. The relay log shows every iOS "fill" kill after the last frame and with the cache full; round 1's prose ("1 frame when the page died") is wrong, the dying page had taken the other 55 2.4 s before. In-fill recovery on iOS is unshown.
M1: the shared ring's leak was found without its fix row. Minors m1–m5: the protocol's fill and memory cells rewritten after the tools' run without the old words; the Android mutant's crash line only in an expiring artifact; the ring count labelled measured but only counts openings; one new unresolved path (`carrier/src/android.rs`) on the merged tree; the iOS page closing its own socket after one frame, untraced.
Appended: ROUTE-A-PROCESS-GONE-FIX and its review; SHARED-RING-PER-PAGE-LIFE and its review. Nothing merged; no line doc changed (a review with no output branch).
For the owner: the apps do come back after their page is killed, on both systems, and the test without the fix fails as it should. But on iPhone the test only killed the page after it had finished downloading, so the case "killed mid-download" is not shown there yet; one short rerun fixes that. Separately, Android's shared-memory link keeps 16 MiB per lost page; a fix row is queued.
