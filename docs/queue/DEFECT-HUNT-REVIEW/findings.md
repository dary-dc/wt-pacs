# DEFECT-HUNT-REVIEW: the eleven defects rerun, their fixes redone

Blind review, 2026-12-22, of `claude/defect-hunt` `928f7183e` (PR 605) and `docs/queue/DEFECT-HUNT/page.md`, against the
row's brief and §Reviews of `docs/queue-measure-2026-12-22.md`. This session wrote none of the work.

## What was checked, and how

* **Scope.** `git diff aa8e4958e 928f7183e` touches eight files: six test files or `mod tests` blocks (hunks at
  `read_path.rs:989`, `loss_bound.rs:261`, both after `mod tests {`), and `docs/lines/metadata.md`. No product line changed. `aa8e4958e` is
  `claude/release-v0`'s tip today.
* **The claims rerun** (measured, this container, `928f7183e`): `cargo test -p series-server|pacs-receiver|sender defect -- --ignored`
  and `DEFECTS=1 node` on `client/transport/downloader.test.mjs` and `client/view/controller.test.mjs`. All eleven fail, each with
  the message the page quotes (S1 `attempt to multiply with overflow` at `loss_bound.rs:81`; S2, S3 `frame 3 failed for frame 2's
  read`; I1 `Refused(… exam … reads back as e4bd… not c3fb…)`; I2 `Refused` expected; I4 `left: 2, right: 3`; I3 `Ok(Some(1)):
  recorded revisions [1]`; C1 `on disk false`; C2 `"lost":false`; C3 `painted: htj2k-level`; C4 `4 !== 1`). Without `DEFECTS`
  both client files pass; without `--ignored` the Rust suites pass.
* **The mutants redone**: each smallest fix written here from the page's words, not copied from the hunt; with all applied,
  `series-server` 170/170, `pacs-receiver` 55/55, `sender` 8 + 4, `controller` 79/79, `downloader` exit 0, every
  `client/view` and `client/transport` test file green; reverted. Fixtures as the page names them (synthetic bundles of 1 to 5
  frames, stand-in transport and decoders); the io_uring path not built or run here either.
* **Each defect read against the product.** All eleven are real as described. Severity: I4 and I2 must-fix agreed (I2 is
  reachable without a malformed sender, on reading: a bundle's missing `codec` is read as HTJ2K (`ingest/receiver/src/lib.rs:474`,
  `tools/pack-series/src/main.rs:31`), so an HTJ2K addition to an AV1 series may carry no `codec` key at all); I1, I3, C2, C3 should-fix agreed; I3's refusal confirmed at `ingest/receiver/src/package.rs:417`.

## Findings

* **M1 (the fix's brief, S3).** The page's smallest fix, "ignore the wait's error" in the recycle loop, is unsafe on the ring path:
  `wait` returns early on `ring.park().await?` with the slot's read still `Some(Ring)`, and `begin` would then `fit` and read into a
  buffer the kernel may still write (`read_path.rs` `Slot::submit_tail`'s `SAFETY`). It would also swallow another slot's
  `submit_tail` error. The safe form, redone here: on the wait's error, go on only when `self.slots[w].read.is_none()`, else return it.
* **m1 (C3).** Dropping the level picture and withholding slice `k % n` is not enough for the test: the `withheld` event lacks
  `exact: false` until `#failedChecks` also holds `k % n`. Fix: add `k % n` to `#failedChecks` (`store.drop`, `store.withhold`, as the page says).
* **m2 (C2).** `fail(index, reason, true)` passes; the form that matches the command path (`:938`) is `err instanceof DialError`.
  `live()` throws only `DialError` past `await resuming`, so the two differ only if `resuming` rejects (theory, not tested).
* **n1.** Suspicion "`check_frames` never checks one digest per frame" holds on reading `lib.rs:462-485` (no length check);
  not tested here, so it stays a suspicion.

No blocker in the hunt's own work: nothing outside its brief changed, every claim reran, every mutant was redone.

## Fix rows appended

`INGEST-DEFECTS-FIX` (I4, I2, I1, I3) and `CLIENT-DEFECTS-FIX` (C2, C3) with their reviews, in `docs/queue-measure-2026-12-22.md`.
Left as the page ranks them, not given a row: S1 (a lab arm), S2, S3 (with M1's form when taken), C1, C4.

## For the owner, in plain words

The bug hunt's eleven bugs are real: each of its tests fails today the way it says, and each small fix the hunt proposed was
written again here and made its test pass without breaking anything else. One proposed fix, for a rare server read error, would
be unsafe on the fast-disk path as worded; a safer form is written down. Two fix rows are added: one for the four ingest bugs
(two of which can silently put wrong or missing frames in what the viewer serves) and one for two viewer bugs. Nothing is merged; no
decision is asked.
