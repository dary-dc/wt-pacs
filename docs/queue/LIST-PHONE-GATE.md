state: started
started: 2026-12-04 14:48 UTC
heartbeat: 2026-12-04 15:20 UTC
by: czxmpmUN
outputs: this status file (no commit on claude/list-phone)
## Result
**Newest tip tried: `832cde3bc` — running now** (pushed 15:16 UTC; it carries `082853192`, the series-check repair this file named).

`477485658` — RED, the branch's, one line: the full gate stopped at *the viewer's page check* on `series-check.mjs` line 125 (the way back expected `/`, the branch makes it `/?metrics=1`). With that line alone patched in the clone, the whole gate passes (60 steps, 15:06 to 15:19 UTC, EXIT 0): `docs/queue/LIST-PHONE-GATE/gate-477485658-line125-patched.log`. Skipped by name (the host's, not the branch's): the native painter and window checks (no lavapipe, Xvfb), the stacks end to end (fixtures not fetched), the cross-codec arm and Firefox (no DICOM bundles, no GL display), the web host's check (no nginx).
 The full gate (`scripts/gate.sh`, not --quick; 14:52 to 14:59 UTC) stops at its 17th step, *the viewer's page check* (`client/viewer/run_check.sh`), on `series-check.mjs`: "first ?series=grey-5: no way back to the list: /?metrics=1" (and the same for grey3, first and second visit).
Cause (read from the code): `series-check.mjs` line 125 asserts the viewer's way back is exactly `/`, and every load there opens with `?metrics=1`; commit `75a453e67` makes the way back `withExtras("/", q)` (`viewer.js`), so it is now `/?metrics=1`, as that commit means it to be. The check's claim is out of date, not the page: the repair is in the check (expect `withExtras("/", ...)`, i.e. `/?metrics=1` there, and its summary line "each linking back to /" reworded), by the session that holds the branch. Measured, not assumed: `series-check.mjs` alone passes with the branch's seven files set back to `claude/release-2026-12-04` (`c299b0c32`) and fails the same way on the branch (two runs each way: deterministic, not a flake). The steps before it passed; the steps after it are running now with line 125 patched in the clone only (never pushed). Log: `docs/queue/LIST-PHONE-GATE/gate-477485658.log`.

## Resume
2026-12-04 15:20 UTC: 477485658 recorded (red at line 125, green past it). Now 832cde3bc: series-check and the list probe first (the diff touches them), then the full gate. Host notes: dockerd started by hand; PLAYWRIGHT_BROWSERS_PATH=<scratch>/pwb (symlinks named chromium*-1194 onto /opt/pw-browsers/*-1243) and CHROME_PATH=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome; PYTHON=.venv/bin/python.
