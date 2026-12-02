## Re-review 2 (DEMO-METRICS-FIX-2-REVIEW)

By a session that wrote none of PR 470, its fixes or its reviews (`2r7TuYF3`). It read `claude/demo-metrics`
`00e63bc7f` against `claude/eval-release` `d5def12b7`, which the branch already holds, so the merged tree is the
branch's tree (checked: `git diff` empty). **Verdict: no blocker. Merged `--no-ff` into `claude/eval-release`.**

### B3 closed, and nothing else moved (read)

The branch's diff against the release was compared file by file with the diff DEMO-METRICS-FIX-REVIEW read
(`23367a270`..`914ebb386`). Fourteen product and lab files are identical change for change: `consumer.js`,
`downloader.js`, `session.ts`, `controller.js`, `view-worker.js`, `screen.js`, `viewer.js`, `index.html`,
`check-page.js`, `mut.sh` and their tests. Four differ, and each only as B3 asked:

* `client/view/view.js`: the page `View`'s `metrics()` is gone with the page view; the one `View` (the worker's) keeps
  `metrics()` → `CALLS.metrics` → `controller.metrics()`.
* `client/viewer/check.mjs`: `--view` is gone; `--metrics` adds `metrics=1` as before.
* `client/README.md`: the `?view=` entry is gone from the page's own settings; the panel's text says *in the view worker*.
* `lab/demo-metrics/fill.sh`: the page arm and `VIEWS` dropped; the view column reads `worker`, or `v0` under `WINDOW=v0`.

### Mutants (measured, Node 22.23.5, `claude/demo-metrics` `00e63bc7f`)

* Unmutated: the downloader, consumer, controller and screen tests PASS.
* `lab/demo-metrics/mut.sh`: 9 of 9 killed.
* DEMO-METRICS-FIX-REVIEW's `mut-review.sh`: 4 of 5 killed; *cache reads timed as wire* survives, equivalent (as found there).
* This review's own, in the browser (`check.mjs --metrics`, 200-frame synthetic grey-16 series, headless Chromium on
  SwiftShader): *the panel never unhidden* (`metricsEl.hidden = false` removed) **survives**. See m1.

### Gate on the merged tree (measured)

`PYTHON=.venv/bin/python scripts/gate.sh` on `d5def12b7` + `git merge --no-ff 00e63bc7f`: every step passed up to
the decoders' rebuild, where Docker Hub answered `429 Too Many Requests` for `debian:bookworm-slim@sha256:7c7b2c96…`.
That step was then run by hand with the same digest from `mirror.gcr.io` (a local `pins.sh` edit, reverted; the digest
pins the bytes): **rebuilt to the committed bytes**. The three absence checks, run after it by hand: all OK.
Skipped by name, as in every gate on this container: the two ingests compared, DICOM to `.sbnd`, the stacks end to
end, optimal quality, the native decode, painter and window, the viewer's cross-codec arm and Firefox, nginx.
Logs: `gate.log`, `gate-tail.log`.

### Timing

Not re-run. DEMO-METRICS-FIX-2 timed this exact tree's product code against `d5def12b7` interleaved, 48 rounds a cell
(`lab/demo-metrics/rows/fill-fix2-*1202*`): every fill and first picture within the A/A floor. The review read those
rows: no slowdown.

### Minor (no change asked before the merge)

* **m1.** The browser check reads the panel's `textContent` whether or not it is shown, so a panel left `hidden`
  passes (`browser-mutant.txt`). The code unhides it (read). A one-line hardening for a later row: `check-page.js`'s
  `metricsShown` returns nothing while `panel.hidden`.

### Nits

* n1. `docs/lines/client.md` and FIX-2's status file name the path's first link `ViewWorker`; the class is `View`
  (`client/view/view.js`). Corrected in the release's line doc with this merge.

### Fixtures and limits

One synthetic 200-frame HTJ2K grey-16 series over loopback; headless Chromium on SwiftShader; a 4-core cloud container
shared by server and browser; `?window=v0`'s keep part never runs; no `getStats` (round trip and loss lines unrun), no
phone, real link or Firefox.

### For the owner, in plain words

The live metrics panel (`?metrics=1`) was finished and checked once more after the old page view was removed. The only
changes since the last check are the ones that removal needed: the panel now lives on the one remaining view. Its
tests catch every deliberate break but one, which is equivalent, plus one gap: the browser test does not notice if
the panel stayed invisible (the code does show it). The full gate passed on the merged code, and the earlier timing
showed the panel costs the fill nothing measurable. It is now merged into the evaluation release, off by default.
