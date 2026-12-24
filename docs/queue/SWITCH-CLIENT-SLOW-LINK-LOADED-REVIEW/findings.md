# SWITCH-CLIENT-SLOW-LINK-LOADED-REVIEW (blind, 2026-12-24)

Reviewed `claude/native-shared-switch-parts` at `e7f5e5df7` (fix `496d2799b`), PR 788 (draft, into `claude/native-nearby-depth`).

**Verdict: no blocker. Ready to merge: claude/native-shared-switch-parts, e7f5e5df7.**

## Checked

* *Nothing outside the brief:* against `a8119b19f` the diff is `lab/switch-client/src/run.rs` (the relay's socket from the
  server gets `SO_RCVBUF` 4 MiB, in `mod tests`), §7.2, §7.3 and a new §7.5 of `shared-switch-parts.md`, one line of
  `docs/lines/native.md`. No client or server code. Merged in a scratch tree onto `claude/native-nearby-depth`: every line
  doc within 12 288 bytes. CI's gate run 51610140241 on `e7f5e5df7` read: lab, native, product, parts, deploy green.
* *The protocol before the runs:* `dcea2d291` (13:58:10 UTC) before the counted rows (first pushed 14:08); `e3b62b310`
  (14:33) before the mechanism run (14:40). The counted run lost rounds 8-18 to a rebase and reran them in the seeded
  order (NOTES.md); disclosed.
* *Numbers recomputed from the row's raw rows (derived):* cause runs 9 of 210 slow-link failures (3/90, 1/51, 5/69);
  drops read in file 3 and the mechanism run: 18 of 129 loaded suites with 1-84; 6 failures with drops read, each 1-15
  (5 in file 3, 1 with 12); counted run before 1/54, after 0/54; mechanism run drops 11/60 before (3-84), 0/60 after;
  slow-link failures 1/60 before, 0/60 after; 0.957^54 = 9 %. All as §7.5 says, but see m1.
* *Rerun here, interleaved, as written* (`NOTES.md`, one cloud container, 4 CPUs, debug, loopback, `rmem_max`
  4 194 304; before `a8119b19f`, after `e7f5e5df7`; same seeds as the row's):
  - counted run (`runs.py BIN OUT 1 3`, 18 rounds, `count-runs.tsv`): the slow-link test failed 0 of 54 before, 0 of 54
    after: inconclusive by the protocol (before failed none), as the row's own counted run was. One other failure, after:
    `a_dark_path_changes_once_per_silence`, `run: handshake: timed out` (run.rs:721), the first dial; the same message is in
    `SWITCH-CLIENT-RECONNECT-SILENCE/gaps-runs.tsv`, before this fix existed.
  - mechanism run (`mech.py`, 20 rounds, `mech-runs.tsv`, `cause.py` copy that also names every failed test): the relay's
    socket from the server dropped in 10 of 60 suites before (3-99), 0 of 60 after. The slow-link test failed 3 of 60
    before (2 on the change count, with 16 and 12 drops; 1 a first-dial handshake timeout, no drop), 0 of 60 after. No
    other test failed in either arm. The row's mechanism verdict holds on a second run.
* *Mutant redone:* line 216 (`self.quiet_since = self.quiet_since.max(at);`) removed from `e7f5e5df7`: the slow-link test
  alone fails 3 of 3 (run.rs:967); unmutated it passed 2 of 2.
* *Simpler form:* a longer lab silence for this test would stop it checking what its name says; `socket2` would trade the
  one `unsafe` for a new direct dependency (only `libc` is one now). The 4 MiB buffer is the simplest found.

## Minors (wording; the gathering row's)

* **m1.** §7.5: "No other test failed in either arm" is not what the row's mechanism rows say: 3 suites failed another
  test (round 11 after twice, round 12 before once), names not recorded by `cause.py`. In the counted run it holds. Say
  "No other test failed in the counted run; in the mechanism run 3 suites failed a test not recorded (2 after, 1
  before); the review's rerun named every failure and found none besides the slow-link test's."
* **m2.** The buffer is set in `relay()`, which the dark relays use too (`Then::Dark`), not only the slow-link one as
  §7.5 and the commit say. By theory it changes nothing for them (a dark relay drops either way; a datagram buffered
  across the end of the dark now arrives late instead of lost) and the reruns show no change; one clause in §7.5 says so.
* **m3.** The fix is inert where `net.core.rmem_max` is the common 212 992 (§7.5 says so), so a CI runner's suite keeps
  the drop; `cargo test -p switch-client` staying out of the gate is why that is not a red gate. Not measured on a runner.

Raw rows: `count-runs.tsv`, `mech-runs.tsv` here; `cause.py` is the copy run.
