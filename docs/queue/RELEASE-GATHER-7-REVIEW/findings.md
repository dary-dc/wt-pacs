# RELEASE-GATHER-7-REVIEW: findings (2026-12-25)

Reviewed blind: `claude/release-gather-7` at `7a6c9b467`, draft PR 854 into `claude/release-v0` (`2b7610d05`). This session wrote none of it.

## Method (each step rerun here)

* **Second parents.** Each merge's second parent set against the commit its own review row named "ready to merge" (status files on `claude/work-ledger`).
* **Merges against git's own merge.** For each merge, `git merge-tree --write-tree <first parent> <second parent>` (git 2.43), then `git diff <that tree> <merge>`. The merge holds nothing but git's own merge, except in the files git reports in conflict.
* **Nothing outside.** Every file the tip changes against the release is in some part's own diff (from its merge base), or in one of the five commits after the merges. Measured: 125 files, none outside.
* **Tests.** Run in this container at the tip: `cargo test -p native-client` (17 passed), `cargo test -p series-server --features lab-frame-cache` (193 passed, 4 ignored), `deploy/entrypoint_test.sh` (ok).
* **CI.** Run 51704977780 (pull_request, `7a6c9b467`) is green on every job: parts, product, lab, native, deploy and gate-passed. Run 51703365772 (before the revert) was red on product and lab, as the gathering row says.

## Parts

| PR | merged at | reviewed (row) | equal | merge against git's merge |
| --- | --- | --- | --- | --- |
| 849 | 850e867ae | 850e867ae (GATE-ON-RELEASE-PRS-REVIEW, done after the gather) | yes | clean |
| 825 | f10a295e8 | f10a295e8 (READERS-DEVICES-REVIEW) | yes | `docs/lines/native.md` only |
| 805 | d82805bef | d82805bef (GATHER-6-LEFT-OUT-REVIEW) | yes | downloader test's summary line (a union), `docs/lines/client.md` |
| 817 | 7145fc00b | 7145fc00b (SERVER-BOUND-ADDRESS-REVIEW) | yes | clean |
| 819 | 24da600da | 24da600da (SERVER-TEST-PORTS-REVIEW) | yes | clean |
| 803 | 5d1453d3a | 5d1453d3a (BBR-START-UNDER-BOUND-FIX-REVIEW) | yes | `docs/lines/transport.md` |
| 765 | 1b3ab9fdc | 1b3ab9fdc (NATIVE-FILL-CLOSE-FIX-2-REVIEW) | yes | clean |
| 737 | 3f37eea9a | 3f37eea9a (FIRST-VISIT-PORT-HINT-BUILD-REVIEW) | yes | the port: the conflicts its message names, plus `deploy/README.md` |
| 756 | df7d1c632 | df7d1c632 (DECISIONS-WITH-A-HOME-FIX-REVIEW) | yes | three line docs |
| 784 | 42aa9472b | 42aa9472b (MAIN-BY-PR-BUILD-REVIEW) | yes | `docs/lines/release.md` |
| 793 | 43ffb8118 | 43ffb8118 (MAIN-BY-PR-CHECKS-FIX-REVIEW) | yes | clean |
| 828 | b8254a602 | b8254a602 (REPORT-APPLE-DEVICES-REVIEW) | yes | `docs/lines/native.md` |
| 830 | 33bb68470 | 33bb68470 (APP-NETWORK-CALLBACK-TIMES-FIX-REVIEW) | yes | `docs/lines/native.md` |
| 835 | 2d71722db | 2d71722db (same) | yes | clean |
| 843 | eb3f4f83a | eb3f4f83a (SAFARI-MIGRATION-OFFICIAL-FIX-REVIEW) | yes | `docs/lines/transport.md` |
| **798** | **59ecae3d8** | **58bc4e0bd** (VISIT-RECORDS-MACOS-BUILD-REVIEW); 59ecae3d8's review, REPORT-ASKS-AGAIN-REVIEW, has not run | **no** | downloader test's summary line, `docs/lines/client.md` |

The left-out parts:

* **786.** The revert is exact: `scripts/stacks_end_to_end.sh` and `docs/FIXTURES.md` at the tip have the same blobs as before the merge and as on the release.
* **The grep 786 adds.** It matches `client ts, nearby:`, a line nothing at the tip prints. `git grep` outside `docs/` finds none.

## Fixes after the merges

* **045ed37c2** (`Drop for Session` calls `connection.close` itself). This is the simplest form: it is one line, and the async `close(self)` stays as #765 made it.
  * Mutant: `Drop` does nothing.
  * Result: `transport::tests::a_dropped_session_closes_its_connection` fails, 16 passed and 1 failed (*measured*).
* **50e3ee42d.** A test-only change. The six visit-report tests use `serving()` and the port read back, as #819 made the other tests do. Nothing else in the change. It passes in the 193 above.
* **737's port.** `hint()` and the awk step are #737's own, less its second transport (`EXACT_WT_URL`, which is gone from the release). Two mutants:
  * the awk prints no hint: 4 checks fail;
  * `HINTS=` is empty: the default and `WT_URL` checks fail.
* **3af04b693, 9da6e2255, 7a6c9b467.** These are docs only.
  * The trim drops #603, #626 and #628 from `docs/lines/transport.md`. They are still open on GitHub, but they were in the row "gathered into draft #679", and #679 is in the release.
  * No other open PR left the line docs: those left out at the tip are the gathered 756 and 849, and the reverted 786.

## Blocker

**B1.** 798 enters at `59ecae3d8`, which no review has passed.

* The last review of PR 798, VISIT-RECORDS-MACOS-BUILD-REVIEW, said ready at `58bc4e0bd`.
* After it, REPORT-ASKS-AGAIN added three commits, and its status file is `blocked`, on CI's gate alone:
  * `560854414`: the release merged in, 11 files differing from git's own merge, among them `server/src/transport/reports.rs`, `client/viewer/telemetry.js`, `viewer.js`, `deploy/nginx/wt-pacs.conf.template` and `server/dev-server.py`;
  * `7b2d5e46a`: the question's new words and key, in `telemetry.js`, `check.mjs` and `index.html`;
  * `59ecae3d8`.
* Its review row, REPORT-ASKS-AGAIN-REVIEW, has no status file.
* The brief's "only CI's gate was owed" is not what the ledger says: the review is owed too. Run 51704977780 now gives the gate, on 798 combined with the other parts.
* Fix: RELEASE-GATHER-7-FIX, below, and its review, appended to the queue.

## Minors (for the gathering row; no fix row)

* **m1.** PR 854's body ends with a "Generated by" footer and names a queue row. `CLAUDE.md` §Agents and §Names keep both out.
* **m2.** The body's 849 row still says "its own review row is not done yet". GATE-ON-RELEASE-PRS-REVIEW has since said ready at `850e867ae`, the commit merged.
* **m3.** `docs/lines/{release,native}.md` say "draft PR" without its number, 854.
