# PATCH-APPLY-SILENT-FIX-REVIEW: findings

Blind review of `claude/patch-apply-silent-fix` at `ed3b26244` (PR 790, draft, into `claude/release-v0`), 2026-12-24.
Fixture: one cloud container (Linux, git, cargo; no `wasm-pack`); crates from cargo's cache. Behaviour only, no times.

## Claims rerun (measured)

* `scripts/patch_crate_test.sh` on the branch: `ok: a diff --git patch applies under the work tree's target/`, exit 0.
* Mutant 1, `claude/release-v0`'s `scripts/patch_crate.sh`: `FAIL: a diff --git patch left the source under target/ unpatched`, exit 1.
* Mutant 2, the branch's script with `git init -q "$src"` removed: the same FAIL, exit 1.
* `cargo test -p series-server`: 163 + 7 + 1 + 5 = 176 passed, 4 ignored, as the fix's result says. The build's
  `OUT_DIR` holds `quinn-0.11.11/.git`; `patched/quinn/src/connection.rs` equals the patch applied outside any repository.
* `git init -q` prints nothing; `--copy-src` copies only `src/`'s entries, so the new `.git` never reaches `patched/*/src`.
* Comment budget ok; `docs/lines/release.md` 12 285 bytes (limit 12 288); the branch sits on `claude/release-v0`'s tip, so
  the merged tree is the branch's.

## Scope

Four files: the one line and its one-line comment in `patch_crate.sh`, the new test, its gate step beside `--check`, and the
release line doc (an In-flight entry; two finished entries moved to the `7f68cfe65` pointer). Nothing outside the brief.

## Simpler form

Plan (1), as the brief ranks it first. `GIT_CEILING_DIRECTORIES="$OUT"` on the apply is as short and leaves no `.git`; it is
not simpler to read, so no change is asked (n1).

## Minors (no blocker)

* **m1 (measured): the test's reference is not independent.** `REF` is made by the script under test. Mutant 3, the apply
  loop made a no-op (`: git -C "$src" apply ...`): the test prints `ok` and `quinn --check` prints `applies`, both exit 0.
  So a script that applies nothing passes both. `--check` had this before the fix. A one-line guard closes it: in the test,
  fail if `REF`'s `connection.rs` equals the unpacked crate's. Left for the row that gathers minors.
* **n1:** the alternative above, for the record.

## Verdict

No blocker. Ready to merge: `claude/patch-apply-silent-fix`, `ed3b26244`.
