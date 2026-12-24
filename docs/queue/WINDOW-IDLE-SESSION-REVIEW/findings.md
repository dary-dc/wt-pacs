# WINDOW-IDLE-SESSION-REVIEW: findings (2026-12-24, blind)

Reviewed: `claude/window-idle-session` `8ee5938d6` (draft PR 815 into `claude/release-v0`), against WINDOW-IDLE-SESSION's
brief in `docs/queue-measure-2026-12-22.md` and §Reviews. Its base is `claude/idle-session-redial` `04ade207c` (PR 814,
reviewed ready to merge); the diff read is the four commits on top of it.

## Verdict

No blocker. **Ready to merge: `claude/window-idle-session`, `8ee5938d6`** (it carries PR 814's `04ade207c`).

## What was checked, and how

* **Scope.** Six files: `view.rs` (`redialling`, `download` borrows `done`, `sessions` and one test adapted to that),
  `window.rs` (one call), a branch-only workflow (`push` to its own branch, `contents: read`, actions pinned as `gate.yml`;
  the same pattern as the branch workflows already in `claude/release-v0`), and three docs. Nothing outside the brief.
* **The claim rerun** (behaviour, this cloud container, loopback, 4 cores, the crate's `--features decode`, the in-process
  server with `--max-idle-timeout-ms 300`, a 4-frame synthetic AV1 series; no time quoted): `cargo test -p native-client
  --features decode -- decode:: view::` passes, 14 of 14, the new test among them. CI run 51538063968 on `f37ce6283`
  (the one-session path) is red, run 51539102795 on `6fa29e7f2` green: both read by `gh api`.
* **Mutants redone** on the fix, the new test alone:
  * one session (the redial's error returned): **killed**, the test panics at its "ended while idle" assert;
  * no wait for a non-empty want (dial again at once after each end): **survives**, see m1;
  * the `jobs.is_closed()` arm removed: **survives**, see m2.
* **Simpler form.** Option (a), `sessions` reused, needs the cache, the depth and the bounded read as parameters at its
  callers and retries a failed dial; the worker's reason holds by reading. `redialling` is 20 lines; no smaller loop found.
  The `&mut done` change is what lets one done channel outlive a session without `sessions`' relay task.
* **Gate parts run here** on a scratch merge onto `claude/release-v0` (`038bcce4f`, no conflict): comment budget ok; every
  line doc within 12 288 bytes (`native.md` 11 237); clippy on `--features window` adds no warning (the five it prints
  predate the branch). The gate's product part is not run here (no wasm-pack); `ingest/tools.sh` was built here with
  `meson` from pip, outside the gate.
* **Docs.** The evidence section, `design.md`'s rule and `lines/native.md` say what the code does. The `ui` paint thread
  (the default) fills the series once and closes its session, so the idle case does not reach it, as the section says.

## Minors (no fix row: none is a defect; the action is said for each)

* **m1. "An idle viewer holds no session" is untested for the window.** The no-wait mutant passes: an idle window would
  then dial once per idle timeout (about 30 s) for as long as it is open. The code is right by reading (one `wait_for`,
  the same form as `sessions`', whose test pins it through its events). `design.md`'s rule now names `redialling`; a
  later row that touches `redialling` should give it a way to count dials in the test. Nothing to do now.
* **m2. The `jobs.is_closed()` arm is untested.** By reading it matters: if every decoder ends while the view lives,
  `download` fails at once on each session and, without the arm, `redialling` would dial in a tight loop. Same action as m1.
* **m3 (theory).** `redialling` has no pause between a session that ends with the want not empty and the next dial;
  `sessions` sleeps `RETRY`. A server that accepts and at once closes would be dialled back to back. Not seen; the
  native path is paused (`docs/lines/native.md`).
* **n1.** A failed redial ends the window, as a failed first dial did before; the evidence says so. A reader on a
  network that is down when they next scroll loses the window, not only the frame.

## For the owner

The desktop viewer used to close by itself about 30 seconds after the reader stopped scrolling; with this change it
reconnects when the reader next asks for an image, and I reproduced that here. It is ready to merge. Two of its safety
lines are not covered by a test, and if the network is down at the moment the reader comes back, the window still closes.
