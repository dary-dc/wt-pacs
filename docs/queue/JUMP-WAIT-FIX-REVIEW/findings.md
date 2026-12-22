# JUMP-WAIT-FIX-REVIEW: findings on PR 632 (`claude/jump-wait` at `d5f18195a`, into `claude/htj2k-transports`)

Blind: this session wrote none of the work (JUMP-WAIT and JUMP-WAIT-FIX's `by:` is another session). Read against the
brief (`docs/queue-measure-2026-12-22.md` §JUMP-WAIT-FIX and its review's), the findings it fixes
(`docs/queue/JUMP-WAIT-REVIEW/findings.md`), the file's rules and §Reviews. Diff read: `0e5fd1813..d5f18195a`, 7 commits.

## What holds (checked)

* **B2: the page before the rows.** `d060f42f0` (the page amended, §4 *The scroll, decided*) is the parent of `5bffbbe85`
  (the plan); both reached the remote in one push, and the only run after it, 51110716553, was created at 16:32:36 UTC on
  `5bffbbe85`. No other run on the branch since the first counted one. Every one of the 320 rows carries `page: d060f42f0`.
* **The rows are what the page says.** Four files × 80 visits: kind `scroll` only; arms `WT0`, `WT0'`, `WT1`, `WT`, 20 each;
  20 rounds a job; the four round orders form a Williams square for four arms (each ordered pair once), repeated five times;
  0 VOID, 0 crash, 0 TIMEOUT. The arms' clients: `WT0` `3f1c108eb`, `WT1` `4bb4789f9`, `WT` `d6959ad1c` (the same client as
  the first run's `WT`: no `client/` difference to `e1b08c51a`); the tip's client is `WT1`'s plus two test files.
* **The verdict recomputes.** `jump_wait_summary.py` on the four scroll files gives `summary.md` (the forms in file
  order) and the four `aa/*.json` byte-identical; `aa_rule.py --confirm --bar 0.05`: `tie` for `WT1` and `WT` on both
  forms (n 20; sd 0.035 / 0.027; mdl 4.4 / 3.3 %). The changed script still gives the first run's `summary.md` and its 20
  `aa/*.json` unchanged. The §6 table, T3 and the PR body match the rows.
* **B1.** The scroll's words follow the verdict in the page (§6 rule paragraph, plain words), T3 and the line doc; §4's
  `c150` run 2 S cell is stated as refuted. No "unchanged" claim about the scroll is left.
* **m1–m3, mutants redone here, killed:** `|| waitedOn(i)` dropped (the new downloader test fails); the WebSocket's stream
  registered stoppable (`transport-ws: nothing on the one stream is stopped` fails); `release()` after each envelope
  removed (`transport-ts: frames delivered on a shared stream are not stopped` fails). m3's proxy is named in §6.
* **Nothing else changed:** the workflow's extra step (arm `WT`'s client), `jump-wait.json`, the summary's arms-present
  change and the README line serve the rerun only. Downloader test ok; contract `transport-ts` 91/91, `transport-ws`
  74/74 (6 not applicable); type-check ok; comment budget ok; `check_links.py` the base's same 3; a fresh
  `client/transport/ts/build.sh` leaves the tree clean. `scripts/gate.sh` cannot run here (no wasm-pack, no WASM pkg); the
  contract ran per client with the built runner's WASM check bypassed in this work tree only. No CI check on `d5f18195a`.

## Blockers

None.

## Minor

**m1 · `WT1`'s 0.28 s at `c40` is a reproduced cost, called noise and left "not explained".** In all four `c40` runs
(the first run's two and the rerun's two) `WT1` ends the scroll 0.28–0.29 s after `WT0` (×1.018–1.022); the A/A is
3 / −7 ms, `WT` 21 / 36 ms. `WT1`'s fastest `c40` visit (15.15 s) is slower than `WT0`'s median (14.89 s). It passes the
pre-registered rule (inside the 5 % bar), so P stands and nothing blocks. But the owner's words say "no cost beyond the
noise to … a scroll", which reads as random, and the candidate the owner is offered instead (`WT`) does not pay it: that
bears on the owner's one choice. By this file's first rule a found cost gets an action: **JUMP-WAIT-SCROLL-COST** and its
review, appended.

ready to merge: `claude/jump-wait`, `d5f18195a`
