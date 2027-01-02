# LIST-ONLY-NATIVE-PORT-REVIEW: findings

Blind review (queue-measure §Reviews) of LIST-ONLY-NATIVE-PORT: `claude/ordered-list-only`, the port's commits
`b3a7fca227..8e382b232b` over `eb9e5198e4`, PR 1110 (draft, not merged). Read 2027-01-02 12:45–13:20 UTC.

## Verdict: holds

No blocker. The native client and the lab harnesses send only the list; the behaviour matches the page's.

## Checks redone (behaviour only, no timing)

* **Against the page** (`client/transport/downloader.js` `sendList`, `ranges`, `arrived`, `failedOnItsWay`): `fod::want` builds
  the same ranges. It drops a frame listed twice instead of checking direction, and that gives the same ranges (derived: a
  neighbour in the other direction is inside the range, so it is a repeat). `Asking::next` sends the whole list when it
  differs from the last list less what landed or was refused, never because of a landing. `had` follows `hadHere`: a frame
  that landed or was refused goes in, and the first list that names it again takes it out. `had` and `listed` never share
  a frame (derived), so a list that needs a `resend` always differs from the last and is always sent, which WIRE.md §The
  list requires.
* **Scope**: only `client/native`, `common/fod` (one added function and its test), `lab/*` and three docs changed. No harness
  was removed. The `server_ab` fix is outside the list work. It is declared and needed: `scripts/pgo_build.sh` runs it.
* **Tests, this container** (4 cores, debug): `cargo test -p native-client -p fod` passed: 19, 1 ignored; fod 7. The gate's
  lab cargo line passed. `scripts/gate.sh --quick --parts native,lab` printed GATE OK in 229 s (`gate.log`). It skipped the
  native decode and `view::` tests, the painter and the window (no `ingest/tools.sh` build: no meson; no lavapipe, no Xvfb).
  It also skipped the fetch's rate test and the link namespace test.
* **CI at `8e382b232b`**: gate (native), gate (lab), gate (product), deploy, parts and gate-passed all succeeded. The native
  job ended `GATE OK in 215 s, parts native; nothing skipped`, so CI ran the `view::` tests this container cannot.
* **Mutants redone**. `Asking` and its three unit tests were copied verbatim into a scratch crate, because `view` builds only
  with `decode`. 11 of 12 mutants were killed: always send, resend twice, no `had` on landing, no `had` on refusal, every
  landing counted as owed, `listed` not cut on landing, `listed` not cut on refusal, refetch put last, no on-disk filter,
  `listed` never set, the old read set kept. `fod::want`: 4 of 5 killed. The survivor (`<= 1` in place of `== 1`) is
  equivalent: the repeat filter removes a distance of 0 first. The changed `transport.rs` test loses its `resend`
  (`again(frame)` with `resend: []`): killed, with a panic after 10 s.

## Minors (for the gathering row; none is a defect the reader pays for)

* **m1** (pre-existing): the unit tests do not check that a frame held at a decoder is left out of the list. With that
  filter removed, all three tests still pass, and the same holds for the old `Asking` and its tests at `eb9e5198e4`. A
  stale view want that names a frame being decoded would then list it with a `resend`, and it would be sent twice. One
  more assert would cover it in `a_kept_frame_is_read_…`: want `[0, 1]`, frame 0 arrives, the same want again, expect
  `None`.
* **m2**: nothing in plain `cargo test -p native-client` checks that `Session::want` passes `resend` on (mutated to
  `vec![]`: the tests still pass). I could not run the `decode` tests here, so I do not know whether they catch it. The
  `view::` async tests all dial fresh sessions, so theory says they do not.
* **m3**: `server_ab --mode on-demand` now sends the whole list of open asks on every ask, with the new frame in `resend`.
  Its old figures (`docs/rig-limits.md` §re-run cells) came from one `request_frame` per ask and cannot be compared with a
  rerun. The tool's doc line does not say this. In a plan that repeats a frame within `--depth` (`--frames < --depth`), two
  open asks of one frame get one write, and the run would wait forever on the second.
* **m4** (pre-existing pointer, file touched): the module doc of `ask_during_fill.rs` still cites
  `server/src/transport/planner.rs`, which does not exist at `eb9e5198e4` either. Under lists, "the ask replaces the
  fill" is a new list of one frame.
* **m5**: the transport line doc's "Last verified 01-02" dropped the year, where the rest of that line spells it out.

## Not done

* I did not run the `view::`/decode, painter and window steps here. CI ran them green.
* The line doc on `claude/ordered-list-only` is not updated: that branch is not this row's to push.
