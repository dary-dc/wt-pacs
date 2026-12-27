state: done
started: 2026-12-27 04:45 UTC
heartbeat: 2026-12-27 04:55 UTC
by: 5in5x79J
outputs: review of claude/window-redial-owed eae7c188ff, PR 1058; findings ledger ab3b32ff8a

## Plan

Decided: review PR 1058 (`claude/window-redial-owed` at `eae7c188ff`, parent `6f9a2ee8ea`) blind; nothing merged.
1. Diff read against the brief: `sessions`' owed bookkeeping moved verbatim into `view::owed`; `download`, `Asking`, the
   window and the views unchanged; nothing outside the brief changed; a simpler form looked for.
2. Both tests (`the_windows_redial_asks_none_of_the_frames_delivered`, `sessions`' twin) run on the parent and on the fix.
3. Mutants redone: no `retain` in `owed`; `redialling` back to `want.clone()` of the view; refetch frames dropped from the owed want.
4. `Done.refetch`: a scratch test (not committed) that a refetched frame stays owed across a redial, on the fix.
5. The count recomputed from the committed rows; the design line read against both functions.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-27 04:50 UTC: both tests run on parent (twin fails 3/3) and fix (12/12 x3); mutants: no-retain kills both, refetch-dropped survives committed suite, killed by scratch test; next: gate --quick --parts lab,native, merge-preview line-doc size, findings
2026-12-27 04:48 UTC: fix: view:: 12/12 x3 (decoders built in scratch); next: twin test on 6f9a2ee8ea, mutants
2026-12-27 04:45 UTC: plan pushed; next: cargo test -p native-client view:: on fix and on 6f9a2ee8ea, mutants, refetch scratch test
2026-12-27 04:45 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: `claude/window-redial-owed`, `eae7c188ff` (PR 1058; it carries PR 1042's `6f9a2ee8ea`).
Reruns (*measured*, one cloud container, loopback, `series(4)`, idle timeout 300 ms, decoders built in scratch): `view::` 12/12 x3 on the fix;
the new twin test fails 3/3 on the parent ("a frame delivered came again"); the no-`retain` mutant fails both redial tests 2/2.
`Done.refetch`: still owed and asked again on the next session, by a scratch test (fix 3/3; the refetch-dropped mutant fails 2/2).
Count recomputed from its rows: 7.00x before, 1.00x after, order as pre-registered, protocol commit before the rows' commit.
Diff read: `sessions`' bookkeeping moved unchanged into `view::owed`; `download`, `Asking`, the window, the views untouched; nothing
outside the brief; the design line true of both functions. Gate `--quick --parts lab,native` green; product part and CI not run.
Minors: m1 the refetch mutant survives the committed suite (same gap in `sessions`), a test that kills it is in the findings folder;
m2 the protocol's "04:40" stamp is later than its 04:33 commit; m3 the twin test's middle line passes on the parent by order.
No fix row: m1 to m3 cost the reader, server and network nothing; they are for the row that gathers minors.
Line doc not updated: this row owns no branch. Findings: `docs/queue/WINDOW-REDIAL-ASKS-OWED-REVIEW/findings.md`.
For the owner: the desktop window's fix does what it says. An idle window no longer asks again for images it already has,
and an image re-asked after a bad cache read is still fetched. One check of that second case is not yet a committed test.
