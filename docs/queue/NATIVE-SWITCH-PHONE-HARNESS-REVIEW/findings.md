# NATIVE-SWITCH-PHONE-HARNESS-REVIEW: findings

Blind review (this session wrote none of the work) of draft PR 615, `claude/native-switch-harness` `cf055bf29` into
`claude/lab-tools`, against the brief of NATIVE-SWITCH-PHONE-HARNESS and `docs/native/evidence/native-migration.md` §5.3
(`claude/native-migration-theory`). 2026-12-22.

## What was rerun (measured, this container: x86_64 Linux, no phone, no emulator, no NDK)

* `cargo test -q -p switch-client` in `lab/`: 19 passed. `python3 lab/switch-client/phone_test.py`: 23 `ok`, no `FAIL`
  (the row's result says 24/24; the script prints 23 checks at this commit).
* Mutants redone (the author's twelve are not named anywhere, so these are this review's own):
  * Python, 10: killed 7 (restore's Wi-Fi direction, the block order unseeded, the fill's Wi-Fi re-enable dropped, the 10 s
    extra settle dropped, the fill's switch frame off by one, the fill rerun dropped, SIGTERM not caught). Survived 3:
    E-err left unbound (`BOUND = ("D1", "E-os")`); the settle's wait ignoring cellular presence (`... == bool(value)` →
    `True`); the straddle test made inclusive (`<` → `<=`, a tie in µs, immaterial).
  * Rust, 7: killed 2 (the first-byte switch never fired; a timed switch fired 1 s early). Survived 5: the IPv4 rule group
    bit dropped from `GROUPS`; `next()` taking the standby network even when the default has a route; the mark not masked
    to 16 bits; the `os` trigger comparing whole paths; trimming the command (equivalent). The first four run only on
    Android, where no test reaches; `next()` and the mask are pure decisions a host test could hold.
* `scripts/gate.sh --quick --no-browser`: stops at its prerequisite (no WASM client build in this container), log
  `docs/queue/NATIVE-SWITCH-PHONE-HARNESS-REVIEW/gate.log`; no CI workflow runs on this branch or its PR base.
  `scripts/comment_budget.sh`: ok.
* Not rerun: the aarch64-linux-android build (`cargo check --target aarch64-linux-android` stops at `ring`'s build script
  without an Android C compiler; the NDK was not fetched). The Android-only code (`set_network`, the mark read on a
  phone, the rule events) is therefore checked by neither this review nor any test: by the author's build alone.

## Against the brief

Built, each as the brief lists: `mobile_data_always_on` set, settled by `dumpsys connectivity` and restored; the Wi-Fi
command (sent by the client on its own clock rather than by the harness: simpler and on the phone's clock, and said in
the README); `android_setsocknetwork` with the handle `netId << 32 | 0xcafed00d` (sourced in the README); the four
conditions in seeded blocks and each round's arms in a seeded order; the fill's switch at the middle frame's first byte;
`phone_net.py` reused; settings restored on a normal end, an exception, a hung adb, SIGTERM, SIGHUP and ctrl-C (the
fake-adb tests hold the first four). Nothing outside the brief changed except the policy-rule events in the rtnetlink
watch, which §4 (I5) needs to see a default-network change on Android. What the protocol loses is named in the README
§The phone. The simpler form: none found that keeps the same behaviour.

## Blocker

* **B1: the run cannot say where the phone saturates.** §5.3 *Where the hosts saturate*: "the run records the CLI's CPU
  time per second and claims nothing from a second above 50 % of one core". The harness records none (README: "not
  collected"). The brief's list did not name it, but the brief also says §5.3 "cannot run" without what it lists, and
  the phone sitting (`queue-measure-2026-12-22.md` §The phone: one sitting) takes this cell as ready when this review is
  done: a three-hour sitting would then carry no saturation record, against `CLAUDE.md` §Measurement ("Say where the host
  saturates and claim nothing past it"). Simplest fix: the client writes a `cpu` row each second with its own user+system
  time since the last row (`getrusage(RUSAGE_SELF)`, in `libc` for Android), on the rows' clock; a host test holds that
  the rows appear and grow under load.

## Minor (none blocks)

* **m1: Wi-Fi is turned back on only after a fill cycle.** A pace client that exits before its 20 s switch (too few
  `--pace-frames`, or an error after the 8 s switch) leaves Wi-Fi off; every later cycle then waits 60 s and runs with
  `wifi_default_before: false`, until the end's restore. `svc wifi enable` after every cycle is idempotent and closes it.
* **m2: a cycle runs when Wi-Fi did not come back.** `wait()` returns after 60 s whether or not Wi-Fi is the default, and
  the cycle then binds the "before" arms to whatever is default. The row says so, but the cycle is spent; stopping or
  skipping with a row would keep the 192-cycle plan honest.
* **m3: two protocol steps no test holds.** The settle's wait on cellular presence (the fake adb brings cellular up and
  down at the same instant as the setting) and E-err's binding. A fake whose cellular network lags the setting by a few
  polls, and an assertion over all three bound arms' flags, kill the two surviving mutants.
* **m4: the fill's straddle is judged against the command's start.** `straddled()` reads the `switch` row (the moment
  `sh -c 'svc wifi disable'` is spawned), not the loss; theory, not measured: `svc` starts a runtime and the interface
  goes some time later, so a frame can count as cut that finished before Wi-Fi went. The protocol's wording ("sent ...
  when the client's rows show the first byte") supports the reading used; the rows carry the netlink `del_addr`, so the
  analysis can judge the straddle against the loss without a code change. Say which in the sitting plan.
* **m5: `next()` and the 16-bit mask are untested pure decisions** (survived mutants above); a function over the two route
  results would let a host test hold "standby only while the default has no route".
* **m6:** the result's "phone_test.py 24/24" is 23 checks at `cf055bf29`; the twelve mutants are not named in the PR, the
  commits or the README.

## Verdict

Not ready to merge: B1. Fix row NATIVE-SWITCH-PHONE-HARNESS-FIX (B1, m1 to m3, m5; m4 to PHONE-SITTING-PLAN) and its review
appended to `docs/queue-measure-2026-12-22.md`.

## For the owner, in plain words

The tool that will run the native-app test on your phone does what it was asked: it flips Wi-Fi and the keep-mobile-on
setting, pins each connection to a network, shuffles the order by a seed, and always puts the phone back as it was. It
has only been tried against a pretend phone. One thing is missing before the phone session: the test plan says to record
how busy the phone's processor is each second, so that a slow second caused by the phone itself is not blamed on the
network, and the tool does not yet record it. That is a small addition. Two smaller gaps: Wi-Fi could stay off for a
while if one run ends early, and two steps have no test.
