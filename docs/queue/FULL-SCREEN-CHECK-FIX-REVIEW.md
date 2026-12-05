state: done
started: 2026-12-05 18:47 UTC
heartbeat: 2026-12-05 19:41 UTC
by: hLw31ZzR
outputs: findings in this file, no blocker; rows and scripts in docs/queue/FULL-SCREEN-CHECK-FIX-REVIEW/ (idle.log, load.log, merged-idle.log, merged-load.log, merged-mutants.log, unit-mutants.log; repeat.sh and mutants.sh copied unchanged from the row, unit-mutants.sh new). Read: claude/full-screen-check-fix 40234a95c against c299b0c32, and merged into claude/release-2026-12-04 abc59e2c7. Nothing merged, nothing pushed to that branch.
## Result (2026-12-05 19:41 UTC)

No blocker. Fixtures: the gate's 3-frame grey 16-bit HTJ2K series (`repeat.sh`, as `client/viewer/run_check.sh` makes it), headless
Chromium (SwiftShader) on a 4-core cloud container, loopback, `check.mjs --phones` (7 sizes x strip off and on, 14 loads a run);
"loaded" is three `yes` loops beside it. Nothing about a phone is claimed: no phone was used.

1. *Measured*, on the branch `40234a95c`: idle **30 of 30**, loaded **30 of 30** (`idle.log`, `load.log`; 22 s and 27 s a run).
2. *Measured*, on the tree RELEASE-1207 will carry, `claude/release-2026-12-04` `abc59e2c7` with the branch merged (uncommitted; the logs'
   headers name `abc59e2c7`): idle **30 of 30**, loaded **30 of 30** (`merged-idle.log`, `merged-load.log`). The release's own `--phones`
   (the list's checkboxes, the strip's 28 px) took the two fixes with no change.
3. Mutants: the row's three page mutants killed on both trees (`merged-mutants.log`; the branch's in the row's `mutants.log`, not re-run
   there); FULL-SCREEN-REVIEW's seven kinds of `fullscreen.js` mutant rewritten as `unit-mutants.sh`, all seven killed by `fullscreen.test.mjs`.
4. The desktop bar: unchanged to the pixel **by construction**: `git diff c299b0c32 40234a95c` touches only `client/viewer/check.mjs` and
   `docs/lines/client.md`; every file the page serves is byte-identical, so no screenshot was diffed.
5. The fix read against the page: `sliceEl.hidden = false` (viewer.js:240) and `touchOn(...)` (viewer.js:358) run in one task, no top-level
   `await` between them, on the branch and on the release (243, 362): the new wait means "touch is wired", as its comment says. Comment budget ok.

Not blocking:
* M1 (*theory*, not seen in 120 runs): `if (!shown()) tap #view; tap #full` still has a window: shown at 4.95 s after the panel's last
  touch, hidden before Playwright's tap lands (its visibility and stability wait is two frames or more). Touching the bar first, as the
  check already does before the scroll (`pointerdown` on `#bar`, check.mjs:266), restarts the 5 s and closes it. Same at check.mjs:300.
* M2: the branch merges into `claude/release-2026-12-04` with one conflict, `docs/lines/client.md` (both sides add an entry): RELEASE-1207 keeps both.
* N1, a page matter outside this row (layout only): a tap is ignored until the connection and the pair have settled, since touch is wired
  after both `await`s; `touchOn` takes nothing from the pair (*theory*, from reading viewer.js). How long that is on a phone's Wi-Fi is not measured.

**For the owner, in plain words.** The phone check that failed now and then was fixed in the check, not in the page, and I tried to break
the fix without reading its author's numbers first. It passed 120 runs of 14 phone screens each: 60 on its own branch and 60 merged into
the release that will carry it, half of each with the machine kept busy. Three deliberate breakages of full screen still make it fail, so it
still guards what it should. The page itself did not change, so the desktop is the same to the pixel. Two small things remain: the check
could still, very rarely, find the controls about to hide just as it presses full screen (one line closes it), and a real tap in the moment
before the connection settles is ignored by the page; nobody has timed that moment on a phone.

## Resume
2026-12-05 19:41 UTC: done. Next: RELEASE-1207 takes claude/full-screen-check-fix (40234a95c), keeping both entries of docs/lines/client.md.
2026-12-05 19:13 UTC: load.log 30 of 30 on 40234a95c. Running on the merged tree (abc59e2c7 + 40234a95c, uncommitted merge, docs/lines/client.md taken from the release): repeat.sh 30 0 merged-idle.log, 30 3 merged-load.log, mutants.sh merged-mutants.log (the row's script, copied). Next: the result.
2026-12-05 19:00 UTC: idle.log 30 of 30 on 40234a95c; unit-mutants.log 7 of 7 killed. Running: 30 3 load.log. Found: the branch merges into claude/release-2026-12-04 (abc59e2c7) with a conflict in docs/lines/client.md only; check.mjs auto-merges. Next: the same 30+30 on that merged tree (worktree /home/user/merged, CARGO_TARGET_DIR the main checkout's target), the row's 3 page mutants there, the result.
2026-12-05 18:49 UTC: running on 40234a95c (the vendor fetched, series-server and pack-series built): bash docs/queue/FULL-SCREEN-CHECK-FIX-REVIEW/repeat.sh 30 0 idle.log, then 30 3 load.log (the row's repeat.sh, copied unchanged). Next: the desktop bar's boxes against c299b0c32's parent page (check.mjs unchanged page), the mutants re-run, the result.
2026-12-05 18:47 UTC: claimed. Next: read the diff; build; 30 loads of --phones idle and 30 under three busy cores; the desktop bar diffed to the pixel against the base; the mutants re-run.
