# IOS-27-PAINT-STEPS-REVIEW: findings (2026-12-25)

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`): this session wrote none of IOS-27-PAINT-STEPS. Read:
the page `docs/queue/ENGINE-FIXES-FOR-THE-APP/page.md` §Protocol 4 on iOS 27.2 and the two sections after it (at
`7ad54d402`), `claude/engine-fixes-for-the-app` at `971eb5238` (PR 897), run 51822029491's rows and both iOS jobs' logs.

## Checked, and held

* **Pushed before the run.** Protocol commit `a73d68f2e` at 17:28:08 UTC; code `5a19bff71` at 17:28:59; run 51822029491
  created 17:29:03, its iOS jobs 17:37:14 and 17:37:18. The workflow has no other run (GitHub's run list), so no setup run went unreported.
* **The rows are what the page says.** `steps_table.py` rerun on each runtime's `held.jsonl` and `server.log` gives
  `steps.txt` byte for byte. Every range in the Results table recomputed from the rows (27.2: I-app 0.13–0.65 s, I-net
  0.11–0.15, Safari 0.12–0.14; 26.5: 0.12–1.20, 0.11–0.14, 0.11–0.30); the four 6-of-7 rounds are I-app `500ms`
  (27.2 orders 6 and 16, 26.5 orders 1 and 16); the last frame 0.01–0.17 s; 0 losses shown.
* **The load order** is `random.Random(1224 + round).shuffle` of the six loads, recomputed: it matches every row's order.
* **The runtime and its WebKit**: 27.2's job booted `SimRuntime.iOS-27-2` (24B8117) and not the device-specific
  `iOS-27-2-iPhone19-4` (24B91016s) listed beside it; `versions.txt` reads the same runtime's root. QUIC sessions 19
  (27.2) and 18 (26.5); TLS refusals on the TCP port 4 and 9; `cleared.log` 18 lines a job. All as the page says.
* **The code** (`5a19bff71`): `ios-paint-steps.sh` and `ios-common.sh` differ from `claude/app-features-by-route`'s only by
  the page's declared change (`ws_url`, `--websocket`) and the scene manifest; `Probe.swift`'s scene delegate is the
  form TN3187 asks for. The workflow: `contents: read`, no secret, actions pinned, triggered by a push to this branch's
  own paths. `971eb5238` only rewrites `/Users/runner/` to `~/` (checked: no other byte changed). CI gate green on
  `971eb5238` (run 51828127337). The lab has no unit test here, so there was no mutant to redo.
* **The claim's scope**: the verdict stays on simulators and says so; "PR 796 not owed to an iPhone app" is on this
  evidence, with the device check kept. The 625 match is at the `625.2.8` train: macOS Safari 27.2 is
  `21625.2.8.18.4` (`rows/mac-51813380560/macos-26/versions.txt`), iOS 27.2's `8625.2.8.10.7` (*derived*).

## Minors (none blocks; no fix row: lab harness and page wording only)

* **m1. One counted round did not ask the server for every frame, and its load opened three times.** 27.2
  `safari-after-restore-1` (order 3): the job log shows three `GET …index.html…token=safari-after-restore-1` (17:49:30,
  17:50:13, 17:50:14); the first page dialled and wrote `ask written frame=1` at 17:49:44, 31 s before the counted
  page's `openedAt` (17:50:14.455), and its session ended "stream reset by peer" at 17:50:13. The counted page showed
  frame 2/80 at 17:50:15.698 with no ask in its window: `asks written 7; received 9`, the only after-restore round with
  7. *Theory*: `launch`'s `openurl` retry loaded the page again without `clear_storage` between attempts, and the
  counted page read that frame from the storage the first page had written. The bound is unaffected (the silence is
  measured from `restepAt`, and all seven steps after it were asked, frames 3–9 of 80), and it is the Safari control,
  not a deciding route. But the page's "every round asked the server for each of its frames (7 or 8 asks written),
  with storage cleared before each load" is not true of that round, and "one load had two" sessions does not say
  which load or why. Also on 27.2: `safari-500ms-1`'s URL was fetched again at 17:55:28, during load 7 (Safari restoring
  an old tab, *theory*); the request ended in a broken pipe and no extra QUIC session or ask was logged. The 26.5 job has
  no repeated load. Correct the Results paragraph in place; `launch` should clear storage before each `openurl` retry
  (or the row should be void).
* **m2. The heading's time.** "pre-registered 2026-12-25 17:40 UTC, before any run" names a time after the jobs
  started (17:37); the commit is 17:28:08. The Results heading's 17:37–18:09 is the iOS jobs' span; the run began at
  17:29 with the server build. Correct in place.
* **m3. Which viewer.** The page says "the release's viewer"; the run's tree has `claude/release-v0` at `851d5130c`, not
  its tip `9c7399ff8`, which landed 18 minutes before the push (merged into the branch after the run, at `fab29e997`).
  Read here: the difference in `client/` is telemetry (breaks, `ended`), the downloader's ledger fields and the
  transport server's refactor; none is on the paint path (*theory*). The page should name `851d5130c`.

ready to merge: claude/engine-fixes-for-the-app, 971eb5238 (this row merges nothing: "not merged").
