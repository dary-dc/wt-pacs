state: done
started: 2026-12-08 17:26 UTC
heartbeat: 2026-12-08 17:32 UTC
by: NKKnUaZs
outputs: findings here. Read claude/v0-test-gaps at 88ef3e22d (four commits on claude/release-v0 77ee2a51e). Nothing pushed to
the branch: no blocker, so no fix; its line-doc entry for this review is left to RELEASE-V0-GATHER-3, so the commit the gather
merges stays the one read here.

## What was checked (measured, this session, a worktree of 88ef3e22d, 4-core cloud host)

* The diff whole: `server/src/transport/admission.rs` (+12, one test), `origin.rs` (two values added to the refused list),
  `scripts/demo-pair_test.sh` (BIND=127.0.0.2, the bound origin expected), `scripts/pair-check.test.mjs` (+15, the loop run),
  `docs/lines/release.md` (one entry). Tests only, as the brief asks; no product line changed. `scripts/comment_budget.sh` ok.
* `cargo test -p series-server --lib transport::` 109/109; `node scripts/pair-check.test.mjs` ok; `bash scripts/demo-pair_test.sh`
  ok (80 s with its release build).
* Each mutant applied by one literal replacement, its test run, the file restored:

| mutant | result |
| --- | --- |
| admission.rs `if *from_client == 0 {` -> `if false {` | killed by S1's test; **survives the release's own four admission tests** (control, 77ee2a51e's file) |
| origin.rs `contains(['/', '?', '#'])` -> `contains('/')`, `['/', '?']`, `['/', '#']` | three killed by S2's list |
| demo-pair.sh: `"http://${BIND:-127.0.0.1}:8765"` dropped | killed (both servers named); **survives the release's own test** (control) |
| demo-series.sh: only `.sbnd` removed; only `.metadata.json` removed; `read -r why id`; the refusal line not written; one pass then `break`; `>>` -> `>` | six killed by F4's block |
| demo-series.sh: `[[ -n $refused ]] || exit 1` deleted | **survives** (m1) |
| demo-series.sh: `pair-check.mjs "$OUT" | head -1` (one refusal a pass) | survives, equivalent: the loop converges on the same folder (m2) |

Twelve mutants killed, two survive (one guard untested, one equivalent). The author's ten reproduced.
A harness note, not a finding: a file restored by `mv` of a copy keeps an mtime older than the mutant's build, so cargo reuses the
mutant; touch the file after the restore (seen here once, corrected, all four server mutants re-run).

## Findings

No blocker.

* **m1 (nit)** `scripts/demo-series.sh`, the leave-out loop's guard `[[ -n $refused ]] || exit 1` has no test: deleted, every test
  passes. Under that mutant a `pair-check.mjs` that exits non-zero with no output (a crash) makes the loop write blank refusals
  and `rm -f "$OUT/.sbnd"` forever. F4's 10 s timeout would catch it, but no fixture makes `pair-check.mjs` fail without output.
  One case (a metadata file that is not JSON, if `pair-check.mjs` throws on it) would cover it. Not in the row's scope (F4 named
  three mutants); left for a later test row.
* **m2 (nit)** the test passes `ROOT` as `new URL("..", import.meta.url).pathname`, which is percent-encoded when the checkout path
  holds a space or non-ASCII character; `fileURLToPath` is the exact form. The gate's checkouts have neither.
* **For RELEASE-V0-GATHER-3**: merging 88ef3e22d into `claude/release-v0` at 4c45b8e42 conflicts in one file,
  `docs/lines/release.md`, its first line: both sides appended an entry to the same "Last verified" line. Keep both entries.
  Every other file merges cleanly (`git merge-tree --write-tree`).
* Confirmed limits (the author's): F1 binds 127.0.0.2, routed on Linux loopback by default, not on macOS without an alias; F4 finds
  the loop by its text and fails by name if the loop's first line is rewritten.

## Fixtures and limits

Unit tests with their own values; synthetic two-frame SBND bundles for the loop; the smoke cine (`fixtures/us_cine_smoke`, three
frames) for the pair; one Linux cloud host, no browser involved. The full gate was not re-run (the author's `--quick` was green
on 88ef3e22d; this review ran the three affected suites); RELEASE-V0-GATHER-3 runs the whole gate on the merged tree.

## Resume

Done. Nothing owed. RELEASE-V0-GATHER-3 may take claude/v0-test-gaps at 88ef3e22d.

## Result

claude/v0-test-gaps at 88ef3e22d: no blocker. Each of the four tests fails on the mutant it was written for and the release's own
tests do not (two controls run); twelve mutants killed, the author's ten reproduced; two nits (an untested crash guard in the
leave-out loop; a URL path not decoded). One trivial conflict for the gather in `docs/lines/release.md`'s first line.

**For the owner, in plain words.** The four new tests were checked by breaking the code again on purpose: each test now notices the
break it was written for, and the tests that existed before did not. While doing it, one more small gap showed up: if the checker
the demo's builder calls were ever to crash, the builder could loop forever; no test covers that yet. It does not affect the
product, only the demo's build script. Nothing for you to decide; the branch is ready for the release branch's next gather.
