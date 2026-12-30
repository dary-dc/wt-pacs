state: started
started: 2026-12-30 19:46 UTC
heartbeat: 2026-12-30 19:50 UTC
by: 3HS4QLAN
outputs: (none yet)

## Plan
Blind review (§Reviews of `queue-measure-2026-12-22.md`) of LIST-TWO-GAINS: `claude/list-two-gains` (PR 1100) and its page, against its brief's four steps.
(1) Order: theory and predictions (`8912d8c77`) committed before any rows; model changes after them named as such.
(2) Rows: rerun the model at the branch tip; the jsonl reproduces; every number in the Result and the page recomputed from the rows.
(3) Code: the model changes read against the client and server rules they stand for (`forgetEnded`, every arrived message, `acked` at arrival); one mutant each, killed by a check.
(4) Claims inside fixtures (a model, one visit, no loss); each arm at its best (is today's arm T or T+shallow handicapped); the sourced quiche/quinn quotes checked verbatim.
(5) Nothing outside the brief changed on the branch; the gate on the tip.
Ends "holds" or fix rows (and their reviews) appended to `docs/queue-list-2026-12-30.md`.

## Resume

2026-12-30 19:50 UTC: 20:10 UTC: rows rerun at 51e380da1 (two-gains, acked, send-window: identical); quotes checked (quinn 0.11.11, quiche main); mutants of message read and forgetEnded killed. Found: r150 OPEN-SCROLL list+4 498 ms slower than T against 'never slower'; old pages' T SMALL twice not corrected. Next: gate at tip, findings.md, fix rows.
2026-12-30 19:46 UTC: claimed. Next: the brief.

## Result
