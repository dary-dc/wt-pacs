# INGEST-DEFECTS-FIX-REVIEW: PR 620, `claude/ingest-defects-fix` at `b5f351dd9`

Blind (this session wrote none of the work). Base: `claude/release-v0` at `aa8e4958e`, the merge base and the base's tip; PR 620 is
draft, mergeable, no conflict. Checked 2026-12-22 by this session, in this cloud container.

## Scope (read)

The diff `aa8e4958e..b5f351dd9` touches 8 files: the three fixes' product files (`ingest/receiver/src/merge.rs`, `study_db.rs`,
`carrier/sender/src/lib.rs`), the three test files (the four tests of `claude/defect-hunt` `718541a71`, unchanged but for `#[ignore]` dropped,
the new names, and I4's added `refused(…, "Number of Frames")`; one new test for Instance Number) and the two docs the brief names
(`docs/adr/pacs-receiver.md` steps 7, 8, Idempotent, §5; `docs/lines/metadata.md`'s defects entry). Nothing else changed.
Each fix is the page's smallest fix (`DEFECT-HUNT/page.md` I4, I2, I1, I3), I4 covering Instance Number as the page asks.

## Claims rerun (measured, this container)

* Tip: `cargo test -p pacs-receiver` 56 passed; `-p sender` 8 + 4 passed; `-p carrier` green; `comment_budget.sh` ok; `cargo fmt --check` clean;
  clippy on both crates: one warning, in `common/frame-envelope`, present on the base too.
* Mutants redone by `mut.py` (here), each fix reverted alone, rows in `mutants.txt`: all five fixes reverted (the base's product code)
  fails all five tests; I4 reverted fails both I4 tests and only them; the Instance Number clause alone reverted fails only its test;
  I2, I1, I3 each reverted fail only their own test. Every failure is an assertion (the other tests compile and pass in the same build).
* `scripts/gate.sh --quick --no-browser` stops at its prerequisites here (no WASM build; not installed by rule), log `gate.log`.
  CI's gate does not run on this branch or on PRs into `claude/release-v0`; it runs on the push of the merge into `claude/release-*`.

## Findings

No blocker.

* **m1 (minor, the simpler and stricter form).** I1's no-op branch builds `change.written` with
  `filter_map(|row| current(..).transpose())`, so a row the resend names that is absent from the study DB is dropped from step 8's
  check and the resend answered `stored`; the base refused it ("is not in the study DB"). For the latest stored revision no path
  removes such a row (a series package that removes instances makes a later revision), so absence means a lost row.
  `.map(|row| current(&tx, row.level, &row.uid)?.context(..))` keeps the check and passes all 56 tests (run here). Not a fix row:
  a hardening to fold into the next change to `record`.

## Verdict

ready to merge: `claude/ingest-defects-fix`, `b5f351dd9` (into `claude/release-v0`; not merged by this row).
Fixtures and limits: the receiver's synthetic packages (bundles of 1 to 3 frames) and the sender's synthetic exam trees; the
io_uring read path, the browser steps and the decoders' rebuild not run here.
