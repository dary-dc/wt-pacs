state: started
started: 2026-12-02 04:26 UTC
heartbeat: 2026-12-02 04:28 UTC
by: ubTa7H23
outputs: (pending) a draft PR into claude/eval-release; tag view/page-last
## Resume
2026-12-02 04:28 UTC: inputs read (simplify-fable.md §6.2 C1, P4-P8; VIEW-DECISION: the view worker; round_plan.mjs START_FIX,
the four on). Work on branch claude/simplify-build-view from claude/eval-release 014822c5e, worktree /home/user/view.
Plan, one commit each, pushed after each: (1) tag view/page-last at 014822c5e, pushed; (2) tests first for the one
view (view.test.mjs: one View class, the page always dials, play on the worker's timeout clock; controller.test.mjs:
page-branch tests out; downloader.test.mjs: shortRuns unconditional), mutated; (3) code: viewer.js without `where`,
View folded into the worker's page half, the controller's page ask path (#asks, #steps, cancel, link) out, the four
switches as code, View.play's setInterval out; lab levers/hooks/run_check.sh/check.mjs follow; (4) docs: client
README, docs/lines/client.md (the tag), frame-path.md; (5) gate; (6) timed ABBA vs 014822c5e (first picture, fill,
on-demand jump, cine) with docs/queue/SIMPLIFY-BUILD-SETTINGS/run.sh's harness; (7) draft PR, -REVIEW row appended.
Departures planned: painter.js and the paint worker's own handler stay as client/paint/check.html's instrument (the
product page stops loading them); clock.js's other tick sources stay for lab/frame-clock.
