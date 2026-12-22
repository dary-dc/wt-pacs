# LOCAL-LINK-ANDROID-EMULATOR-FIX-REVIEW: findings

Reviewed 2026-12-22 by a session that wrote none of the work: PR 618, `claude/local-link-emulator` at `4818f8abb` against the
first review's `40105b1a1` (three commits: `ed818b951`, `b062fefc3`, `4818f8abb`). Read against the brief
(`docs/queue-measure-2026-12-22.md` §LOCAL-LINK-ANDROID-EMULATOR-FIX and its review), §Reviews, and
`docs/queue/LOCAL-LINK-ANDROID-EMULATOR-REVIEW/findings.md`.

## What was checked, and how

* **B1 closed (measured, this container).** `scripts/check_personal_paths.sh`: exit 0 at `4818f8abb` ("no personal path"),
  exit 1 at `40105b1a1`. The fix removes the workflow-level `ANDROID_USER_HOME` and `ANDROID_AVD_HOME` and writes both from
  `$HOME` to `$GITHUB_ENV` in a step before "SDK, image and AVD"; the job log of run 50982912538 shows them resolved to the
  same `/home/runner/.android/avd` as before, so the job's behaviour is unchanged.
* **The extra run (measured, Actions API and its job log).** Run 50982912538 at `b062fefc3`, success; AVD created, emulator
  booted, the stock arm's first row at 05:44:02 UTC (`coop: row in 23 s`), every step green. The workflow's runs on the branch
  are nine; the counted one is still 50971992653 at `eeb73a6e3`, the only success between the setup runs and this one.
* **Rows not substituted (measured, git).** `git diff --stat 40105b1a1 4818f8abb` touches three files: the workflow, the page
  (three lines), `docs/lines/native.md`. Nothing under `app-shell-emulator/2026-12-22/` changed.
* **n1 to n3 (derived from the committed rows and the API).** n1: the slowest `/held/` chunk is 10.13 ms (snapshot
  `links.json`, round 0, `atMs` 10.1299…), as the page now says. n2: "No check's rule above changes after this commit". n3: the
  counted run's artifact `app-shell-emulator` expires 2027-03-22T04:26:23Z (API), as written.
* **Nothing else changed.** No check, row, verdict or product file; M1 left to the coordinator as the brief says. Commits by
  `dary-dc`, no trailer. `comment_budget.sh` exit 0. `check_links.py`: the same 5 unresolved as at `349dd3fed` and `40105b1a1`.
* **Simpler form.** The brief's simplest option, dropping both variables, was not tried; the result says why (theory: avdmanager
  and the emulator may disagree on the default home). The step keeps one meaning of the home for both tools in four lines; not
  worth a round. Not a finding.

## Findings

None blocking, none major, no nit.

* Not run here: `scripts/gate.sh` past its prerequisites (no WASM client build in this container; a worker installs nothing).
  The PR changes no product file; the gate's step this blocker named passes.
* `docs/lines/native.md` still says "owes the fix's review"; this review does not push to the work's branch. For whoever merges:
  that line becomes "reviewed 2026-12-22, ready to merge".

ready to merge: claude/local-link-emulator, 4818f8abb
