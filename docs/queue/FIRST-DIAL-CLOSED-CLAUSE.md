state: done
started: 2026-12-22 23:23 UTC
heartbeat: 2026-12-22 23:43 UTC
by: hrFKUJQQ
outputs: claude/first-dial-closed-clause, 2078a05de, PR 686

## Resume

2026-12-22 23:31 UTC: draft PR 686 open; line doc updated; next: full gate on the tip, log to docs/queue/FIRST-DIAL-CLOSED-CLAUSE/gate.log, then done
2026-12-22 23:30 UTC: b18984039 pushed: clause passes on tip (dispatch over ts 757/757), fails with closed|| dropped (756/757, 3 dials); next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/FIRST-DIAL-CLOSED-CLAUSE/gate.log, line doc, draft PR into claude/release-v0
2026-12-22 23:25 UTC: clause aClosedClientTriesNoFurtherFirstDial written (linked port, hung first dial, close); next: run_browser.sh dispatch on tip and with closed|| dropped, push claude/first-dial-closed-clause
2026-12-22 23:23 UTC: claimed. Next: the brief.

## Result

Done. `claude/first-dial-closed-clause` 2078a05de (over #681's b8436ca0f), draft PR 686 into `claude/release-v0`; no product change.
Clause `aClosedClientTriesNoFurtherFirstDial` (dispatch rig, TS list): the downloader held over a linked port, as the view worker holds it; its first dial hangs, `close` is sent, and the dial that then fails at `dialMs` 150 is not tried again (dials counted by the fake transport over `dialMs + redialMs + 400 ms`). The rig's `begin` gains `linked`.
Departure from the brief, said here: a refused first dial (`refuseDials`) fails at once, so `close` cannot land before the failure is seen; a hung dial does. And over the rig's own Worker port the consumer ends the worker on `closed`, so no later dial is visible: hence the linked port.
Measured (cloud container, headless Chromium, the fake transport; behaviour, no time): on the tip dispatch over TS 757/757; with `closed ||` dropped 756/757, the clause failing with 3 dials. Contract over TS and WASM 52/52 each, dispatch over WASM 87/87, type-check clean.
Gate: red at `check_links.py` with the 4 unresolved links the base has (3 known since before the 12-22 queue; the stall page's link belongs to #681 and its branch); the steps after it were run by hand as above, the rest not run. The line-doc size step, red on the base (12 771 bytes), passes here (12 210); STALL-PAGE-HANG-FIX-2 trims the same file on its own branch, so the two will conflict on merge.
Plain words: when a viewer is closed while its very first connection attempt is still failing, the downloader no longer keeps trying; until now nothing tested that, and removing the stop went unnoticed. The new test fails when the stop is removed and passes with it.
