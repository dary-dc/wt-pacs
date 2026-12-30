state: done
started: 2026-12-30 19:46 UTC
heartbeat: 2026-12-30 19:53 UTC
by: 3HS4QLAN
outputs: docs/queue/LIST-TWO-GAINS-REVIEW/findings.md (ledger e83a2ef31); fix rows 4de773a2f; PR 1100 reviewed, not merged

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

Ends with fix rows (B1, m1–m4): LIST-TWO-GAINS-FIX and LIST-TWO-GAINS-FIX-REVIEW appended; ORDERED-LIST-TRIAL now also needs the fix's review. Findings: `docs/queue/LIST-TWO-GAINS-REVIEW/findings.md`.
Reviewed blind: `claude/list-two-gains` `51e380da1` (PR 1100, not merged) and the ledger page. Predictions (`8912d8c77`, 19:29) before the arms' code (19:30) and the rows (19:35); §1–§2 unchanged since but pointers.
Rerun here at the tip: `two-gains.jsonl` byte for byte, `acked.txt` and `send-window-S.txt`'s figures equal; every stop, saving, prediction score and frames-twice count recomputed. Mutants (eight messages in hand; `forgetEnded` emptied) killed by the rows. quinn 0.11.11, quinn-proto 0.11.19 and quiche quotes read at the source, verbatim.
* B1: "the list alone is never slower than today" is false in the page's own table: r150 OPEN-SCROLL list+4 4 022 ms against T 3 524. It finishes the opening's frames 0–2, while today's asks outrank its fill. In the Result, §7, the owner's prose and a proposed spec line.
* m1: the old pages' "none twice in SMALL" was not corrected though `forgetEnded` gives T 110–115. m2: the 2 MB window is under one frame of the fixture, though the scope says that was not modelled. m3: two unrowed ranges in §3. m4: under T+shallow the opening's own frame lands 16–17 s late, and the page does not report it.
Scope: a deterministic model at one visit per cell, so reproducing it shows the rows come from the code, not that the model is right. The gate stopped at its prerequisites (no wasm build). Its repo steps were run by hand and passed. CI did not run.
**For the owner:** the page's decision holds: the list and the shallow buffer go in together, with `again`. One sentence of its verdict overstates. Sending the list alone was slower than today once, on an early scroll at 150 ms, and the page says it never is. The fix is words only, and no run is owed.
