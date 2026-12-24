state: done
started: 2026-12-24 15:36 UTC
heartbeat: 2026-12-24 16:13 UTC
by: n1AFrUyh
outputs: claude/redial-fill-once 108296801, draft PR 822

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

Shown on claude/release-v0 (c5089e005): the downloader test aRunWaitingOnADialIsIssuedOnce (7c14a4e83) steps the reader 12 times while a dial is held. In groups of 8, run 48-63 goes to the server 13 times, behind the first dial and behind a re-dial started by an ask. With frames alone (asks) nothing goes twice.
Fix: f04c01ae3's hunk alone (25b868ea5). The fill is issued inside the dial, once (2 lines added, 4 removed, one variable fewer). The test passes on it and fails on the release and on a no-fill mutant.
Bytes (measured; product server and Chromium, 20 Mbit/s with a 60 ms round trip, 100 000 B random frames, 10 interleaved rounds, protocol pushed at 462e0f0d6). Bytes read for each byte needed: REL 1.29x [1.13, 1.75], FIX 1.06x [1.00, 1.29].
That is the protocol's third outcome (FIX above 1.02x). The rows were read in a diagnostic run (4 rounds) that records each frame's index: FIX read no frame twice (0 of 4; REL 4 of 4). FIX's remaining bytes are frames of a run the reader left while they were in flight, the cost WIRE.md §An ask during a fill owns. REL pays it too, so it is not this row's to fix.
Scope: the release's viewer does not start a dial with an ask, so on claude/release-v0 the downloader's commands reach the defect but the viewer as it is does not. PR 799's wholeGroups change would reach it (read, not run).
Gate: it stops at its prerequisites here (the WASM pkg needs wasm-pack, not installed). CI runs no gate for this branch, so the review runs the gate on the merged tree. sessionsDyingBeforeAFrameStillSpendTheBudget is flaky on the release too (1 of 6 runs).
Draft PR 822 into claude/release-v0; REDIAL-FILL-ONCE-REVIEW next.
For the owner: when the reader steps while the connection is reopening, the old code sent the same request once for every step that waited, so the server sent some frames again. The fix sends it once. In our test this cut the extra data from about 29% to about 6%. That remaining 6% is frames the reader had already scrolled past. Today's viewer does not reach this path; PR 799 would have.
