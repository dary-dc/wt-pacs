state: done
started: 2026-12-24 05:18 UTC
heartbeat: 2026-12-24 05:25 UTC
by: S6Evjkm8
outputs: review only; findings docs/queue/LAB-STAMPS-OUT-REVIEW/findings.md; ready to merge claude/lab-stamps-out 609b3ab68 (PR 805)

## Plan

Decided: a blind review of PR 805 (`claude/lab-stamps-out` 609b3ab68 into `claude/release-v0`) against LAB-STAMPS-OUT's brief and §Reviews; no merge (this file's rule: a review ends "ready to merge").
1. Read the diff against the brief: line 322 gone, `mediaReads` and `boot` on the `telemetry` reply, the four readers moved, nothing else changed.
2. Rerun the claims: `downloader.test.mjs`, `controller.test.mjs`, `levers.test.mjs`, consumer, view-worker tests.
3. Redo the two mutants (per-frame stats read back; first-frame boot carriage back) and watch the tests fail.
4. Look for every reader of the removed fields (grep `mediaReads`, `boot`, `stats()`) so none is left on the old source.
5. Look for a simpler form; check the line-doc size on a scratch merge; gate parts this container runs.
Ends "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-24 05:21 UTC: 05:40 UTC: diff read, 7 test files rerun green, 6 mutants all killed (one by hand), scratch merge on release-v0 fb0785a0e: docs/lines/client.md 12451 bytes, over 12288 (m1). Next: gate --quick on the merged tree (/tmp/claude-0/merge), then findings and done.
2026-12-24 05:18 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: claude/lab-stamps-out, 609b3ab68 (PR 805), once m1's trim is in.
Against the brief: the per-frame read and the first-frame start stamps are gone, both ride the existing telemetry reply, and every reader moved (a grep finds no other). Nothing outside the brief changed, and no simpler form was found. The product's report to the server picks its fields by name, so neither new field is sent.
Rerun green on 609b3ab68: the downloader, consumer, controller, view, view-worker, levers and start-summary tests, and the comment budget. Six mutants were redone and each was killed. `gate.sh --quick --parts lab` is green on a scratch merge onto claude/release-v0 (fb0785a0e). The product part stops before it runs: no WASM client in this container (gate.log). No CI ran on the PR.
m1: on the merge, docs/lines/client.md is 12 451 bytes, over the gate's 12 288. Dropping the row's added 12-24 paragraph clears it.
m2 (derived): the new mediaReads also differs from the old after a re-dial and in downloader-cost's warm scenario. No reader depends on either today.
m3: page.js is checked by syntax only (no browser here).
Fixtures: Node fakes only. No browser and no timing, so nothing was measured. Details: docs/queue/LAB-STAMPS-OUT-REVIEW/findings.md.
For the owner, in plain words: the change does what it promised. The product stops doing lab bookkeeping on every frame, and the lab gets the same numbers when it asks. Before merging, one line of a work log has to be cut so the size check passes.
