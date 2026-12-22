# NATIVE-HARNESS-CLOSE-FIX-REVIEW: findings

Blind review (by `b9fw9Koe`; the work by `4ZQrZsWy`) of `claude/native-switch-harness` `33756f7cc..8cf66ed85`, draft PR 615
into `claude/lab-tools`, against the brief (`docs/queue-measure-2026-12-22.md` §NATIVE-HARNESS-CLOSE-FIX) and the row's plan.
2026-12-22. Fixtures: this container, x86_64, loopback only; no phone, no emulator, no netlink. Behaviour only, no time quoted.

## Verdict

**No blocker. Ready to merge: `claude/native-switch-harness`, `8cf66ed85`** (into `claude/lab-tools` by PR 615, at the merge rule's word; not merged here).

## What was checked (measured, this container)

* **Scope.** Six files change: `run.rs` (the fix and its test), `path.rs` (`still_assigned` and its host test), `main.rs` (one doc line),
  the README, `docs/lines/native.md`, the new workflow. Nothing outside the brief. The `run.rs` and `path.rs` changes are line for line
  `claude/native-switch-emulated` `3cf8ed38b`, adapted to this branch's `Path` (`self.path.source`, `next: Path`), plus one new row,
  `close`, written by `retire_old`. No simpler form found: it is the reviewed shape, nothing added but the row.
* **Test first.** At `4d12ed89b` (the test alone) `a_reconnect_beside_a_live_old_path_lets_the_old_connection_finish` fails 3 of 3,
  at `run.rs:560` (an owed frame not whole between the dial and conn 0's close).
* **Green.** At `8cf66ed85` `cargo test -p switch-client`: 25 passed. The new test alone: 10 of 10 passed.
* **Mutants, redone on `8cf66ed85`, each fails the new test:** M1 close-before-dial restored (the old session closed before the
  redial); M2 the old connection closed at once after the dial; M3 the kept frames asked again on the new connection; M4 a fill keeps
  nothing; M5 the old closed whether paid or not; M6 the make-before-break branch never taken. `still_assigned` constant `true` and
  constant `false`: each fails `an_address_stays_while_the_host_has_it`.
* **CI.** `.github/workflows/switch-client-android.yml`: push to this branch only (path-filtered), `permissions: contents: read`,
  no secret, `persist-credentials: false`, actions pinned by commit (checkout as `gate.yml` pins it), no existing workflow changed.
  Runs 51086276713 (`6b7c7a89a`) and 51086969229 (`8cf66ed85`) both succeeded; their logs give NDK 27.3.13750724, Rust 1.97.0, an
  aarch64 PIE for `/system/bin/linker64`, and the same sha256 `e96136e54dfcdffeef325c09e7991f0885ac90e060b3001fa232a6d6e7a9a5e1`,
  as the Result and PR 615's body say. Same binary at both commits is expected: `8cf66ed85` changes only docs, `6b7c7a89a` only a test.
* `scripts/comment_budget.sh`: ok. `cargo clippy -p switch-client --all-targets`: no warning in `switch-client` (one pre-existing,
  in `server/`). `cargo fmt --check` differs on 82 places already at `33756f7cc`: not this change.

## Minor (none blocks)

* **m1 (theory, inherited from `3cf8ed38b`).** `retire_old` asks the old connection's unpaid frames one `RequestFrame` at a time even
  under `--ask fill`, and when it runs at the start of a second change without make-before-break, those asks go on the session that is
  closed a few lines later, and `redial` asks them again on the next one. Harmless for the result (frames are counted once, `again`
  rows aside) but noise in the rows; not reached by any test. Fix it on both branches together, or leave it named.
* **m2.** `retire_old` writes the `close` row also when the old connection was closed by the peer or the library (`Net::Closed`),
  after its `closed` row: the row then means "dropped" rather than "closed once paid", as the README describes it. One clause in the
  README's row table would say it.
* **m3 (not reproduced).** The Result says the test's `closed`-only form flaked 3 in 6; here it passed 6 of 6 on `8cf66ed85`. Taking the
  first of `close` and `closed` is sound either way (M1 and M2 still fail it), so nothing changes.
* **m4 (not checked).** The Result's "the binary needs `libandroid.so` and imports `android_setsocknetwork`" is not in either run's log
  (the workflow has no `readelf` step); not rechecked here.
* Not run by anyone: an emulator or a phone; the OS trigger reaching `still_assigned` (loopback has no netlink).

## For the owner

The fix does what it says. When Wi-Fi appears while the phone is on mobile data, the test tool now opens the new connection first and
lets the old one finish the pictures it had already started, then closes it; before, it closed the old one first. I ran the new test on
the code before the fix and it failed, and on the fixed code and it passed every time. I broke the fix six ways on purpose and the test
caught each one. GitHub builds the phone program the same way each time (same checksum at two commits), so you can tell the program on
the phone is this one. None of this ran on a phone or an emulator yet.
