# RUST-CLIENT-UNDER-CUBIC-REVIEW: findings (2026-12-26)

Blind review of `claude/rust-client-under-cubic` fc11fee61 (draft PR 982, into `claude/rust-client-drain`), page
`docs/native/evidence/asked-frame-under-cubic.md`. The reviewer wrote none of the work.

## Checked

* **Pre-registered.** The page, C1 to C5 and the decision rule are in 0a0e873df (committed 09:57:39 UTC); run
  51931368091 is that commit's push run, created 09:57:43 UTC. `git diff 0a0e873df fc11fee61` on the page removes no
  line: results and verdict were appended, nothing pre-registered was edited.
* **The rows are the run's.** All 30 visits' files in the committed `visits.tar.gz`, `runner.txt`, `device-arms.txt`,
  `webview.txt` are byte-identical to the run's artifact `rust-client-under-cubic-android`.
* **Each visit's controller.** Every `server.out` names `transport=congestion=<arm>` as its folder does (30 of 30); each
  `visit.json`'s `order` is the page's table, which `android.sh`'s `order` recomputes from seed 20261225 + 100 + round;
  the visits' `startedAt` run in that order, so the arms were interleaved as stated.
* **Numbers recomputed.** `losses.py` over the extracted visits reproduces `cc-losses.jsonl` and its verdict byte for
  byte. From the rows, independently: every cell of the page's table (wait as the median of visit medians, its range,
  visits in steps, asks in a step, lost packets, sent a byte needed, fill as the median of each visit's fill time over
  its bytes) and the by-round waits match; 600 asks, 0 failed. C1 0.362, C2 0 visits and 27 against 26, C3 5 of 5,
  C4 1.191, C5 0.903: all hold; the decision rule (0 ≤ 0 visits, 13.4 ≤ 1.25 × 16.5) gives yes.
* **Scope.** No file under `server/`, no default (`CONGESTION` stays `bbr` in `android.sh`), PR 959 and
  `link-total-cost.md` untouched; the design line and the verdict claim one emulator; the Wi-Fi remark is labelled theory.
  The workflow is new, push to its own branch only, `contents: read`, actions pinned by commit, no secret; no existing
  workflow changed.
* **Any arm below its best.** The losing arm `bbr` runs as the server's default with its banner; `bbr-bound` decode
  on leads `cubic-restart`, reported as such. The change to `android.sh` is one variable: nothing simpler.
* **Merged onto `claude/rust-client-drain`** in a scratch tree, no conflict: comment budget ok; links 6 unresolved,
  the same 6 as the base, none from this PR; `read`, `wakes`, `losses` tests OK; line docs within 12 288 bytes.
  `scripts/gate.sh --quick` stops at its prerequisites here (no WASM client build; not installed by rule). CI's gate did not run.

## Minors (none blocks; lab tooling and docs, for the gathering row)

* **m1.** With `ROUNDS=0`, `android.sh` leaves `OUT/path.jsonl.gz` holding `cat`'s error, and `losses.py OUT/congestion`
  then fails (`JSONDecodeError`: `server_rows` reads the parent's file before it looks at the visits' own; reproduced on
  the artifact). The page names the workaround and no number moves. Simplest fix: `losses.py` reads the parent's file
  only when a visit has none of its own (or `android.sh` writes it only when non-empty).
* **m2.** The verdict JSON committed beside the page names `wait_ms_median` for the median over all asks (`cubic-restart`
  14.7, `bbr` decode on 48.5), the page's table the median of visit medians (13.4, 51.3). The page states its own
  definition; a reader of the JSON alone could quote the other.
* **m3.** `docs/lines/native.md` is 12 272 bytes after the merge, 16 under the limit: its next edit must trim it first.
  This review adds nothing to it for that reason.

ready to merge: claude/rust-client-under-cubic, fc11fee61
