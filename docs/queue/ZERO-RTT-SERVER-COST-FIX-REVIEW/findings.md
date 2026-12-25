# ZERO-RTT-SERVER-COST-FIX-REVIEW: findings

Blind review (this session wrote none of the work), 2026-12-25, of `claude/zero-rtt-server-cost` at `6b0f1524d` (draft
PR 857 into `claude/release-v0`, three commits on `3fc01819f`) against ZERO-RTT-SERVER-COST-FIX's brief and
`docs/queue/ZERO-RTT-SERVER-COST-REVIEW/findings.md`. Fixture: this cloud container, `cargo test --locked -q --lib` in
`server/`, quinn 0.11.11 from `patched/quinn` (the workspace's `[patch]`). Behaviour only; no time is quoted.

## Mutants redone against the new test (`early_data`: four tests)

| mutant (on `85972b69a`'s match) | result | killed by |
|---|---|---|
| A: the refusal removed (`Some(_) => {}`) | killed | `only_a_read_is_taken_from_early_data` (:1160), `a_non_read_after_a_read_in_early_data_ends_the_session` (:1188) |
| B: only the first early message gated | killed | `a_non_read_after_a_read_in_early_data_ends_the_session` (:1188) |
| C: the close-reason guard removed (`3fc01819f`'s form) | survived, 4 passed | none: as the fix's record says |
| D: lift on `Some(Some(true))` only (the brief's form) | killed | `only_a_read_is_taken_from_early_data` (:1350) |
| E (this review's): `.fuse()` removed | survived, 4 passed | none |

All four match `docs/queue/ZERO-RTT-SERVER-COST-FIX/mutants.diff`. The new test passed 3 of 3 runs here; the server's
default test suite 200 passed, 0 failed (the `telemetry` feature's run not redone); `comment_budget.sh` ok.

C and E reach only a connection that has already ended (quinn gives `false` from `terminate`, and a fused future is
polled again only then), where nothing can be sent: neither is observable from a test (*theory*), so their surviving
is not a gap in the test. The guard is sound by source: `terminate` sets `self.error = Some(reason.clone())`
(`patched/quinn/src/connection.rs:1212`) before `let _ = x.send(false);` (`:1225`), under the same state lock that
`close_reason()` reads (`:389`), so a `false` from an ended connection is always seen with its close reason. A
completed dial gives `x.send(self.inner.accepted_0rtt())` (`:1120`): `false` there means only that 0-RTT was not
accepted, which is why the brief's "`true` only" (D) is wrong and the fix's deviation from its brief is right.

## The corrected sentences against their sources

* B1 on the page: the two quoted quinn lines and their line numbers match the source above.
* M1: the page's line 4 and a new Verdict item, corrected in place with a *Corrected 2026-12-25* mark as
  `docs/adr/disk-access.md` §2 does. RFC 9114's sentence is quoted verbatim and is in §7.2.4.2 Initialization (read
  from rfc-editor.org's text). The browser's gain from tokens is labelled *theory* / *not measured*.
* M2: 256 places, two tickets a handshake, about 128 dials, *derived*, the size as the lever: in the Gain, in the
  Recommended's provisional inputs, in the owner's paragraph and in `design.md`'s 0-RTT line. Matches the review.
* M3: the `early` 262 144 B cell named in the Verdict as owed before adoption, its numbers (4.95, 5.26 against 4.27,
  5.05; 5 rows) as the review read them.

## Nothing outside the four items

`git diff 3fc01819f 6b0f1524d`: `server.rs` (the gate's match, a clone of the connection, the fuse, the new test),
the page, `design.md`'s one 0-RTT line, `WIRE.md`'s test list (the new test's name), `docs/lines/native.md`'s entry.
Nothing else. Simpler form looked for: the guard is one condition on the existing match arm, no flag; none smaller
that keeps D's case found.

## Minors (wording; gathered later, no fix row of their own)

* m1. The owner's paragraph says the `early` cell read "a little slower, within the noise of five runs"; the review's
  and the Verdict's "not shown to be a regression, not shown not to be" is the claim the rows hold.
* m2. `docs/lines/native.md` says "Owed: the fixes' review": now done (this file).
* m3. The gate's comment is two lines (CLAUDE.md: "two is a smell"); it is an invariant the type does not carry, so
  it may stand.

## Gate and CI

`scripts/gate.sh --quick --brief` on `6b0f1524d` stopped at its prerequisites (no WASM build of the client in this
container), as the fix's did: `gate.log` here. CI did not run on PR 857's head (0 check runs read by `gh api`).

## Verdict

No blocker. B1 and M1–M3 are closed; nothing else changed. Ready to merge: `claude/zero-rtt-server-cost`,
`6b0f1524d`, once CI's gate is green on PR 857, which it has not run. Not merged: the owner decides whether 0-RTT is
taken.
