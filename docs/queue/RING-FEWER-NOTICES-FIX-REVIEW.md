state: done
started: 2026-12-26 06:06 UTC
heartbeat: 2026-12-26 06:16 UTC
by: kE9MWadD
outputs: review only; claude/ring-fewer-notices 483587898 ready to merge, PR 940; findings work-ledger 562b965fd

## Plan

Blind review of `claude/ring-fewer-notices` 62bde4e4b and 483587898 (PR 940) against the FIX brief and B1, m1-m5.
1. Read the diff: page reads the journal at `open`/`close` before acting; carrier `run` stops readers on every end before `close`.
2. Apply `lost-wake-probe.patch` to 483587898: the probe still passes (it pins the carrier half); check the page half is woken by the new contract clauses instead.
3. Rerun contract `transport-app-journal`, `-shared`, `-port`, carrier tests; redo the mutants (no read; read at `open` only; read after the ended-dial check); one of my own.
4. Check the protocol's decision, predictions and rule unchanged since f3acf9fd5; m1-m5 closed as worded; nothing outside the brief.
5. Look for the simpler form; check (2) is not needed (a lost wake mid-session stalling a live dial past its `close`).
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-26 06:06 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: `claude/ring-fewer-notices`, `483587898` (PR 940, draft into `claude/app-docs-gather`); not merged.
B1 closed: the page reads the journal at each dial's `open` and `close` before acting on them, and the carrier now posts `close` only after every reader stopped on every end. The review's probe, inserted by hand (the patch's context moved), passes at the tip as it must (it pins the carrier's half); the page's half is shown by two new contract clauses, equivalent to the probe's scenario.
Rerun: contract journal 76/76, shared 72/72, port 75/75, scheme 75/75, ts 87/87, ws 72/72; carrier 17/17 (18 with the probe), fmt, type-check, comment budget green; line docs within size on the branch merged onto `claude/app-docs-gather`. Mutants redone: drop the read (2 fail), `open` only (1), after the ended check (1), `swap`→`load` (3).
Protocol's decision, arms, predictions and rule unchanged since `f3acf9fd5`; m1-m5 closed as worded.
Minors for the gathering row (`findings.md`): m1 the `open` read is caught by no mutant (`close` alone passes, and suffices by the page's argument); m2 the carrier's break-to-shutdown has no test; m3 "a wake lost mid-session" names a case that does not occur.
Fixtures: Node contract fakes, Rust unit tests, one cloud container; behaviour only, no time. No WASM client here (scratch bypass of the contract's check); gate not run whole; CI did not run. No line doc changed: a review pushes nothing to the branch.
In plain words: the fix does what it says. A lost wake-up at a connection's close is now picked up when that close arrives, and the tests hang without the fix. Three small tidy-ups are left for later; none stops the merge.
