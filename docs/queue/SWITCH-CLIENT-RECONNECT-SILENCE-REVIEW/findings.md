# SWITCH-CLIENT-RECONNECT-SILENCE-REVIEW, 2026-12-24

Blind review of PR 788 at `9926a3b53` (`claude/native-shared-switch-parts`) against SWITCH-CLIENT-RECONNECT-SILENCE's brief.
Fixtures for everything measured here: one cloud container (4 CPUs, 15 GB), debug build, loopback, no relay in the test
under review; times are only compared between arms run interleaved on that container, never quoted as a reader's wait.

## Checked

* **Nothing else changed.** `git diff b0aea33ac 9926a3b53`: `lab/switch-client/src/run.rs` (the reconnect test given
  `--silence-ms` = `native_client::redial::SILENCE`, 3 s, and its doc comment), `shared-switch-parts.md` (§7.3's m1
  range, §7.3's "not caught" marked superseded, §7.4 new), `docs/lines/native.md`. No product code.
* **§7.4's numbers recompute** from the row's `triple-runs.tsv` and `gaps-runs.tsv` (*measured*, theirs): three at once,
  before 23–395 ms, median 201, 13 of 54 over 300 ms, 12 of 54 failed; after 19–383 ms, median 152, 7 over, 0 failed; two
  at once 28–285 / 7–285 ms, medians 87 / 92, 0 failed. Every failure's RQUIET is 301–352 ms.
* **The cause, rerun** (*measured*, `rerun.tsv`, own seed 20261224, arms interleaved, three suites of one arm at once,
  18 rounds, 2026-12-24 11:58–12:18 UTC): before `b0aea33ac` failed 24 of 54, after `9926a3b53` 0 of 54. Before, a run
  failed exactly when its longest wait after conn=1's handshake was over 300 ms (24 and the same 24); each failure's
  wait from the last media row to its `change silence` was 301–451 ms. Waits: before 32–505 ms, median 252; after
  34–571 ms, median 278, 24 of 54 over 300 ms and none failed. So the silence counted is a real gap of the media rows
  (an upper bound on the read gap), not the client counting one it should not: the cause is the fixture's 300 ms under
  load, as §7.4 says. This container loaded harder than the row's (24 against 12 failures before); the fix holds at both.
  Other failures, not this row's: `a_frame_slower_than_the_silence_is_no_change` 1 before, 2 after (SWITCH-CLIENT-SLOW-LINK-DROPS).
* **Mutants redone** on `9926a3b53`, the test alone, 3 runs each (`mut.py`): unmutated 3 of 3 passed; `twice` 3 of 3
  failed (`run.rs:726`, "no handshake conn=1"); `up` 3 of 3 passed, and fails `a_native_silence_dials_once_with_the_old_dropped`
  3 of 3 (`run.rs:915`): what §7.4 says the test stops checking is checked there.
* **Simpler form.** The product's constant is the simplest form that tests the product's rule, and keeps the test true
  if the constant moves; a literal 3000 or no silence would drift from it. §7.4 says what the test no longer checks.
* CI gate run 51574417642 on `claude/release-reconnect-silence` at `9926a3b53`: success. Comment budget ok. Line doc
  `docs/lines/native.md` 12 286 bytes, merged onto `claude/native-nearby-depth` the same: within 12 288.

## Minors (none blocks)

* **m1.** The `twice` mutant fails at the test's first lookup (`the(&rows, "handshake", "conn=1")`), not at the dial
  count or `conns=2` that state the claim "dials one new connection": no mutant reaches those two assertions.
* **m2.** `docs/lines/native.md` is 2 bytes under the gate's 12 288: its next edit must trim it. This review leaves it
  untouched so the reviewed commit stays the branch's tip.

Ready to merge: `claude/native-shared-switch-parts`, `9926a3b53`.
