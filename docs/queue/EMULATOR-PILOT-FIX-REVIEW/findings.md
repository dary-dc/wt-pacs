# EMULATOR-PILOT-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of PR 617, `claude/emulator-pilot` at `183f9c832` into `claude/lab-tools`,
against the fix brief (`docs/queue-measure-2026-12-22.md` §EMULATOR-PILOT-FIX), the first review's findings
(`docs/queue/EMULATOR-PILOT-REVIEW/findings.md`) and §Reviews. 2026-12-22.

## What holds (each checked here)

* **Pre-registered before the run.** The re-check landed at `3b1bd42ab` (02:09:23 UTC); the first run of it began 02:10:35
  (run id 50951432465). Between that commit and the counted run's commit `96af735fa`, the page only added the setup-runs table
  and the line for what happens if run 16 also failed. The pace, the browser, the decision on the setting, the predictions
  and the table of outcomes are unchanged.
* **The fix brief, item by item.** (1) Limits, "Why the return differs" and check 3's "unchanged" line name the browser, the
  pace and the setting. (2) Phone's pace `--pace 1000`; `mobile_data_always_on` and the cellular id read before and after
  each round (`rounds.jsonl`) and every 2 s (`watch.jsonl`); the newest Chromium for x86_64 named with its source, revision
  and SHA-256. Keeping the setting as found was decided on the page before the run, quoting AOSP's source as the reason.
  (3) m1: run 12's masked dumps are committed. m2: `distinct_ipv4` is said to be the tool's count. m3: the job fails with no
  round; GitHub runs #15 to #17 are red. (4) The verdict is rewritten with its scope and says "Misses: none".
* **The rows are the run's.** Artifact `emulator-switch` (id 17504274073) of run 50956507934 was downloaded. All 14
  committed files are byte-equal to it, except `server.log`, which is equal once its colour codes are stripped. `run.txt`
  is the session's. `console.jsonl` (empty) and `emulator.log` were not committed.
* **Recomputed from the rows.** `summary.txt`: 10 of 10 `died` to mobile, one re-dial each; 10 of 10 `kept` at the return,
  no re-dial, no move. `watch.jsonl`: 397 readings, `mobile_data_always_on` always `"1"`, cellular always `101`.
  `rounds.jsonl`: round 0 has no reading before it, the setting reads `1` everywhere else, and every round's
  `cellular_inside` is `[101]`. `path.jsonl`: 20 sessions with one remote each, all `127.0.0.1`. `browser.txt` and
  `devtools-version.json`: `org.chromium.chrome` 162.0.8232.0.
* **Code.** `devtools_test.py`, `emulator_networks_test.py` and `handover_test.py` rerun here: 9, 5 and 18 pass. Eight
  mutants were made and each was killed: the intent's tab matched without its URL; a refusal not raised without adb; the URL
  unquoted in the intent; `before[0]`; `after[-1]`; a vanished cellular network dropped from `cellular_inside`; Wi-Fi's id
  read as cellular's (the eighth was a malformed edit, redone). `comment_budget.sh` ok. `check_links.py` leaves the same 3
  unresolved as before. `open_tab`'s new `adb` argument is optional, and its only other caller (`devtools.py` `console`)
  is unchanged. The workflow is still push-to-its-branch only, `contents: read`, no secret, actions pinned; the snapshot is
  fetched by `curl` from the URL the page names, and its hash is kept. Nothing outside the brief changed but the line doc.
* **Not run here.** `scripts/gate.sh`. It stops at the WASM prerequisite in these containers, as the fix row records, and
  only lab Python and docs changed.

## Blockers

None.

## Minor

* **m1. The page's re-check run numbers are not GitHub's.** The page calls the re-check's runs 13, 14, 15 and 16, but GitHub
  numbers them #15, #16, #17 and #18 (ids 50951432465, 50953193505, 50954736429, 50956507934). GitHub #13 and #14 were
  cancelled before the cell ran (`91460fcaf`, `b326582f8`, pushes from the first pilot). Neither table lists them, although
  the setup-runs table says "every one is in the workflow's run list". A reader who opens "run 16" lands on a failed setup
  run. Each row names its commit and `run.txt` names the counted run's id, so nothing is lost. Fix: use GitHub's numbers or
  the ids, and list #13 and #14 as cancelled. The status file's Resume has the same slip.
* **m2. The window mixes two clocks.** "Back on `WIFI` 4.6 to 6.8 s after the return's command" and "path rows run on to
  40.1 to 40.8 s after it" subtract the page's `switches[].at` (the emulator's clock) from the watch's and the server's
  `unix_ms` (the runner's clock). `clocks.txt` puts the emulator 0.51 s behind (one reading, two adb calls). Corrected for
  it, the same rows give 4.1 to 6.3 s and 39.6 to 40.3 s (*derived* here). No outcome changes, and the window still covers
  the phone's 6.5 s. Fix: say which clocks are used, or correct by `clocks.txt` and say so. The Limits line "the times are
  the runner's" should name both clocks.
* **m3. The cause is derived but written as settled.** Measured: the browser (133 and 162) and the round's length (30 s and
  60 s) are ruled out. Derived, not tested: that the always-on cellular network is why the return never reaches the session.
  No arm ran with `mobile_data_always_on` `0`. The page chose before the run, with a reason, not to change the setting, as
  the brief allowed, so the pre-registered outcome ("the fail stands ... not run on the emulator") is right as written.
  But the Verdict's "so the return never reaches the session" and the plain-words "it keeps mobile data switched on ... So
  it cannot stand in" read as established. Fix: label that step *derived*, and name the untested arm in the scope. If the
  phone's value is ever read and is `0`, an emulator run with `0` is the one run that could reopen the event-order study.

## Nit

* **n1.** The diagnosis load did not happen. `devtools.py console` calls `open_tab` without adb, so Chromium's refused new
  tab raised, and `|| true` swallowed the error: `console.jsonl` is empty, yet `driver.log` still says "diagnosis load".
  Nothing counted depends on it (round 0 has 2 sessions, like every other round). The page's note on the diagnosis load's
  third session concerns run 12 only, and could say so.

## Verdict

ready to merge: `claude/emulator-pilot`, `183f9c832` (into `claude/lab-tools`, by whoever the merge rules name; this row
merges nothing). m1 to m3 and n1 are corrections to the page, worth making in the same PR before or at that merge. None
moves an outcome.

## Downstream

* EMULATOR-SWITCH-ORDER: its needs are met. By the pre-registered outcome it ends "not run, the pilot failed (check 3)",
  unless the owner asks for the `mobile_data_always_on 0` arm (m3).
* LOCAL-LINK-ANDROID-EMULATOR: checks 1 and 4 pass on `android-36` with Chrome 133, and now with Chromium 162 too (tabs only
  by intent: DevTools refuses `/json/new` there).

Fixtures: one GitHub `ubuntu-24.04` runner, `android-36` google_apis x86_64, Chromium snapshot `AndroidDesktop_x64`
r1779747 (not Google Chrome), a 60-frame synthetic series, a userspace NAT (slirp), 10 rounds. No time is quoted as a
phone's.
