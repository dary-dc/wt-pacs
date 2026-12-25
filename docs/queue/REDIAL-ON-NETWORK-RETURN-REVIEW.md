state: done
started: 2026-12-25 06:42 UTC
heartbeat: 2026-12-25 06:48 UTC
by: cwAsUiTQ
outputs: docs/queue/REDIAL-ON-NETWORK-RETURN-REVIEW/findings.md; ready to merge: claude/redial-on-network-return b93e4618e (PR #869)

## Plan

Decides: whether PR #869 (`claude/redial-on-network-return` b93e4618e) is the brief's plan (1), shown, and nothing else.
1. Code: read the diff against `claude/release-v0` 2b7610d05; is it (1) (one wait the event ends, tries unchanged, no flag);
   any simpler form; any new race (two waits at once, a wake that spends a try while down, a double dial with `redial`).
2. Test: run it on the branch; put the test on 2b7610d05 without the fix and see it fail; redo the four mutants.
3. Rerun: the prediction commit before run 51734662226 (its created time, its head 48921a6f4); the run's branch is the
   web view cell plus the wake alone; recompute the wait added at the drop per arm from the committed rows with
   `handover.py trial`; reread the 407 ms round; claims inside the fixtures.
4. Nothing else changed: diff stat of both branches. End "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-25 06:43 UTC: plan pushed; next: code read, test unfixed, mutants, rerun rows
2026-12-25 06:43 UTC: plan pushed; next: code read, test unfixed, mutants, rerun rows
2026-12-25 06:42 UTC: claimed. Next: the brief.

## Result

Done, no blocker. ready to merge: claude/redial-on-network-return, b93e4618e (draft PR #869 into `claude/release-v0`, its base 2b7610d05 still the tip). Not merged.
Code: plan (1) exactly: both bare sleeps after a refused dial end at `networkChanged()`'s moved event; tries, flags, `offline` unchanged; with `change=redial` no second dial. No simpler form found.
Test (*measured*, this container): passes on the branch; on 2b7610d05's `downloader.js` it fails (3); the four mutants each fail it (3, 2, 2, 1). The other two client/transport tests and the comment budget pass. CI did not run; the full gate was not run here.
Rerun (*measured*, behaviour, the emulator's): prediction pushed 05:47:24 UTC before run 51734662226 (05:49:14) on 48921a6f4, the cell's branch plus the wake alone; committed rows equal the artifact; `trial`, `summary` and `lab-get-summary` reproduce their files exactly; §5's table recomputed. 22 refused dials, each next dial 0–2 ms after `cellular`. Fixtures: one Linux runner's Android 36 emulator, WebView 162, 8 rounds × 4 arms; no time is a phone's.
Minors (`docs/queue/REDIAL-ON-NETWORK-RETURN-REVIEW/findings.md`): m1 the 407 ms "at the return" is a slow frame 20.5 s after the return (the trial's window runs to the end), not the return; m2 a network arriving mid-dial is not woken (theory, 0 of 22, nothing done: not observed); m3 the design line's "0.2–0.3 s" vs 0–249 ms; m4 the line doc's #869 row still says "review next". No fix row: m1, m3, m4 are wording; m2 says why.
For the owner: the change does what was asked and nothing else. Its test catches the old behaviour, and the emulator's numbers check out from the raw rows. The one odd 0.4 s pause was a slow picture 20 seconds after the switch, not the switch itself.
