# RELEASE-GATHER-15-REVIEW: PR 1060, `claude/release-gather-15` at `954f735cde`

Blind review (this session wrote none of gather 15), 2026-12-27. Verdict: **no blocker; ready to merge: claude/release-gather-15, 954f735cde** (after 999 and 1044, as its body says).

## Checks

1. **Second parents** (git, measured): each of the seven `--no-ff` merges on gather 14 `c955fdc5c` has as its second parent the commit its last review names:
   1051 `e7741e8b71` (OVERTAKEN-FALLBACK-NO-EFFECTS-REVIEW), 1046 `41966600f8` (TEST-GAPS-2-REVIEW), 1049 `562a1f7e45` (VIEWER-PAGE-CACHE-TEST-REVIEW), 1042 `6f9a2ee8ea` (NATIVE-REDIAL-ASKS-OWED-FIX-REVIEW), 1019 `a5ae4a590` (CUBIC-ON-A-DEEP-QUEUE-FIX-REVIEW), 936 `65e9177d2`, 886 `e05a5686f` (the brief's). 7/7.
2. **Conflicts are only those `git merge-tree` gives**: for each merge, `git merge-tree --write-tree` of its two parents, diffed against the merge commit: the files that differ are exactly the conflicted ones, 7/7 (1019: none, and none differs).
   The two commits after the merges touch documents only (3 line docs; `client/README.md` and three docs pages, 8 lines). No conflict marker in `client/`, `server/`, `lab/`.
3. **Code resolutions read.** `downloader.test.mjs`: 86 and 87 test calls, the union of both sides, none missing. `planner.rs`: 22 tests, the union; 1046's boundary test now passes `exact_room = true` to `next(bool, …)` (1026's signature), which is the pre-1026 behaviour (`exact_room ||` short-circuits every gate). `view.rs`: 1042's file exactly, but the doc comment; 11 tests, the union.
4. **Nothing outside the brief**: PRs 959, 1045, 1058, 897, 900, 925 (their heads) are not ancestors of the tip; gather 14 and `claude/release-v0` are.
5. **Mutants, the reviewer's own** (`mutants.sh`, `mutants.log`), on the joined tree, none of them the gatherer's: planner.rs 3/3 killed (names unfiltered without room; a fill bounded by `frames` not `exact_from`; every ask ends the fill — this one kills 1046's re-resolved boundary test, so the `true` keeps it meaningful);
   downloader.js 3/3 killed (dialMs doubled for an overtaken dial; fallback taken for an overtaken dial; `overtake` leaving `dialling`); view.rs 1 of 2 killed (the view's change not copied into the owed want). **V1 survived: m1 below.**
6. **The gatherer's 15 mutants rerun** (`gatherer-rerun.log`): 15/15 killed, as its Result says.
7. **Tests** (measured, this container): `series-server` `transport::planner` 22/22; `native-client --features decode` `view::` 11/11 (decoders built by `ingest/tools.sh` into a scratch directory, meson from a scratch venv; nothing of the gate changed); `downloader.test.mjs` green.
   `scripts/gate.sh --quick --brief` stops at its prerequisites here (no WASM build; `gate.log`), as it did for the gatherer. CI's gate on `954f735cde`: run 52061619036, `pull_request`, success: gate product, lab, native; deploy; parts; gate-passed (read by its jobs).

## Minors (none blocks)

* **m1 (a test gap of PR 1042, not of the join):** in `client/native/src/view.rs` `sessions`, `if let (Some(owed), false) = (&owed, d.refetch)` made `(Some(owed), _)` — a refetched frame (its cache copy failed its check) dropped from what a redial asks — passes all 11 `view::` tests. Theory: a redial right after such a refetch would not ask that frame again. The file is 1042's own but the doc comment, so the gap is the same on `6f9a2ee8ea`. Action: one test, gathered with the minors (§Rules of this file), no fix row of its own.
* m2: the merged design row in `docs/native/design.md` and the PR body say the same; nothing to do.

## Fixtures and limits

Loopback server tests, Node stand-ins, the native crate's synthetic 4-frame series decoded by the pinned decoders; one cloud container. Behaviour only, no time; nothing on a phone or the lab host.
