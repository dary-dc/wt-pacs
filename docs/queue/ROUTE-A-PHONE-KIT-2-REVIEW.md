state: done
started: 2026-12-28 01:18 UTC
heartbeat: 2026-12-28 01:23 UTC
by: PmgZuNex
outputs: claude/work-ledger 6176c76d57: findings.md; ROUTE-A-PHONE-KIT-2-FIX and -FIX-REVIEW appended; not merged; no PR

## Resume

2026-12-28 01:21 UTC: 2026-12-28 01:21 UTC: reading claude/route-a-phone-kit-2 a3b295fe9; findings so far: browser DevTools socket shared with every Chrome channel, fill has no δ, δ pairing by zip, foreign WebView renderers; next: tests+mutants, findings file, fix rows
2026-12-28 01:18 UTC: claimed. Next: the brief.

## Result

Done: not ready to merge. `claude/route-a-phone-kit-2` at `a3b295fe9` (PR 1083) has two blockers and two majors; the fix row and its review are appended. Findings: `docs/queue/ROUTE-A-PHONE-KIT-2-REVIEW/findings.md`.
* Holds: the protocol was pushed (`c2fb9f9f4`) before any run. No kit file names `com.android.chrome`, and `run.sh` refuses any browser but Beta, Dev, Canary or Chromium. The arms' proofs hold: `read_test.py` 10 OK, and two mutants redone fail as claimed. Nothing outside the brief changed.
* B1: the browser arm drives DevTools on `chrome_devtools_remote`. Chromium's source gives every Chrome channel that name ("chrome" + "%s_devtools_remote"), so with the owner's stable Chrome running, `cdp.py clear` can empty that browser's cache and close one of its tabs. No call checks which package answered, and `read.py` passes the proof when none answered.
* B2: the fill has no δ (`read.py` skips it). From the dry run's rows, derived: known 5.38 s a GiB, seen 2.22. Outcome row 1 ("the port alone is enough") can also follow from a δ of up to a tenth (about 3.1 s a GiB), which is wider than the predicted port − journal gap of 2.8.
* M1: δ pairs rounds by list position (shown: error 0.5 where it is 0). M2: other apps' WebView renderers are counted into the app arms (theory).
* m1 to m3 (two surviving mutants, an unlabelled processor column, a flags file left on the phone) are for the gathering row.
* Fixtures: no run. Committed rows of two emulator dry runs, one round each. No figure is a phone's.
In plain words: the phone test is sound in what it proves, but two things must change before it runs on your phone. It could clear your everyday Chrome's cache and close one of your tabs. It could also report "the simpler link is as good" when it simply could not see the difference. ROUTE-A-PHONE-KIT-2-FIX is queued to fix both.
