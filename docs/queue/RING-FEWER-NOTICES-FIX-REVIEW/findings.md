# RING-FEWER-NOTICES-FIX-REVIEW: findings

Blind review, 2026-12-26, of `claude/ring-fewer-notices` at `483587898` (PR 940, draft into `claude/app-docs-gather`):
the fix's commits `62bde4e4b` and `483587898` against its brief, B1 and m1 to m5 of
`docs/queue/RING-FEWER-NOTICES-REVIEW/findings.md`. Fixtures: Node contract fakes and the carrier's Rust unit tests in one
cloud container; behaviour only, no time. No WASM client here, so the contract ran from a scratch copy of `run.mjs` with
its WASM check removed (not committed); `scripts/gate.sh` not run whole; CI's gate did not run (PR not into the release).

## What holds

* **B1 closed.** The page reads the journal at a dial's `open` and `close`, before the ended-dial check
  (`app-session.ts`), and the carrier's `run` now breaks to `readers.shutdown()` on a failed FoD write instead of
  returning past it, so every end posts `close` after every reader stopped (read: `Carrier.dial`'s task posts `close`
  after `run` returns; `Carrier.kt` forwards every event to the dial's port through `close`). A wake swallowed by a
  stopped reader leaves `asleep` 0 (*shown*, carrier test); the page's read at that dial's `close` drains the record
  and stores `asleep` 1, so the next record wakes it again (*read*; *shown* by the clauses below).
* **The probe.** `lost-wake-probe.patch` does not apply as is (context moved); its test inserted by hand at
  `483587898` passes (18/18), as it must: it pins the carrier's half, which the fix leaves as it was. Its page half is
  replaced by an equivalent: two contract clauses (`lostWake` in `fake-app.ts`: a wake swallowed, the dial closed, the
  next dial's frame, and a dial alive beside it, arrive), and the carrier test
  `a_reader_stopped_before_its_wake_leaves_its_record_for_the_page`, the probe's scenario with the record's state checked.
* **Tests rerun:** contract `transport-app-journal` 76/76, `-shared` 72/72, `-port` 75/75, `-scheme` 75/75,
  `transport-ts` 87/87, `transport-ws` 72/72; carrier `cargo test` 17/17, `cargo fmt --check` clean; type-check (product,
  contract) and comment budget green; line docs within 12 288 bytes on the branch merged onto `claude/app-docs-gather`
  (clean merge).
* **Mutants redone** (`app-session.ts` and `dist/app-session.js` rebuilt each time, `transport-app-journal`): the edge
  read dropped, 2 fail; read at `open` only, 1; read after the ended-dial check, 1; the edge read a no-op, 2. Rust:
  `swap` made a `load`, the new test and two others fail. As the fix's Result says.
* **Protocol unchanged.** From `f3acf9fd5` to `483587898`, §The decision, §The arms, §What is read, §Predictions and the
  rule are as pre-registered; §The journal is corrected in place, dated and labelled; m1 to m5 closed as worded (m4's
  0.505 is `wakes-verdict.json`'s `journal decode on` `ui_s_per_gib`).
* Nothing outside the brief changed (page client, contract fake, carrier, the page, the line doc).

## Minors (none blocks; for the gathering row)

* m1: the read at `open` is caught by no mutant: read at `close` only passes 76/76, and the page's own argument needs
  only `close` (every end posts it after its readers stopped). The simpler form is `close` alone, or a clause naming what
  `open` adds.
* m2: the carrier's `run` change (break to `readers.shutdown()` on a failed FoD write) has no test: put back as `?`, the
  carrier passes 17/17. It is the half the page's argument relies on ("on every end"); a test needs a control stream
  whose write fails.
* m3: §The journal's "a wake lost mid-session is recovered at the next dial's edge": no wake is lost mid-session (only
  `readers.shutdown()` stops a reader inside its send); say so, or name the other case.

Ready to merge: `claude/ring-fewer-notices`, `483587898`.
