# GATHER-READY-2-REVIEW: findings (2026-12-23)

Blind review of `claude/release-gather-2` at `9b067f95b` (draft PR 741 into `claude/release-v0`), read against the brief
(GATHER-READY-2, `docs/queue-measure-2026-12-22.md`) and its list (`docs/queue/GATHER-READY-2/list.md`). Not merged.

## Verdict

No blocker. **Ready to merge: `claude/release-gather-2`, `9b067f95b`.** Three minors and one nit, below, for the row that
gathers minors (§Rules of this file); no fix row.

## What holds (measured or read here)

* **Base and shape.** `19b9465fa` is the start (`--is-ancestor`), and `claude/release-v0` is in it. The first-parent chain
  is 28 `--no-ff` merges, 4 file takes, 2 path commits and the line-doc commit, each as the list names it.
* **Each merge sits at the reviewed commit.** Every second parent equals the open PR's head (GitHub API, 13:40 UTC), and
  a review status file on the ledger ends "ready to merge" at that commit. This holds for the held PRs too (686, 680,
  715, 726, 671, 707). None of 694, 695, 700, 702, 703, 704, 724, 733, 736, 737, 669, 646, 648, 678, 705, 718, 719, 722,
  729, 730, 687, 684 or 717 is an ancestor of the tip.
* **Resolutions.** Each merge was redone with `git merge-tree` (git 2.43). The merged tree differs from the automatic
  merge only in the files that conflicted, with one exception: 731 also changes `client/paint/paint-worker.js`. That is
  the one composition the list names: `prepare()` sets `cached.frame = cached.table = null`. Read against 645's kept
  textures: after a restore, `upload()` makes new textures, and it binds none that were deleted.
  *Measured here:* `client/paint/check.mjs --zoom1` passes, ending "a restored context paints the same frame again",
  on headless Chromium (swiftshader). With that one line deleted (the mutant) the check prints "FAIL the same frame not
  painted white after the restore … NOT HELD".
* **Gate script.** Every `run` line of `19b9465fa`'s `scripts/gate.sh` is still in the merged script. Only two of 676's
  own lines are absent, and both name files the base had already removed (`settle-check.mjs`, and
  `ingest/coded-frames/merge_test.py`, which moved to `lab/av1/tools/`).
* **689.** No script passes `--send-window-bytes` or `--initial-rtt-ms` to a build without `lab-levers`: every caller
  builds with that feature (`client/contract/run_wire.sh` included). *Measured here:* with the `send_window` line of
  `lab_levers::apply` broken, `lab_lever_send_window_and_initial_rtt_reach_the_tuning` fails.
* **File takes.** 735, 701, 697 and 723/732 bring only `docs/` and `lab/` paths. None changes `server/`, `client/` or
  `deploy/`.
* **Runs.** *Measured here*, in one cloud container, with the 2 build jobs at the time:
  * `cargo test -p series-server`: 163 passed, 4 ignored, plus the other targets green. With `--features lab-levers`:
    182 passed, 4 ignored.
  * `node client/transport/downloader.test.mjs`, `client/view/presets.test.mjs` and `lab/viewer/levers.test.mjs` pass.
  * `scripts/gate.sh --quick` stops at its prerequisite "missing client/transport/wasm/pkg/transport_wasm_bg.wasm"
    (log: `gate.log`), as GATHER-READY-2 reported. Nothing was built to get past it.

  *Read from CI:* run 51340816552 on `9b067f95b`: parts, deploy and gate (product) succeeded. Gate (lab) succeeded on
  `14c1f04c3` (run 51340678660), and only `docs/lines` changed after it. Gate (native) succeeded on `420fa4104` (run
  51339689512), and `scripts/gate-parts.sh 420fa4104` selects no native path after it. Earlier pushes failed product only
  at the line-doc size step (read in 3 of their logs).

## Minors

* **m1. The list's line for 736 offers the owner a choice the base has already made.** It reads: "a first connection
  that fails is retried up to five times, not shown as an error; costs ≈4 s". But PR 681 (`1f106a3cb`, commit
  `ac49f77db`), which is in `19b9465fa`, already gives `firstDial()` that behaviour: "a first dial is tried as a re-dial
  is". 736 makes the same one-line change against `claude/release-v0`. PR 725 also raises `tries` from 5 to 6, which
  `firstDial()` inherits (725's review, m1). So on this branch a first dial that fails is tried six times. The line
  should say that, so the owner can weigh it as what the release already does.
* **m2. The list was out of date when the row ended (13:32).** PR 730's line still says "its review found two
  blockers", but FETCH-FILL-PHONE-TOOLS-FIX-REVIEW ended "ready to merge … 6572aa4cc" at 13:23. PR 740
  (`deploy-from-zero` `c2f1663b8`) became ready at 13:31 and is not named. Both came after the cut the list declares
  (12:55), so leaving them out is right. The next gather takes them.
* **m3. Two lines of the list say less than, or other than, what the PR does.** 676's line leaves out that it removes
  `perf-nightly.yml`'s nightly schedule; the workflow now runs only when dispatched. 709 is called "evidence", but it
  changes the lab tool `lab/phone/viewer_cells.py` and its test.
* **n1.** PR 741's body ends with a "Generated by" line, which `CLAUDE.md` §Agents rules out. GATHER-FIXES had the same
  minor. Nine single-branch workflows (`apple-network-change`, `compose-app`, `flutter-app`, `redial-after-drop`,
  `-fix`, `rn-app`, `safari-held-asks`, `safari-paint-hold`, `short-drops`) come into the release with their merges.
  They are inert there, since each runs on a push to its own branch only, but `14c1f04c3` removed a tenth
  (`android-emulator-data-channel.yml`). One rule would do for all ten.

## Fixtures and limits

* Git objects, the ledger's status files at `origin/claude/work-ledger` 13:35–14:40 UTC, and the GitHub API.
* Runs: one cloud container, headless Chromium (swiftshader) for the paint check. No WASM build, so the full gate was
  not run here, and no lab host or phone was used.
* Only the code resolutions were redone as mutants (731, 689). The docs and line-doc resolutions were read against the
  automatic merge, not judged sentence by sentence.
* The numbers in the list's owner lines were not recomputed.
