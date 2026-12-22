state: done
started: 2026-12-22 21:41 UTC
heartbeat: 2026-12-22 21:43 UTC
by: EEfy1C8K
outputs: claude/window-held-cause, 4b82eb978, PR 655

## Resume

2026-12-22 21:43 UTC: Page, design T3 clause, line doc at 4b82eb978. Next: gate --quick to ledger log, PR 655 body note, done.
2026-12-22 21:41 UTC: B1 and m3's summary on claude/window-held-cause 6df47570a (script matches nearest row; summary regenerated). Next: the page (B1 alignment, B2, m1-m4), line doc, gate --quick, PR 655 body.
2026-12-22 21:41 UTC: claimed. Next: the brief.

## Result

Done on `claude/window-held-cause` (PR 655 updated, draft): `6df47570a` (script, summary), `4b82eb978` (page, T3, line doc). No new run.
* B1: `cause_summary.py` matches each ask to its frame's row nearest its `ask written` line, the offset from one-row asks; `cause-summary.txt` regenerated and reproduces from the rows. 100M-deep far ask: D admit 0 ms, wire 105–305; W admit 427, wire 201; 5M-loss D fill `write_us` 13.95 s. §Alignment restated: one-row asks within −0.8…+0.6 ms (derived), smallest wire 105 ms; the old −72 ms reading corrected in place.
* B2: the 20M paragraph, verdict and plain words now say admit +390 ms is the ask waiting for room in W's ≈1.3 MB window (smaller than the 2.15 MB frame; its size, not its re-set), wire +485 ms is fill bytes beside the ask; *theory*: the bounded variant would not change the admit.
* m1: 5M-loss W fill `write_us` 23.57–25.10 s vs D 13.87–13.96 (+10 s, not ≈3); loss over the fill W 0.04/0.51/0.04 vs D 0.01; the fill link-bound in both arms. m2: 4.96–4.98 Mbit/s (2.9 s for the 1.78 MB). m3: frames-twice MB, the fill's rate and cwnd over the 3 s before the far ask added to the summary; the rest labelled derived. m4: the path bytes' join named as not reproducible.
* Verdict unchanged (no rerun; memory stays at quinn's 10 MB); its reason now names the window's small size as well.
* Departure from the brief's "nothing else changed": `docs/transport/design.md` T3's clause "else unattributed" corrected, as CLAUDE.md's "Keeping it true" requires; one line, for the review to judge.
* Gate: `--quick` stops at prerequisites (no WASM build in this container; log in `docs/queue/WINDOW-HELD-CAUSE-FIX/gate.log`); comment budget ok. Lab and docs only.
In plain words: the review caught a matching slip in the analysis script and a softened conclusion; both are fixed, the numbers that moved are restated, and the decision (keep the normal memory setting) stands. WINDOW-HELD-CAUSE-FIX-REVIEW is next.
