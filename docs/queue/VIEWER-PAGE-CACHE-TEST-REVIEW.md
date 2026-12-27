state: done
started: 2026-12-27 04:52 UTC
heartbeat: 2026-12-27 04:58 UTC
by: Be6ovXgP
outputs: review of claude/viewer-page-cache-test 562a1f7e45 (PR 1049); ledger docs/queue/VIEWER-PAGE-CACHE-TEST-REVIEW/ 14cf37fc86

## Plan

Decided: a blind review of PR 1049 (`claude/viewer-page-cache-test` 562a1f7e45), tests only, against the brief's plan.
1. The diff from `claude/test-gaps-2` 41966600f: tests and docs only, nothing outside the brief.
2. CI's gate runs read for f19bdf0092 (green), 64dca31961 (C14, red at the new assertion), 678e6021f4 (C15, red), 562a1f7e45 (green).
3. The mutants redone from `docs/queue/TEST-GAPS-2/mutants.py`: the planted commits equal C14 and C15 exactly.
4. The stand-in named as the page says (admission.md §2026-12-27), its limits; the 12-22 correction in place.
5. The simpler form looked for; the rows in the ledger recomputed against the Result's counts.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-27 04:54 UTC: 04:58: diff read (tests+docs only, viewer.js net zero), mutants equal C14/C15, CI runs read (f19bdf/562a1f green; 64dca3 red only at the new assertion; 678e60 red at all three ways), ledger rows recomputed: all match. Next: local rerun of --leave base/C14/C15 at 562a1f7e45 in /tmp/rv worktree, then findings + done.
2026-12-27 04:52 UTC: claimed. Next: the brief.

## Result

Done 12-27, blind review of PR 1049 (`claude/viewer-page-cache-test` 562a1f7e45): no blocker. ready to merge: claude/viewer-page-cache-test, 562a1f7e45
Read: tests and docs only (viewer.js net unchanged, nothing in server/); the planted commits equal C14 and C15 of TEST-GAPS-2/mutants.py exactly.
CI's gate (Chromium 141), job logs read: f19bdf0092 and 562a1f7e45 green with --leave run; C14 64dca31961 red once, at the new assertion; C15 678e6021f4 red at all three ways. ci.tsv matches every job.
The row's rows recomputed: real cache on 159 base 8/8, C14 0/8, C15 8/8 green; stand-in base 6/6, C14 0/6, C15 0/6: as the page and Result say.
Rerun here (measured): 562a1f7e45, 9 runs interleaved, Chromium 159: base 3/3 green, C14 3/3 red, C15 3/3 red, each at the stand-in.
The stand-in (dispatched persisted pagehide/pageshow) is named with what it lacks; the 12-22 "no page restored" claim is corrected in place.
Merged onto claude/release-v0 in a scratch tree: no conflict, line docs within size, comment budget ok.
Minors, no fix row (gathered later): m1 the reload 1 s after the fresh page's close may false-red under load (theory); m2 the plain-page probes have no rows; m3 a client/README.md sentence does not parse; n1 a repeated regex.
Fixtures: the gate's 3-frame grey-16 series, TS client only (no WASM build here), loopback, 4-core container, no GPU, no phone; behaviour only.
Findings and rows: docs/queue/VIEWER-PAGE-CACHE-TEST-REVIEW/ (14cf37fc86).
For the owner: the new check really does catch both of the page's back-button lines being removed, on the gate's Chrome and on a newer one; it is safe to take into the release. No decision asked.
