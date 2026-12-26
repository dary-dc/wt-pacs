# LINKS-PHONE-KIT-FIX-REVIEW: findings

Blind review of `claude/links-phone-kit` `696be90d0..dcec09706` (draft PR 971 into `claude/ring-fewer-notices`, base
`483587898` already in the branch), against LINKS-PHONE-KIT-FIX's brief and plan and B1 of
`docs/queue/LINKS-PHONE-KIT-REVIEW/findings.md`. 2026-12-26, a session that wrote none of it. Nothing pushed to the branch.

## Plan (this review's)

Decided by the brief: B1 closed, the dry run's table, the mutants, nothing else changed. Checked by: the page's diff
read against option (1); Q2's figures re-read from their source; the run's times against the page's commit; `table.py`
rerun on the committed visits and on the run's artifact; every new rule mutated again; the diff's file list; the gate
steps this container runs.

## What was rerun, and holds

* **B1 closed by option (1).** §The S23 sitting at `3625bb87d` (committed 08:39:46 UTC): the server on `bbr-bound` for
  every arm, the old "keeps its default controller (`bbr`)" and the old Q2 struck and kept, each correction dated, a
  visit under another controller not counted, the leader named only if on the bar by the same two halves, decode off
  and on, else the socket kept. The command and the workflow's three invocations carry `CONGESTION=bbr-bound`.
* **Pushed before any run that counts.** No phone run has happened. The kit's run 51923069213 (push, at `f2edd63f3`)
  was created 08:40:00 UTC, after the page's commit; its three jobs `series`, `kit`, `dry-run` succeeded.
* **Q2's figures** match `docs/native/evidence/asked-frame-steps.md` §Results under the bound (run 51896160970):
  `ws` 14.2 against `wt` 14.4 ms decode off, 37.3 against 37.0 on.
* **The controller reaches the server.** `serve "$CONGESTION"` passes `--congestion` to `series-server`, which parses
  `bbr-bound` (`server/src/main.rs:66`); 21 of 21 `visit.json` (warm-up included) record `bbr-bound`, in the committed
  tarball and in the run's artifact `links-phone-kit-dry-run` (id 17903014925), whose visit directories are identical to
  the committed ones.
* **The dry run's table recomputed.** `table.py` over the committed visits, the run's `device-arms.txt` and the run's
  `demo-series` bundle (`dbts_a1.sbnd`, artifact 17903065258) prints `table.md` byte for byte: `ws` 1.008 and 0.995 ×
  `wt`; asked frame 21.375 against 21.725 ms decode off, 47.025 against 48.675 on, both within the bar; "ws stays on
  the bar". *Behaviour only*: one `android-36` x86_64 emulator on one runner, WebView 162, `dbts_a1`, no phone.
* **Tests.** The five `lab/link-total-cost/*_test.py` pass (13 in `table_test.py`). Mutants redone on `table.py`, each
  caught: controller rule off; a miss counted; the 15 minutes off; the heat rule off; the bar read decode off only;
  the leader read decode off; the leader unjudged; the asked-frame half off; the processor half off; the 1 ms slack off;
  "none on the bar keeps the socket" off.
* **Nothing else changed.** Outside the run's rows: `links-phone-kit.yml` (the word in three commands),
  `link-total-cost.md`, `lines/app.md`, `android.sh` (the controller into `visit.json`), `table.py`, `table_test.py`.
* **The simpler form.** `off_bar` replaces the inline loop and serves both the socket and the leaders: no second way.
* **Gate steps this container runs:** comment budget ok; `check_links.py` 5 unresolved, the parent's same 5; every
  line doc within 12 288 B (the branch already holds its base, so the merge is its own tree). `--quick` stops at
  prerequisites (no WASM client). CI's gate did not run (the PR is not into the release).

## Minors (for the gathering row; none blocks)

* **m1, the default.** `android.sh` keeps `CONGESTION=bbr` as its default, so the sitting's command without the word
  counts nothing, and the outcome says "not decided: under two counted rounds for wt, ws, port, journal" without naming
  the controller; the owner would learn it after 25 minutes. A clause in that line naming the visits' controller would do.
* **m2, the record.** `visit.json`'s `congestion` is the script's variable, not the server's own report (its
  `server.out` line is not kept); the same variable starts the server, so it holds by reading.
* **Noted, not this row's:** under `bbr-bound` the Rust-client arms send 1.16–1.21× a byte needed
  (`asked-frame-steps.md` S2 refuted); the bar judges no bytes. It does not change which link this sitting picks.

## Verdict

B1 closed, no blocker. **Ready to merge: `claude/links-phone-kit`, `dcec09706`.**
