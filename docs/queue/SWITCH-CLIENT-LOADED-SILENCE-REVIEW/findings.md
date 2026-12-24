# SWITCH-CLIENT-LOADED-SILENCE-REVIEW: findings (blind; 2026-12-24)

Reviewed: `claude/native-shared-switch-parts` `514a913b5` and `b0aea33ac` (the row's two commits, on `f35462251`), PR 788,
and the row's raw rows on `claude/work-ledger` (`docs/queue/SWITCH-CLIENT-LOADED-SILENCE/`).

## Checked

* **Nothing else changed.** `514a913b5`: inside `mod tests` of `lab/switch-client/src/run.rs` only (a `log` helper, the
  messages of five assertions). `b0aea33ac`: `shared-switch-parts.md` §7.3 and `docs/lines/native.md`. No product or client
  code. Merged in a scratch tree onto `claude/native-nearby-depth` (PR 788's base): clean; line docs within 12 288 bytes;
  comment budget ok.
* **The cause shown** (*measured*). `rows_of`'s `Then::Dark` dials `relay(server, dark, false)`, the same relay
  `778ede970` and `6eabff2de` changed; the client arms its silence only with a session open (`redial.rs`
  `quiet_since().filter(|_| self.session.is_some())`). The row's rows recompute: gaps before 30.7–429.6 ms, median 212.9,
  4 of 36 over 300 ms and those 4 the 4 failures; after 8.7–46.1 ms, median 21.3, 0 of 36. Twins rounds 1–8: 1/16, 0/16.
  Suite: 0 of 36 each.
* **Rerun interleaved** (`gaps-rerun.tsv`, seed 20261225, one cloud container, 4 CPUs, debug, loopback; NOTES.md): two
  suites of one arm at once, 18 rounds. Before (`49d5e43e4` with the messages): longest wait after the second handshake
  25.2–432.7 ms, median 249.7; 9 of 36 over 300 ms, and the same 9 runs failed the silence test (9 of 36). After
  (`b0aea33ac`): 10.1–52.0 ms, median 23.4; 0 of 36 over, 0 failed. Kernel UDP RcvbufErrors a run 294–428k before,
  104–197k after (host-wide, both suites). The verdict holds on a second container's run.
* **Mutants redone** at `b0aea33ac` (`mutants.txt`): silence armed while dialling, a new session not restarting it, a
  silence dialling nothing: each 3 of 3 failed (6, 6, 0 changes); unmutated 3 of 3 passed.
* **CI**: gate on `b0aea33ac` via `claude/release-loaded-silence-review`, run 51563473862: success (parts, deploy, gate native, lab, product).

## Findings

* **M1, the reconnect test's failure caught, and not the relay** (*measured*). `the_native_reconnect_is_answered_what_it_owed`
  failed 4 of 36 before and 1 of 36 after in `gaps-rerun.tsv` (the row saw 0 of 88 after and 0 of 52 before). All five
  fail `run.rs:905` (`end ... conns=2`) with `conns=3`: after the forced change and conn=1's handshake, a `change silence`
  1.3–2.8 s later dials conn=2. This test dials the server directly (`Then::Force`, no relay), so the relay's fix does not
  reach it; it runs under the lab's default `--silence-ms 300` (`main.rs`), not the product's 3 s (`redial.rs` `SILENCE`).
  Side (*derived*, not shown): the fixture, a 300 ms silence on a loaded container with the client socket's drops that
  §7.2 leaves open; the rule counts a real 300 ms gap. §7.3's "none, so its message is not caught" stands for its runs and
  is superseded here. Fix row appended: SWITCH-CLIENT-RECONNECT-SILENCE and its review.
* **m1** §7.3's table: before, "55 051–65 487" RcvbufErrors a run; `cpu-runs.tsv` reads 7 684–65 487 (rounds 2 and 4: 7 684,
  7 871).
* **m2** The row's `mutants.txt` and its Resume lines carry times 11:15–11:50 UTC on work pushed by 10:09 UTC; the dates
  of its sources do not match the commits.

Ready to merge: `claude/native-shared-switch-parts`, `b0aea33ac` (the row's work; M1 is its own fix row, m1 and m2 minors
for the gathering row).
