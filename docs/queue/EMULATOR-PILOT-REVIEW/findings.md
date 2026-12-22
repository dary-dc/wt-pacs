# EMULATOR-PILOT-REVIEW: findings

Blind review (this session wrote none of the work) of PR 617, `claude/emulator-pilot` at `c2578c37b` into `claude/lab-tools`,
against the queue's brief (`docs/queue-measure-2026-12-22.md` §EMULATOR-PILOT) and §Reviews. 2026-12-22.

## What holds (each checked here)

* **Pre-registered.** The page landed at `2bfdad4ae` (00:13 UTC), before workflow run 1 (00:14) and the counted run 12 (01:34,
  head `fbf355003`). Its only change before run 12 is the image (`android-34` to `android-36`), labelled as a correction with
  its cause, and a setup-runs table; the four checks and their pass rules are as first pushed.
* **Run 12 is the first run to reach round 0.** Run 11 (`81d57c131`) shows green in CI, but its `driver.log` ends
  `RuntimeError: the page never dialled` and its `handover.jsonl` is empty: a setup failure, as the page lists it.
* **The rows are run 12's.** Artifact `emulator-switch` of run 50945819175 downloaded: every committed file is byte-equal to it
  but `server.log`, which differs only by its terminal colour codes stripped.
* **Recomputed from the rows.** `summary.txt`: Wi-Fi to mobile 10 `died`, one re-dial each; mobile to Wi-Fi 10 `kept`, no re-dial;
  no move, no failure, no void; sessions 3, 2, 2, ... (round 0's third is the diagnosis load's, as the page says).
  `default-switch.jsonl`: 3 of 3 each way, waits 0.7 to 7.2 s. `path.jsonl`: 22 sessions, 22 remotes, all `127.0.0.1`.
  `browser.txt`, `devtools-version.json`: Chrome 133.0.6943.137, flags only skip first-run screens.
* **Code.** `emulator_networks_test.py` and `handover_test.py` rerun here (20 tests pass); four mutants, each killed:
  addresses counted after masking, a repeated network not skipped, `ready()` swallowing every error, `ready()` never raising.
  `check_links.py`: 3 unresolved, the same 3 as on `claude/lab-tools`. Comment budget ok. The workflow is push-to-its-branch
  only, `contents: read`, no secret, actions pinned by commit. Nothing outside the brief changed but the line doc (n2).

## Blocker

**B1. Check 3's verdict closes the emulator without re-checking it for losing to its build.** The page explains the return's
`kept` by the emulator's cellular network staying up (*derived*). Three other differences from the phone's run, each able to
give the same `kept`, are neither named on the page nor ruled out:

1. **The browser.** Chrome 133 here; the phone's is Chrome 158 (`network-change.md` §Fixtures, "one phone (an S23), Chrome 158";
   the 12-21 rows record no version). 25 majors apart, in the code that reacts to a default-network change.
2. **The round's length.** The phone's protocol paces the fill over 60 s (`connection-migration.md` §5:
   `--pace <60000 / frames>`; the 12-21 rows: 64 frames over 59.2 s). The pilot ran `--fill 60 --pace 500`, 30 s rounds,
   pre-registered in its fixtures but described as "`handover.py` unchanged, as on the phone". So the session re-dialled over
   mobile data was watched about **10.7 s** after Wi-Fi's return (*measured*: its path rows end 10.6 to 10.8 s after the return's
   command), the phone's about 39 s. The phone's return re-dial came 6.5 s after its command (`resumedAt` 26.6 s, switch at
   20.0 s), and the emulator's default took 6.0 to 7.2 s to come back in check 2: the window probably covers the phone's
   mechanism, by about 3.5 s, and when the default came back inside a round is not recorded.
3. **Mobile data always on.** Android's developer setting `mobile_data_always_on` keeps cellular up beside Wi-Fi (*theory*, not
   sourced here); it is not read on the emulator or the phone, and it alone would explain "never torn down".

The rows are sound and the measured part stands: this image's Chrome 133, in 30 s rounds, keeps its mobile-data session through
Wi-Fi's return. What does not stand yet is the step from there to "the emulator cannot serve the event-order study"
(CLAUDE.md §Measurement: re-check each loser once for losing to its implementation). Fix: EMULATOR-PILOT-FIX, appended.

## Minor

* **m1.** `connectivity-before.txt` and `connectivity-after.txt` (masked by the script) are the evidence for "cellular still
  listed after the last round" and for check 1, but are left in the artifact, which expires: commit them with the rows.
* **m2.** `networks.json`'s `distinct_ipv4: 2` cannot be recomputed from any kept row (both masked `10.0.2.x`); it rests on the
  tool, which is tested. Say so on the page, or keep the emulator's fixed guest addresses, which are no client's.
* **m3.** The workflow ends green when the cell fails (`|| log "handover failed"`): run 11 is green with no round. Let the job
  fail when `handover.jsonl` is empty, so a setup failure is visible in the run list.

## Nits

* **n1.** `server.log` is committed with colour codes stripped; the page calls the files raw rows. Say so beside `run.txt`.
* **n2.** `docs/lines/transport.md` drops an unrelated clause (the 3 s stall finding) to stay under 12 288 bytes; the finding stays in
  `connection-migration.md` §5, so nothing is lost.

## Downstream

* LOCAL-LINK-ANDROID-EMULATOR needs checks 1 and 4 only: both confirmed here, on `android-36`, Chrome 133. It may start.
* EMULATOR-SWITCH-ORDER should not end "not run" on this review: its needs now include EMULATOR-PILOT-FIX-REVIEW done.
