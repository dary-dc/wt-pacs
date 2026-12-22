state: done
started: 2026-12-22 03:36 UTC
heartbeat: 2026-12-22 03:39 UTC
by: dUuH28oi
outputs: claude/client-defects-fix, a2efac65e, PR 621

## Resume

2026-12-22 03:38 UTC: B1 fix a14ce0cdc and line doc a2efac65e pushed on claude/client-defects-fix; tests fail on 29f66f1fc and on the mutants; client suites green; gate stops at prerequisites (no WASM). Next: PR 621 body, then ledger.py done.
2026-12-22 03:36 UTC: claimed. Next: the brief.

## Result

B1 and m1 of docs/queue/CLIENT-DEFECTS-FIX-REVIEW/findings.md closed on claude/client-defects-fix a14ce0cdc (line doc a2efac65e), PR 621 updated, draft, not merged.
B1: Controller.take refuses a frame already in #failedChecks (one line, the review's form), so a level picture arriving after its slice's whole checked false is not put.
New test "a late level picture of a whole checked false is not painted" (whole first, then the level picture): fails on 29f66f1fc and with the fix line reverted (painted: htj2k-level), passes with it.
m1: the slice-clearing test waits on the controller's own repaint (setImmediate) instead of calling repaint(); the i === current -> k === current mutant now fails it.
Measured here (node 22, this container): controller 79/79; clock, depth-cut, presets, view-worker, view, window, downloader, cache, consumer suites green; comment budget ok.
Not run: scripts/gate.sh --quick stops at prerequisites (no built WASM client; not installed, procedure step 6), log docs/queue/CLIENT-DEFECTS-FIX-2/gate.log. The merging review's merged-tree gate is the first full gate.
docs/client/design.md unchanged: §Rules already says the slice clears, marked NOT EXACT.
For the owner: a preview picture could still appear on a slice whose full-quality frame had failed its exactness check, when the preview arrived late; now it is refused, and the slice stays blank with its NOT EXACT mark in either arrival order. CLIENT-DEFECTS-FIX-2-REVIEW is next.
