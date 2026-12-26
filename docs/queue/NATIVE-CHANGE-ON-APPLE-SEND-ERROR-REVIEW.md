state: done
started: 2026-12-26 10:20 UTC
heartbeat: 2026-12-26 10:29 UTC
by: HvnmJMv8
outputs: docs/queue/NATIVE-CHANGE-ON-APPLE-SEND-ERROR-REVIEW/findings.md at 5ea2cefd4; reviewed claude/native-change-on-apple-send-error 963d6ff31, PR 934

## Resume

2026-12-26 10:21 UTC: claimed; checked: page 61b20bb91 precedes the one run 51852222729 (f15e61609), artifacts byte-identical to committed rows (rounds.tsv recomputed post-run, run's kept as rounds-run.tsv); next: recompute waits from raw tsv, rounds.py diff, code + mutants, iPhone theory, findings in docs/queue/NATIVE-CHANGE-ON-APPLE-SEND-ERROR-REVIEW/findings.md
2026-12-26 10:20 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: `claude/native-change-on-apple-send-error`, `963d6ff31`, into `claude/native-change-on-apple` (PR 934). Not merged, as the row says. Findings: `docs/queue/NATIVE-CHANGE-ON-APPLE-SEND-ERROR-REVIEW/findings.md` at `5ea2cefd4`.
Checked (*measured*):
- The protocol was pushed at `61b20bb91`, before the job's only run (51852222729 at `f15e61609`).
- Both artifacts are byte-identical to the committed rows. `rounds.tsv` was recomputed after the run by a one-line change to `rounds.py`; the change is disclosed, and the run's own copy is kept as `rounds-run.tsv`.
- Every cell and every wait recomputes from the raw rows with this session's own script, `waits.py`.
- Both new tests kill their mutants, done again here. The scratch merge is clean, the line docs are within their size, and the comment budget passes.
Findings:
- M1: in all 24 counted losses, no frame was part-way through its transfer, so the fixture only tests a loss between frames. Reconnect's "same bytes" is the fixture's, not reconnect's.
- m1: the page's waits were computed from rounded columns.
- m2: the protocol's pipe check went to a file. The run's own rows are the better evidence.
- m3 (pre-existing): one switch-client test fails 5 of 5 times here, at the base too, so the Result's "30 tests pass" does not reproduce here. Lab only, so no fix row.
iPhone (*theory*): a failed send is the word for an address that is removed (Wi-Fi off, the network left). It is not the word for a weak or quiet Wi-Fi, where only silence speaks; there the path monitor is expected to speak first. A phone sitting decides it.
Line doc not touched: this review owns no branch.
Owner decision: whether to add a cell that cuts while a frame is in flight.
For the owner: the run is honest and its numbers check out. But the network always vanished between two images, never during one. So "no extra data" is not yet shown for a loss in the middle of a scroll.
