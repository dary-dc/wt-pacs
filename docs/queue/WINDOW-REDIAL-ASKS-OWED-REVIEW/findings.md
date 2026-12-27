# WINDOW-REDIAL-ASKS-OWED-REVIEW: findings (2026-12-27)

Reviewed blind: PR 1058, `claude/window-redial-owed` at `eae7c188ff`, against its parent `6f9a2ee8ea` and the brief.
Fixture: one cloud container, loopback, `view.rs`'s `series(4)`, the server's idle timeout 300 ms; decoders built from
`ingest/tools.sh` in scratch. Behaviour only; nothing here is a phone's or a time.

## Reruns (*measured*)

* Fix: `cargo test -p native-client --features decode -- view::` 12/12, three runs.
* Parent with the new test transplanted: `the_windows_redial_asks_none_of_the_frames_delivered` fails 3/3,
  "a frame delivered came again" (left `Some(0)`); `sessions`' `a_redial_asks_none_of_the_frames_delivered` passes.
* Mutant, `owed` keeps every frame (no `retain`): both redial tests fail, 2/2 runs.
* Mutant, a `Done.refetch` frame dropped from the owed want too: **all 12 pass**, 2/2 runs (m1).
* Scratch test (not committed, `refetch-owed-test.diff` here): want `[0, 1]`, frame 1 done, frame 0 done with `refetch`;
  frame 0 is asked again, then again on the next session after the idle timeout, and not after it is done. Fix 3/3
  pass (13/13 with it); the refetch mutant fails 2/2 ("the refetch was not asked").
* Count recomputed from `idle-session-redial/window-redial-asks-owed.txt`: 33 614 / 4 802 = 7.00× (14 deliveries),
  4 802 / 4 802 = 1.00× (2), order a b b a b a a b as pre-registered; protocol commit `5293c7c49d` (04:33) before the
  rows' commit `eae7c188ff` (04:37).
* Gate `--quick --parts lab,native` green on `eae7c188ff` (log here); line docs within 12 288 bytes; comment budget ok.
  `claude/release-v0` is an ancestor of the fix, so the merged tree is the fix's. The product part and CI did not run.

## Read

* The diff moves `sessions`' owed bookkeeping into `view::owed` unchanged in logic; `redialling` now relays each `Done`
  to the running session's downloader as `sessions` does. `download`, `Asking`, `window.rs` and the views unchanged;
  nothing outside the brief changed. No simpler form found: one function used twice is the brief's form.
* A `Done` that arrives between sessions now reaches no downloader (before, it waited in `done` for the next one); the
  owed want still takes it, so nothing is asked again; the same as `sessions` since PR 1042.
* `docs/native/design.md`'s line ("asks only that ... both from one `owed`") is true of both functions as read and run.

## Minors (none blocks)

* **m1** No committed test pins that a refetched frame stays owed across a redial; the mutant survives the suite (the
  same gap in `sessions` since PR 1042). The behaviour is right; `refetch-owed-test.diff` is a test that kills it.
* **m2** The protocol's heading in `docs/queue/WINDOW-REDIAL-ASKS-OWED.md` says "pre-registered 04:40 UTC"; its commit is
  04:33. The commit order holds; the stamp is wrong.
* **m3** The new test's middle assertion ("the next session asked a frame delivered") passes on the parent, whose new
  session happens to ask frame 1 first; the parent is caught at the next line. The test's claim holds as a whole.

Ready to merge: `claude/window-redial-owed`, `eae7c188ff` (it carries PR 1042's `claude/native-redial-owed` at `6f9a2ee8ea`).
