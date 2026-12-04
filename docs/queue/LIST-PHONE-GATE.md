state: started
started: 2026-12-04 14:48 UTC
heartbeat: 2026-12-04 15:06 UTC
by: czxmpmUN
outputs: this status file (no commit on claude/list-phone)
## Result
**Newest tip tried: `477485658` — RED, the branch's.** The full gate (`scripts/gate.sh`, not --quick; 14:52 to 14:59 UTC) stops at its 17th step, *the viewer's page check* (`client/viewer/run_check.sh`), on `series-check.mjs`: "first ?series=grey-5: no way back to the list: /?metrics=1" (and the same for grey3, first and second visit).
Cause (read from the code): `series-check.mjs` line 125 asserts the viewer's way back is exactly `/`, and every load there opens with `?metrics=1`; commit `75a453e67` makes the way back `withExtras("/", q)` (`viewer.js`), so it is now `/?metrics=1`, as that commit means it to be. The check's claim is out of date, not the page: the repair is in the check (expect `withExtras("/", ...)`, i.e. `/?metrics=1` there, and its summary line "each linking back to /" reworded), by the session that holds the branch. Measured, not assumed: `series-check.mjs` alone passes with the branch's seven files set back to `claude/release-2026-12-04` (`c299b0c32`) and fails the same way on the branch (two runs each way: deterministic, not a flake). The steps before it passed; the steps after it are running now with line 125 patched in the clone only (never pushed). Log: `docs/queue/LIST-PHONE-GATE/gate-477485658.log`.

## Resume
2026-12-04 15:06 UTC: base passes series-check, branch fails (deterministic). Running the full gate on 477485658 with series-check.mjs line 125 expecting /?metrics=1 (local only), PLAYWRIGHT_BROWSERS_PATH pointing a scratch dir at the host Chromium (settle-check.mjs ignores CHROME_PATH; a host matter). Next: its verdict, the list probe, re-fetch the tip.
