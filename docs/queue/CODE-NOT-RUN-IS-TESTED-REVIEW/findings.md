# CODE-NOT-RUN-IS-TESTED-REVIEW: findings (2026-12-25)

Blind review (this session wrote none of the work) of draft PR 876, `claude/code-not-run-is-tested` at `8fc21da34`,
against the row's brief and plan. §Reviews for code: the claims rerun, the mutants redone, nothing outside the brief
changed, the simpler form looked for; and, by this row's brief, the coverage rerun and three tests mutated.

**Fixtures and limits.** One cloud container, 4 cores, Linux, rustc 1.100.1 with its own `llvm-tools` (LLVM 23.1.5),
node 22.24.0. No browser ran here; PR 858's `page-check.json` was reused, as the row did. The gate stops at its
prerequisites (no WASM client build), as it did for the row: CI did not run.

## What was rerun (measured)

* **Server coverage.** `cargo test -p series-server -p fod -p frame-envelope -p series-bundle`, `-C instrument-coverage`,
  `llvm-cov export -format=lcov` over every test binary and both binaries, cut by the row's own `test-lines.py`.
  Per file it is identical to `server-files-after.tsv` (1 944 of 2 121 run, 177 unrun), but for
  `server/src/bin/series-probe.rs` (64 lines, 9 unrun), which the row's totals leave out (m2). Rows:
  `server-files-rerun.tsv`, `server-unrun-rerun.tsv`.
* **What the new tests add.** The same instrumented build rerun with the five new server tests skipped: exactly
  `read_path.rs:210`, `series_tree.rs:77`, `link.rs:226` and `websocket.rs:311` go unrun again; `series_tree.rs:64`
  stays reached by the added assertion. With the row's `server-unrun-before.tsv` that is its five lines
  (`server-unrun-new-tests-skipped.tsv`).
* **Page.** The gate's 35 node tests under `NODE_V8_COVERAGE` (32 ran green here; `client/contract/run.mjs` and the two
  telemetry runners did not, this container's), then `node-reach.py`: 97 of `page-check.json`'s 198, the same 97
  rows as `page-reached-by-node-tests.tsv`. The 16 reader-met rows owed plus `lose` reached are in
  `page-reached-by-nothing.tsv` as the page says.
* **Mutants** (each alone on `8fc21da34`, the named test run, the file restored; the tree clean after):

| mutant | test | outcome |
| --- | --- | --- |
| C1 `read_path.rs` `settle`: the asked frame's failed read taken as abandoned | `a_failed_read_ahead_fails_its_frame_once` | killed (`read_path.rs:1055`) |
| E1 `websocket.rs` `next_fod`: a ping → `bail!` | `a_websocket_ping_is_passed_over` | killed (`server.rs:1319`) |
| D1 `server.rs` `closed_by_peer`: `stopped \|\| (gone && closed)` → `stopped` | `a_close_mid_write_ends_the_session_cleanly` | killed (`server.rs:952`) |
| P2 `downloader.js` `failQueued`: queued frames not failed | `decodersThatNeverComeUpFailTheStart` | killed ("a frame wanted after it fails as having no decoder") |

  Each where `mutants.log` has it. The three timing-sensitive server tests (close mid-write, failed read ahead, ping)
  ran 10 times each: no failure.
* **Nothing outside the brief.** The diff from `claude/release-v0` is tests (`mod tests` only, through the existing
  `fail_opens`, `fail_blocking_reads`, `force_pool_reads` and the transport fixtures), `docs/what-the-tests-reach*`
  and one line of `docs/lines/release.md`. No product line and no new lever. The simpler form: each test is the
  smallest reach of its line found; none simpler seen.

## Findings

No blocker.

* **m1 (merge).** `claude/release-v0` has moved (PRs 861, 862, 869, 873): the merge conflicts in
  `client/transport/downloader.test.mjs` (the closing summary line only) and `docs/lines/release.md` (its *Last
  verified* line). Resolved in a scratch tree by taking the release's side and adding "decoders never up failing the
  start" to the summary: the downloader test green (no FAIL), 230 server tests green, comment budget ok. The merged
  `docs/lines/release.md` is **12 297 bytes, 9 over the gate's 12 288**: the merger trims it (a line doc's size, a
  minor by the 12-23 rule).
* **m2 (count).** The method names `series-probe` among the objects, but `series-probe.rs` is not in the totals; with
  it, 1 999 of 2 185 lines run. Its 9 unrun lines are an IPv6 bind and a TLS 1.2 verifier: none a reader's.
* **m3 (a recommendation that would not reach its line; theory, by reading).** The page and what-stays §G 46 call
  `read_path.rs:384` "a failed read still owned by the slot it must reuse" and recommend a lab run on a failing device
  (dm-error) for it. But `wait` clears the slot's key on every failed read, the pool's (`read_path.rs` `Err(err) =>
  { slot.key = None; … }`) and the ring's (`slots[s].key = None; slots[s].read = None`): a device error leaves the slot
  *abandoned*, and line 383 drops it. Line 384 returns only when the wait fails with the slot still keyed, that is
  when a slot's `submit_tail` (its own or another's) or `ring.park()` fails during the batch. A dm-error run would make read errors,
  not submit errors, so it would not reach 384. Not run here. §G 46 should say so before the owner decides.
* **m4 (tool).** `node-reach.py` keeps only coverage URLs containing `/wt-pacs/`; from a checkout at another path it
  reports "0 reached" without a warning (seen here; a copy matching this tree's path gave the 97).
* **m5 (placement).** The page is at `docs/what-the-tests-reach.md`, not in a subject's `evidence/` (CLAUDE.md §Docs),
  as its predecessor `docs/what-the-product-runs.md` is.

m1 to m5 are wording, size or a tool's path: for the row that gathers minors, no fix row of their own.

ready to merge: claude/code-not-run-is-tested, 8fc21da34 (the two conflicts as in m1, the line doc trimmed).
