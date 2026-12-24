# NATIVE-SHARED-SWITCH-PARTS-FIX-REVIEW: findings

Blind review (§Reviews, code) of the fix on `claude/native-shared-switch-parts`, `1847dba7b..14cbe3380` (PR 788), against
`docs/queue/NATIVE-SHARED-SWITCH-PARTS-REVIEW/findings.md` and the fix's brief. 2026-12-24, one cloud container (4 CPUs,
shared with nothing but the runs named here). Scripts and raw rows beside this file.

## Each finding

* **B1 closed.** `redial.rs` `dial` raises one count, `tries`, for every dial made while an ask is owed, whatever ends it;
  a frame restarts it; the dial after the sixth fails the owed asks instead. `silent_accepted_sessions_spend_tries` (the
  review's test, made stricter: the ask failed and exactly `TRIES` silence re-dials) passes. `client/native` tests: 30
  passed, 1 ignored.
* **M1 closed in the code** (read against `client/transport/downloader.js:707-724` and `docs/ARCHITECTURE.md` §Re-dial and
  re-issue): retry at `dialled_at + 1 s`, start to start, as `sleep(redialMs - (now - dialledAt))`; the browser too waits
  after the sixth failure before failing the asks, as this does. The deadline doubles only on `Elapsed`, at most 120 s,
  and is 5 s again on `Dialled(Ok)`. Two of its clauses are not held by a test (m1).
* **M2 closed.** A failed bind spends a try and sets the retry; `a_failed_bind_is_retried` passes and its clause's mutant
  is killed. The retry dials the default route; none, it waits for `moved`.
* **M3 closed.** `claude/release-native-shared-switch-parts` at `14cbe3380`: gate run 51532858327 green (push; parts
  product, deploy). Its native and lab parts ran in run 51531413009 on `eac1dd580`, green (native log: "GATE OK in 178 s,
  parts native; nothing skipped"); `eac1dd580..14cbe3380` changes two docs only, so the code at the tip passed every part.
  Run 51531523719 (`38a084411`) red on links only, fixed by `14cbe3380`.
* **m1 (the earlier review's) closed**: the three survivors now killed (frame restart: killed here too). `moved`'s reset
  was removed rather than tested (m3 below).
* **B2: the change is cleared; the relay's fix is partial (M1 below).** Whole `cargo test -p switch-client`, three arms
  interleaved in a seeded order, 12 rounds (`suite.py`, `lab-suite-runs.tsv`), *measured*:

  | arm | runs | `a_frame_slower_than_the_silence_is_no_change` failed | `the_reader_keeps_asking_…` failed |
  | --- | --- | --- | --- |
  | before the change, `2f8e2b6ad` | 12 | 3 | 2 |
  | the change, `1847dba7b` | 12 | 4 | 4 |
  | the fix, `14cbe3380` | 12 | 1 | 3 |

  The test fails before the change, so B2's "turned flaky at this change" does not hold; the fix's cause (the relay's
  socket overflowing) is real: the test alone, interleaved, 10 runs each (`slow.py`, `slow-link-alone.tsv`): the kernel's
  UDP `RcvbufErrors` rose 450–504 a run at `1847dba7b` (2 of 10 failed) and **85–96 at the tip** (0 of 10 failed).
* **m2, n2 (the earlier review's)** left with a reason (not a line each); n1 closed (`--cert-sha256`'s help back).
* **Nothing else changed**: the diff is `redial.rs`, `run.rs`'s relay, `main.rs` (n1 and one doc line joined), the page
  §6–§7, `first-version.md` §3 rule 5, the line doc. Line docs within 12 288 bytes at the tip.
* **The simpler form**: one count and one start time, the three resets and `dial_deadline` gone; nothing simpler found.

## Majors

**M1. The relay still loses datagrams and the slow-link test still fails.** §7 says the relay now sends "losing none" and
the fixed test failed 0 of 18; here it failed 1 of 12 in the whole suite (round 9) and the kernel still counts 85–96 UDP
receive-buffer drops in each run of the test alone (*measured*, the counter is host-wide: which socket drops them is not
located). Not a merge blocker: the suite is not in `scripts/gate.sh`, the test fails as often without the change, and no
product code is involved. Fix row SWITCH-CLIENT-SLOW-LINK-DROPS and its review appended, after SWITCH-CLIENT-REASK-FLAKE
(running, the same file and branch).

## Minors

* **m1. Three mutants survive** (`mutate.py`, `mutants.tsv`, 12 of 15 killed against `redial::tests`): the dial's deadline
  replaced by `DIAL_DEADLINE` (the doubling is checked on the field, never on a dial); `dialled_at` never set (the 1 s
  start-to-start is checked against the field itself, so retries at once would pass); a give-up keeping the fill
  (a clause older than the fix). The code is right by reading; the tests do not hold the first two.
* **m2.** `first-version.md` §3 rule 5 still says "Tries count only while a network exists … a dial whose network went is
  tried again at the next network event, not on the timer", while a failed bind now spends a try and sets the timer.
* **m3.** Page §6: "A network change no longer restarts the count, which is the browser's". The browser's network-change
  dial (`networkChange: "redial"`, a lab option) does restart it once it connects (`downloader.js:713`, `if (idle) redials
  = 0`); its product default makes no dial on a network change. The sentence should name which.
* **n1.** §6's "17 of 17 mutants" are the fix's own list; the clauses of m1 were not in it.

## Verdict

No blocker. **Ready to merge: `claude/native-shared-switch-parts`, `14cbe3380`.** M1 has its fix row; m1 to m3 and n1 go
to the row that gathers minors.
