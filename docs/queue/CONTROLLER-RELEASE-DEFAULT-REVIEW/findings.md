# CONTROLLER-RELEASE-DEFAULT-REVIEW: findings (2026-12-26, blind)

Reviewed: PR 959, `claude/controller-release-default` `acfda0d47` against `claude/release-v0` `2c2fc1849` (its merge base and
tip). The reviewer wrote none of the work. Fixture for every run below: a 4-core cloud container, loopback only; behaviour, no time.

## Reran

* `cargo test -p series-server` on `acfda0d47`: lib 194 passed, 4 ignored; bin 5; others green (**measured**).
* Mutant (`#[default]` back on `Bbr`): `tuning::the_default_controller_is_cubic_restart`,
  `tuning::the_initial_window_is_each_controller_s_unless_the_flag_sets_it` and `main::the_default_controller_is_cubic_restart`
  all fail. The PR says "both lib tests"; the bin test fails too.
* `a_stream_ranked_after_its_header_is_queued_is_sent_at_its_rank`, its controller set in turn, interleaved, 3 rounds:
  `cubic-restart` fails 3 of 3 (31, 28, 29 of 48 fill streams had bytes when the ask ended; the bound is < 12);
  `cubic` and `bbr` pass 3 of 3 (**measured**, behaviour).
* The same test under `cubic-restart` with both relay sockets given 4 MiB send and receive buffers (`relay-4mb.patch`, the host's
  `rmem_max` is 4 MiB, default 208 KiB): fails 5 of 5, 30–36 of 48 (**measured**, behaviour).

## Blockers

* **B1. "What gets worse" leaves out what the decision's fix found, and two docs carry the claim it retracted.** The PR started at
  03:44, before CONTROLLER-DECISION-FIX (done 03:46) and its review (03:50). That fix (page, ledger `f3b0c56d9`, line 8) found on
  DEEP18, both arms ranked, `bbr`'s jump 0.27–0.39 and its fill after the jump 0.59–0.67 of `cubic-restart`'s, so the change costs
  ~2.6–3.7× on that jump and ~1.5–1.7× on that fill (D from M, relay); and `bbr` helped in 8 of 12 random-loss readings (LTE, LOSS).
  Its review asked this row to carry the 8 of 12. The fix also set the shipped-arm figure at ×1.06–1.08 (×1.12 is the 6 MiB-window
  arm, not shipped). PR 959's body says ×1.06–1.12 and omits both; `docs/defaults.md:35` says "on every measured cell of the common
  case `cubic-restart` is ahead of `bbr`", which the page now marks *corrected*: "was false there"; `docs/transport/design.md:54`'s
  "Worse:" list omits the same two. Its Evidence cites `4c9b8dd9b`, the page before its fix. *Fix:* the PR's first lines,
  `defaults.md:35` and `design.md:54` carry DEEP18's ×2.6–3.7 jump and ×1.5–1.7 fill, the 8 of 12, ×1.06–1.08; the claim corrected
  in place; the evidence cited at `f3b0c56d9` / `4795028d3`.
* **B2. The release default has no test that a ranked stream is sent at its rank, and the one it had fails under it for a cause
  not shown.** The PR pins the test to `bbr` and says the losses come from "the loopback relay's buffer (derived from the trace)";
  the trace is not pushed. Giving the relay 4 MiB buffers does not make it pass (above), so that cause is not supported; the drops
  may be at either endpoint's socket, or not drops at all (theory). Plain `cubic` passes, so it is the restart after the 300 ms
  silence, which is exactly the "after a blink" case ranked streams exist for. Under the owner's same-day rule a found problem gets
  its action: either the cause is shown and the test runs on the default with only that cause removed, or the ask behind fills
  under `cubic-restart` is a product defect and is said so in "what gets worse". *Fix:* CONTROLLER-RELEASE-DEFAULT-FIX (appended).

## Minors

* **m1.** The PR says the mutant fails "both lib tests"; three tests fail, one of them the bin's.
* **m2.** `server.rs:2401`'s comment is now true without "the default"; fine. The ranked test's new two-line comment carries a
  cause (rationale) the comment rules send to `docs/`; after B2 it is a one-line pointer at most.

## Simpler form

The code change is the smallest: one `#[default]` moved, tests renamed. Nothing outside the brief changed in `server/`. No simpler
form found.

## Verdict

Not ready to merge: B1, B2. Fix rows appended: CONTROLLER-RELEASE-DEFAULT-FIX and CONTROLLER-RELEASE-DEFAULT-FIX-REVIEW.
