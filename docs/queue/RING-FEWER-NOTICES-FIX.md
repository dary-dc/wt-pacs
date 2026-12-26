state: done
started: 2026-12-26 05:46 UTC
heartbeat: 2026-12-26 05:58 UTC
by: k5vW1MdA
outputs: claude/ring-fewer-notices 483587898 (62bde4e4b), PR 940; gate log work-ledger 7d0d92bc7

## Resume

2026-12-26 05:54 UTC: 06:25 UTC 483587898 pushed: page corrected, m1-m5, line doc 12280 B. Next: line doc on merged tree onto claude/app-docs-gather, scripts/gate.sh --quick --brief, then done.
2026-12-26 05:53 UTC: 06:10 UTC 62bde4e4b pushed: edge reads in app-session.ts, carrier run breaks to shutdown, contract clauses (journal 76/76, fail 2 on the tip before, mutants open-only and after-ended fail 1), carrier test 17/17. Next: page §Why no wake is lost, m1-m5, line doc, gate.
2026-12-26 05:48 UTC: 05:55 UTC claimed; brief's plan (1) chosen: page reads the journal at a dial's open and close, plus the carrier's run awaits its readers' stop on every end. Next: code on claude/ring-fewer-notices, contract clause, Rust test, mutants, page §Why no wake is lost, m1-m5.
2026-12-26 05:46 UTC: claimed. Next: the brief.

## Result

Done. B1 fixed on `claude/ring-fewer-notices` (PR 940): `62bde4e4b` (code, tests), `483587898` (page, minors, line doc).
Fix, the brief's simplest form (1): the page reads the journal at each dial's `open` and `close` before acting on them (`app-session.ts`, one line); the carrier's `run` now breaks to `readers.shutdown()` on a failed FoD write too, so `close` always follows every reader's stop (it returned early before, leaving readers aborting behind the close). Form (2), a reserved permit, not needed: the clauses below pass without it. Removes nothing; no new flag.
Tests: two contract clauses (journal 76/76): a wake lost as a session ends, the next dial's frame still arrives; and a session alive beside it gets its frame after the page closed the first. Both "hung" on the branch tip before the fix (= the drop-the-read mutant); read at `open` only, or after the ended-dial check: the second fails. Carrier test (17/17): a reader stopped before its wake leaves its record written and `asleep` 0; the `swap`→`load` mutant fails it. Deviation: the Rust test cannot fail on `ee48c6c97`, since the page's read is the fix; it pins the carrier's half the page relies on.
Page `ring-fewer-notices.md`: §Why no wake is lost corrected in place (cancellation, per-dial order), §Tested, §In plain words; m1–m5 closed (0.51 → 0.505, the value `wakes-verdict.json` holds).
Gate: `--quick` stops at its prerequisites (no WASM client here); pieces run by hand are listed in `docs/queue/RING-FEWER-NOTICES-FIX/gate.log`. CI did not run (PR not into the release). No counted run owed.
Fixtures: Node contract fakes and Rust unit tests in one cloud container; behaviour only, no time.
In plain words: when a connection closed at the wrong moment, the app could mark the page as woken and be stopped before the wake left, and the page then slept for good. Now the page also checks the shared notes whenever a connection opens or closes, so a lost wake is picked up at the next one. Tests show it hung before and works now.
