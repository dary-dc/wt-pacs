# NATIVE-SWITCH-PHONE-HARNESS-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/native-switch-harness` `cf055bf29..33756f7cc` (draft PR 615 into
`claude/lab-tools`), against the brief of NATIVE-SWITCH-PHONE-HARNESS-FIX and `docs/queue/NATIVE-SWITCH-PHONE-HARNESS-REVIEW/findings.md`.
2026-12-22.

## Fixture (measured, this container)

x86_64 Linux cloud container; no phone, no emulator, no Android NDK. A fake adb (`phone_test.py`) stands for the phone. Nothing
here checks the Android-only code (`set_network`, the mark read on a phone); the aarch64-linux-android build was not run.

## Claims rerun (measured)

* `cargo test -q -p switch-client` at `33756f7cc`: 23 passed. `python3 lab/switch-client/phone_test.py`: 32 `ok`, 0 `FAIL`. Both as the result says.
* The new Python tests against `cf055bf29`'s `phone.py`: 4 FAIL (m1's "every cycle starts with Wi-Fi the default"; m2's three).
  m3's settle test passes there, as the result says (the behaviour was already right; it is held by mutants instead). The new Rust
  tests do not compile at `cf055bf29` (`Cpu`, `network_of`, `destination` absent).
* `scripts/comment_budget.sh`: ok. `scripts/gate.sh --quick --no-browser`: stops at its prerequisite (no WASM client build here), as it did
  for the first review; log `gate.log` beside this file. No CI workflow runs on this branch.

## Mutants (this review's own)

* Python, 6, all killed: the enable after fill cycles only (m1); the skip removed (m2); the skip without its enable; `if not back` → `if back is None`;
  E-err unbound (m3); the settle ignoring cellular presence (m3).
* Rust, 10: killed 6 (the `cpu` arm dropped; the first `cpu` row at the start rather than at 1 s; each row cumulative rather than since the last;
  the mask dropped; the move always to the default; the move to the standby whenever one is given). Survived 4, three distinct:
  * **R2** system time dropped, two forms (`[ru_utime, ru_stime]` → user twice; only the first summed): the test burns user time only.
  * **R6** the row in ms rather than µs (`as_micros` → `as_millis`): the row test checks the value parses, not its size.
  * **R5** the row stamped at write rather than at read: inside the test's 200 ms window; named by the author in PR 615.

## Against the brief

B1, m1, m2, m3 and m5 are closed as the brief asks; the diff touches only `lab/switch-client/src/{path,rows,run}.rs`, `phone.py`,
`phone_test.py`, the README and `docs/lines/native.md`. Nothing else changed. The simpler form: none found; `destination` and `network_of`
are the smallest pure cuts, and the `cpu` reader is one task and one select arm.

## Minor (none blocks)

* **m1: the `cpu` row's two parts the protocol's rule rests on are not held by a test** (R2, R6). §5.3's rule is on user+system time in a
  unit; on a phone a QUIC client's system time (send and receive calls) is theory, not measured, a large share. A test that spends
  system time (a loop of small writes to `/dev/null`) and asserts a row's `us=` is within a range of the wall time spent would kill both.
* **m2:** `getrusage`'s return is not checked (theory: with `RUSAGE_SELF` and a valid pointer it does not fail on Linux).
* **n1:** `RUSAGE_SELF` excludes children, so the `sh -c 'svc wifi ...'` the client spawns is not counted. §5.3 asks for the CLI's own time,
  so this is right; PHONE-SITTING-PLAN may want to say that a `svc` start competes for the phone's CPU in the switch's second.

## Verdict

ready to merge: `claude/native-switch-harness`, `33756f7cc` (into `claude/lab-tools`, by the coordinator at the owner's word, §Merges).

## For the owner, in plain words

The fixes asked for are in and do what they say: the phone tool now records each second how much processor time the test program used,
turns Wi-Fi back on after every run, and skips with a note any run where Wi-Fi did not return. I broke the code on purpose sixteen ways;
the tests caught twelve. The three they miss are small: whether the processor time includes time spent inside the phone's system, its
unit, and a stamp a fraction of a second late. The code itself is right on all three. Still only tried against a pretend phone.
