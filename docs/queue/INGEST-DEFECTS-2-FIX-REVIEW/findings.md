# INGEST-DEFECTS-2-FIX-REVIEW: findings (2026-12-26)

Blind review of `claude/ingest-defects-2-fix` at `ae7a0090e` (PR 1030, from `98d3f47c7`), against its brief and
`docs/queue/DEFECT-HUNT-SERVER-2/page.md` I5, I6, I7, I8, D1 and `DEFECT-HUNT-SERVER-2-REVIEW/findings.md` F3. The
reviewer wrote none of the work.

## Claims rerun (measured, this container)

* `cargo test -p pacs-receiver`: 58 passed, 0 ignored, on the branch and on a scratch merge onto
  `claude/release-gather-13` `f85ee6319` (merge clean, `03498e8d0`, not pushed).
* `deploy/visit_devices_test.py`: 5 tests OK; no `DEFECTS` skip left anywhere in the tree.
* The five moved receiver tests are the hunt's `defects.rs` tests line for line, less their `#[ignore]`; one new test
  (`a_read_back_refusal_whose_undo_fails_names_its_cause`) covers I8 on the read-back path.

## Mutants redone (each fix reverted alone, its test run, the source restored)

| mutant | test | result |
| --- | --- | --- |
| I5: the `digests` count check skipped | `a_bundle_with_a_frame_digest_missing_is_refused` | fails |
| I7: `root/.lock` created, not locked | `a_second_receiver_on_one_root_is_refused` | fails |
| I6: `pending` back to name order | `revisions_waiting_together_are_taken_in_revision_order` | fails |
| I8 store path: `self.unplace(&placed)?; return Err(e)` | `a_refusal_whose_undo_fails_names_its_cause` | fails |
| I8 read-back path: `self.unplace(&placed)?; return Err(e)` | `a_read_back_refusal_whose_undo_fails_names_its_cause` | fails |
| `undone` returns the undo's error | both I8 tests | both fail |
| I8 read-back, `study_db::restore(..)?` back (cause lost when the restore fails) | suite | **passes** (m2) |
| D1: no type check raises | `test_a_report_whose_fields_are_of_another_type_is_counted_unread` | fails |
| F3: `device.system` check dropped | same | fails |
| F3: `isinstance(device, dict)` dropped | same | **passes** (m1) |

## Read

* Nothing else in the receiver changed: `lib.rs`'s diff is the four fixes, `lock_alone` and `undone`; the tests moved
  from `test/defects.rs` to `test/receive.rs`. No reader of the root lists it, so `root/.lock` is served by nothing
  (`server/src` has no `read_dir` outside a test).
* I6's key is `(unreadable, (unit, revision) from the name, name)`; a name that does not parse sorts first and is
  quarantined as before. Revision is a `u32` (`package.rs:24`).
* The carrier README's new sentence matches `carrier/src/handoff.rs:64-81` (`committed`, `refused retry|final`) and
  `ingest/receiver/src/lib.rs:29-31` (`stored`, `refused`, `quarantined` under `incoming/status/`).
* Simpler form looked for: none found; the read-back path writes the "undo failed too" context twice (once for the
  restore, once in `undone`), which is two lines, not a reason to change.

## Findings

No blocker.

**m1, minor (a test gap).** No odd line in D1's test has a `device` that is not an object. With
`isinstance(device, dict)` dropped, a report whose `device` is `"ios"` raises `AttributeError`, which the `try` does not
catch, and the count stops again; the check is right (read and run: `"ios"`, `[1]`, `5` each count as one unread line).
One more entry in the test's `odd` list closes it.

**m2, minor (a test gap).** On the read-back path, a failed `study_db::restore` keeps the cause (read), but no test
makes the restore fail, so the old `?` form passes the suite. As before the fix, that branch returns without
`unplace`, leaving the new bundle beside the rows the restore could not undo: not changed here, not tested.

**m3, minor (a doc wording, outside the brief).** `carrier/src/handoff.rs:2-3` still says "the receiver writes
`status/`"; the README now says the two are not wired. For the gathering row.

## Gate

`scripts/gate.sh --brief` stops at its prerequisites in this container (`client/transport/wasm/pkg/transport_wasm_bg.wasm`
missing; no wasm target installed): `gate.log` here. Run by hand on the scratch merge: `scripts/comment_budget.sh` ok,
every line doc within 12 288 bytes, `cargo fmt --check` in `ingest/receiver` clean, the receiver suite and
`visit_devices_test.py` as above. CI did not run.

Fixtures and limits: unit tests on a tmpfs-backed container; no time or memory measured; no browser, phone or lab host.

ready to merge: claude/ingest-defects-2-fix, ae7a0090e

## For the owner, in plain words

The five fixes do what the hunt asked: each of its tests now passes, and each fails again when its fix is taken out.
Nothing else in the receiver moved. Two small checks are not yet proved by a test (a device field of the wrong kind in
the visit counter, and a database undo that fails during the read-back); both are right as written. The full gate
could not run in this container, so CI's run on the PR is still owed.
