# APP-DEATH-ON-THE-PORT-CAUSE-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/app-death-on-the-port` at `fd7c441c6` (draft PR 1079, into
`claude/route-a-app-shared-memory`), against the brief and its plan, 2026-12-27.

## What was checked

* **Protocol before the run.** `b176d9cc5` (the page's decision, predictions, protocol) is the parent of `54e7c4454` (the
  workflow); run 52174132949 is a `push` run on `54e7c4454`, created 21:28:11 UTC, after both. Pushed before the first
  counted run: yes.
* **Rows are the artifact's.** Artifact 18002651782 downloaded: `rows.jsonl`, `all-visits.txt`, `device.txt` are byte for byte
  the committed ones under `docs/app/evidence/app-death-on-the-port/run-52174132949/`. No `death-*.txt` and no
  `out/app/crash.txt` in it, and the upload paths take both, so none was written.
* **The count, recomputed from `rows.jsonl`.** 40 rows: 20 stock 133 `journal` fills, each `pid_start == pid_end`,
  `crash_lines` 0, 56 of 56 exact, `carried` asked `app`, not allowlisted, link `messages` (the fall to the port); 10 snapshot
  162 `port` fills (56 of 56) and 10 on demand (3 of 3), all alive. The snapshot's order is the one
  `random.Random(20261228).sample(...)` gives, rerun here. Main log: 40 `Start proc …net.wtpacs.pagewhole`, no `FATAL
  EXCEPTION`, no `tag=data_app_crash`; the three non-`init` `Sending signal` lines are another app's processes (1710, 3502,
  started as `com.google.android.googlequicksearchbox`) and one from `system_server`. The page's claims hold.
* **The derived bound.** (53/54)^40 = 0.473: the page's 47 % recomputes.
* **The one code change** (`links.sh`, three lines). Run on a stub `adb` in five cases: same pid and no crash line writes
  nothing; pid gone, pid changed, or a crash line writes `death-<t>-pid-<p>.txt` with exactly that pid's lines (the stub's
  `FATAL EXCEPTION` and its frame; another pid's lines and `system_server`'s `has died` excluded); no start pid writes an
  empty `pid-none` file. The run's 40 alive visits wrote none: no false death. `bash -n` passes.
* **Nothing outside the brief changed**: the workflow (new, push to its branch only, `contents: read`, actions pinned by
  commit, no secret), the evidence page and its rows, the three doc lines corrected in place, `links.sh`. `docs/app`,
  `docs/native`, `docs/client` grepped for the death: every mention now points at the rerun.
* **Gate parts here**, on the branch and on a scratch `--no-ff` merge onto `claude/route-a-app-shared-memory`'s tip
  (`e28366516`, merged clean): comment budget ok; every line doc within 12 288 bytes; `check_links.py` 3 unresolved, the
  same 3 on the base (not this PR); `check_personal_paths.sh` flags only `lab/shells/capacitor/rows/` (not this PR), none of
  this PR's files. The full gate was not run here (the row's own log says its prerequisites are missing); CI's gate does
  not run on a PR into this base.

## Blockers

None.

## Minors (none needs a fix row; for the row that gathers minors)

* **m1.** The 47 % applies the whole run's 1-in-54 to all 40 visits. For the visit that died alone (1 death in its 3 earlier
  runs, 20 more here) the chance of 20 clean visits at 1 in 23 is (22/23)^20 = 0.41 (*derived*). Same conclusion; the
  sentence could name which rate it uses.
* **m2.** Run 2's own main log (artifact 17997732966, still downloadable) narrows the cause more than the page says:
  `DropBoxManagerService: add tag=data_app_crash` at 20:07:35.912, then `Process net.wtpacs.pagewhole (pid 5390) has died:
  prcp CRE`, while the renderer (`sandboxed_process0`, pid 5413) was alive and killed after it as `isolated not needed`
  (*measured*, that log). So it was an uncaught Java exception in the app's process, not a native crash and not the
  renderer's death. DropBox keeps such an entry's whole stack, and neither `logcat -c` nor `pm clear` clears it: printing
  `dumpsys dropbox --print data_app_crash` at a death would be a second copy of the stack (*theory*, not tried here).
* **m3.** Both steps ran the carrier before the base's `ce68539be` (`Carrier.onMessage` drops a non-text message: B2 of
  ROUTE-A-APP-SHARED-MEMORY-REVIEW, the same uncaught-exception death). The page does not say whether that path could be
  run 2's. Not read here: the rows count what the carrier posts (`postedTexts`, `postedArrays`), not what the page posts
  to it, so they cannot answer it.

## Verdict

ready to merge: claude/app-death-on-the-port, fd7c441c6
