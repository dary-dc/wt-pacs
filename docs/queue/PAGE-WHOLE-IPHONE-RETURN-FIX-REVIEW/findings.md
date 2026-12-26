# PAGE-WHOLE-IPHONE-RETURN-FIX-REVIEW: findings (2026-12-26)

Blind review (this session wrote none of the work) of `claude/page-whole-iphone` at `956fa267d`, draft PR 974 into
`claude/page-whole-android`: the merge `ecd9ff8bb`, the pre-registration `523c4c5f8`, the workflow's `[return]` run
`918cf6a20`, the rows `83cdb1cb3`, the results `956fa267d`.

**No blocker. Ready to merge: claude/page-whole-iphone, 956fa267d.** Not merged (the row says not merged).

## Checked

* **The page before the run.** `523c4c5f8` (09:04:36 UTC) is an ancestor of `918cf6a20`, the head of counted run
  51925707577 (created 09:04:58 UTC, push, conclusion success). The run's two other full runs are cancelled, not counted.
* **The rows are what the page says.** The six `rows.jsonl` committed under `lab/page-whole/rows/ios-return-51925707577`
  are byte-equal to the run's artifact `page-whole-iphone` (the same six, plus `device.txt` and six empty `server.log`).
  The relay's log is inside each row (`relay_log`), so the log order is recomputable from the repository.
* **Recomputed (*derived*, from the rows).** The order run, from the visits' own clocks: fix, parent; parent, fix;
  parent, fix; equal to `random.Random(20261227 + round).sample(['parent','fix'], 2)` for rounds 1 to 3. The return ask's
  `ms`: fix 515, 520, 630 (median 520), parent 633, 789, 436 (median 633); scrolls before 102 to 467. F1: in all three
  fix rounds `session 1 ended: connection lost: timed out` precedes the return's `request_frame` 27 (the page's slice
  28), and that ask goes once, on session 4; the loss 30.7 s after `background` in round 1, 0.78 and 0.35 s before
  `active` in rounds 2 and 3. Parent rounds 1 and 2: the ask on session 1, the loss 8 and 13 ms after, session 4 0.19 and
  0.22 s later, the ask again; round 3: no loss, the ask answered on session 1 79.3 s after that session's last frame.
  F2's refutation rule (fix median above the parent's by more than its spread) is not met. All as the page says,
  but m1.
* **The parent arm is the parent, and the mutant is redone.** The workflow's `sed` deletes the one line
  `lost = connection.closed() => ...`, leaving a one-arm `select!` on the page's messages: the same behaviour as
  `0609db250`'s loop (*read*, `git diff 0609db250 ecd9ff8bb -- lab/loopback-relay/src/lib.rs`). Rerun here (one Linux
  cloud container, loopback, iptables; behaviour only): `relay_checks.sh` on the tip 10 of 10; with the same `sed`
  applied, `lost-ends-the-session` fails alone, 9 of 10. `cargo test -p loopback-relay` 1 passed. No arm is below its
  best: both are built from one tree in one step, the one line apart.
* **Nothing outside the brief changed.** The row's own commits touch only `page-whole-iphone.yml` (the `[return]`
  path, gated off the full run), the iOS evidence page, its rows and `docs/lines/app.md`. Nothing of the iOS app
  (`lab/page-whole/ios/`) changed. The merge brought Android's branch whole, including two earlier `[ios]` commits of
  `lab/viewer-shell/ios/run.sh` (`aaa2e37f0`, `b8a3152c9`): another app's script, not used by this run.
* **The simpler form.** Option (1), the simplest the brief names, holds; option (2) is not built. Nothing simpler.
* **Scope.** No simulator time is quoted as an iPhone's; fixtures and limits are named (one iPhone 16 simulator, iOS
  26.2, one `macos-15` arm64 runner, `dbts_a1`).
* **Gate.** `scripts/gate.sh --quick --no-browser` stops at its prerequisites here, as for the fix row (no WASM client
  build in this container: `gate.log`); comment budget ok. CI's gate did not run (PR 974 is not into
  `claude/release-v0`). A scratch merge onto `claude/page-whole-android` (`40e64284f`) conflicts in `docs/lines/app.md`
  only; every line doc is under 12 288 bytes there.

## Minors (wording only; for the gathering row, no fix row)

* **m1.** §The return's fix, Results table, fix row: "the ask then on a new session alone, 2.6 to 3.4 s after the
  loss". From the rows the ask came 32.1, 3.5 and 3.6 s after the loss; 2.6 to 3.4 s is session 4's opening to the
  ask, measured from the app's `active` (2.63 to 3.05 s to the open, 2.70 to 3.25 s to the ask). Say "2.7 to 3.2 s
  after the app's `active`".
* **m2.** Every row's `"round"` field reads 1: each `run.sh` call is one round of its own. The directory name
  (`return-<round>-<arm>`) carries the round; the page reads it from there. Worth a line under Raw rows.
