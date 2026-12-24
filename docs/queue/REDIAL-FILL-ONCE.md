state: started
started: 2026-12-24 15:36 UTC
heartbeat: 2026-12-24 16:10 UTC
by: n1AFrUyh
outputs: claude/redial-fill-once 08d971cb6

## Resume

2026-12-24 16:10 UTC: Results and design.md line pushed 08d971cb6. Gate running: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/REDIAL-FILL-ONCE/gate.log. Next: commit the log on the ledger, line-doc size check merged onto claude/release-v0, draft PR into claude/release-v0, ledger.py done.
2026-12-24 16:09 UTC: Counted 1224: REL median 1.292x [1.125,1.750], FIX 1.062x [1.000,1.292] -> pre-registered outcome 3 (FIX>1.02). Diagnostic 99 (wire frames): FIX 0 frames twice in 4, its extra = frames 40-47 of the run the step left; REL 4 of 4 repeat. Next: Results in evidence page, design.md line, line doc, gate, draft PR.
2026-12-24 16:05 UTC: Counted run started at protocol 462e0f0d6 (+ dfabd2a27, a failure reason in rows): lab/redial-fill-once/cells.sh lab/redial-fill-once/rows/rows-1224.jsonl 10 1224 (resumes by seed). Uncounted pilot: REL 1.083x, FIX 1.000x. Next: summary.py, Results in the evidence page, design.md line, gate, draft PR into claude/release-v0.
2026-12-24 16:00 UTC: Protocol pushed 462e0f0d6 (docs/client/evidence/a-run-waiting-on-a-dial.md, lab/redial-fill-once). Next: series-server release build (running), uncounted pilot, then lab/redial-fill-once/cells.sh rows.jsonl 10 1224 ; summary.py.
2026-12-24 15:58 UTC: Test 7c14a4e83 + fix 25b868ea5 pushed on claude/redial-fill-once. Building series-server to measure bytes sent per byte needed REL vs FIX in Chromium over the real server (lab/redial-fill-once, adapted from lab/fill-cut); protocol page docs/client/evidence/a-run-waiting-on-a-dial.md pushed before counted runs.
2026-12-24 15:56 UTC: Fix f04c01ae3's hunk alone at 1b-commit on claude/redial-fill-once; test passes, mutants fail (no issueFill: run never issued; release-v0: 13x). Next: bytes before/after on the product server (pre-registered page first), gate, PR.
2026-12-24 15:44 UTC: Shown on claude/release-v0 c5089e005: test aRunWaitingOnADialIsIssuedOnce (7c14a4e83 on claude/redial-fill-once) fails, groups of 8: run 48-63 issued 13 times behind a held first dial and behind an ask's re-dial; frames alone: no duplicate. Next: apply f04c01ae3's hunk, mutate, bytes before/after.
2026-12-24 15:36 UTC: claimed. Next: the brief.

## Result
