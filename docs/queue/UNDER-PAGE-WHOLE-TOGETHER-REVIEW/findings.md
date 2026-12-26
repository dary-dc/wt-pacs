# UNDER-PAGE-WHOLE-TOGETHER-REVIEW: findings (2026-12-26)

Blind: this session wrote none of PR 996. Reviewed `claude/under-page-whole-together` at `ab233ea20` against its brief and §Reviews.

## Checks (each rerun here)

1. **Merges at the reviewed commits** (*read*): `04b30ed62` merges 981 at `797112c8f`, `9d173a9ef` 953 at `4c51f7292`,
   `bbe93878c` 956 at `23b6ad798`, each the commit its last review called ready; the base `e94159f0c` is
   `claude/under-page-whole-fix-2`'s tip today (an ancestor of the tip: the merge onto the target is the tip itself).
2. **Each side's fix after the conflicts** (*read, scripted*): every code line each PR added is at the tip, but for
   lines explained: 953 supersedes 981 in `whole.sh` and `verdict.py`; 956's restart set moves the visits set into an
   `else` branch (re-indented, both sides' visits kept); `verdict.py`'s mutant list holds `dial-awaited` and `unkeyed-*`;
   the minors commit `0d756a8e2` (dial-failed block, missing exact dial failure as NOT RUN, the keep-alive comment).
   `server/`, `drive.js`, both patches and the root `Cargo.lock` equal their side's file byte for byte.
3. **Prediction before the run** (*read*): the protocol and prediction are in `0d756a8e2` (committed 13:31:09 UTC),
   the commit CI 51954748487 built (created 13:31:13 UTC); it is the branch's only workflow run. One push carried both,
   as the page says; the rule (pushed before the first counted run) holds.
4. **Rows** (*recomputed*): both artifacts (visits 17916641681, restart 17915422756) equal the committed files byte for
   byte; `verdict.py` at the tip rerun on them gives the committed `verdict.json` exactly and the page's verdicts.
5. **Mutants redone**: the keep-alive's (line 74 of `client/native/src/transport.rs` commented out),
   `a_quiet_session_is_reset_by_a_server_restarted_after_a_gap`, `--release`, interleaved, this container, Linux
   loopback: fix passes 3 of 3, mutant fails 3 of 3. The missing-dial mutant on the *joined* run's rows (every
   `exact dial failed` note removed from `dial-awaited`): NOT RUN 3 of 3, not a kill. Emulator mutants (`opaque`,
   `drop`, `dial-awaited`, `unkeyed-killed`, `dead-ask`, `unwired`) read from the recomputed verdicts: as the page.
   `client/native` `cargo test --release`: 18 passed, 1 ignored.
6. **Gate**: `--quick` stops at its prerequisites (no WASM client in this container), as the row found; log
   `gate.log` here. Comment budget passes; `docs/lines/native.md` 12 285 bytes, within 12 288. CI's gate did not run.

## Minors (none blocks)

* **m1** (wording, the page's results table, `ended` row): "every close heard 21–130 ms after the end" is 22–138 ms
  in the rows (130, 22, 138 ms); "fill whole 1.9–2.1 s after the end" is 1.88–2.04 s.
* **m2** (commit message): `0d756a8e2` adds `"ring"` to `series-server` in `lab/Cargo.lock` (956's `server/Cargo.toml`
  needs it; 956's lab lock lacked it) without naming it among its minors.

## Verdict

No blocker. Ready to merge: `claude/under-page-whole-together`, `ab233ea20` (PR 996, into `claude/under-page-whole-fix-2`).
Not shown here: iOS, a phone, the emulator runs again (read from CI's rows, not rerun).
