# UNDER-PAGE-WHOLE-TOGETHER-2-REVIEW: findings (2026-12-26)

Blind: this session wrote none of PR 996 or PR 995. Reviewed `claude/under-page-whole-together` at `d42b8d2a0` (PR 996,
draft, into `claude/under-page-whole-fix-2`) against its brief, the row's plan and §Reviews.

## Checks (each rerun here)

1. **Each side's fix after the conflicts** (*read, scripted*). The merge `582fcd6ed` has parents `ab233ea20` (996) and
   `bc057cb25` (995), base `797112c8f`.
   * `lab/app-painter/src/whole.rs` at the merge is 995's file byte for byte (blob `9a898e1bb`): `REDIAL_WAIT` set at
     every dial of either series, zeroed when a frame lands or the network changes. 996's only change to the file was
     the reformatted `Err` arm, which 995's form replaces.
   * `server/`, `lab/Cargo.lock`: unchanged from 996 (`git diff ab233ea20 d42b8d2a0` empty), so 996's keep-alive stays.
   * `whole.sh`: every line 995 added is there and every line 996 added is there, but for the explained join:
     `serve_series NAME PORT --series|--root SOURCE [BIN]` (995's source pair, 996's binary fifth); every one of its 7
     calls passes that form; `refused` each round after the `dial-awaited` pair, `wait-on-writes` once after
     `dead-ask`, in the visits set only. `bash -n` passes.
   * `verdict.py`: both mutant lists joined; `dial-awaited` keeps 953's landed-during-dial clause; `wait-on-writes` added.
   * The merge message names each conflict and its resolution. The four mutant patches (`dead-ask`, `dial-awaited`,
     `unkeyed`, `wait-on-writes`) apply to the tip (`git apply --check`).
2. **The prediction before the run** (*read*). The protocol and prediction are in `45df1fb50` (15:53:59 UTC). That
   commit is an ancestor of `ed1efb5d0` (15:54:06), the head of CI 51971254189 (created 15:54:10). The only other run
   on the branch since the merge is 51971089180 at `582fcd6ed`. It was cancelled, and the page excludes it.
   `ed1efb5d0` changes only the workflow's header comment and the page, so the run built `582fcd6ed`'s code.
3. **Rows** (*recomputed*). Artifacts 17923526547 (visits) and 17922685805 (restart) were downloaded. Every
   committed file equals its artifact byte for byte. `verdict.py` at the tip, rerun on the full artifacts (screenshots
   included), gives the committed `verdict.json` identically. On the committed rows alone, it gives every check but
   the two screenshot checks.
   * `refused` 3 of 3: 10 dials in 10 s, gaps 1005–1013 ms, first dial at 9/21/22 ms, no frame landed, no failed dial.
   * `wait-on-writes` killed: 1 410 dials.
   * `dial-awaited`'s longest step is 30.04–30.07 s; `exact-down`'s is 1.11–1.12 s.
   * Restart arms, from `restart.*`: `killed-gap` reset −0.11 to 0.60 s from the new server's start and filled
     0.65–1.06 s after it; `restarted-gap` filled 2.47–3.07 s after it. Against 996's run: `restarted-gap` fill 1.92–2.62
     s and `killed-gap` reset 0.01–0.20 s. The largest difference is 0.45 s and 0.40 s respectively, under the 1 s
     refutation line.
   * `before.step` fails in 4 of 6 gap rounds and in `ended` round 1, as the page says.
4. **Mutants** (*read from the recomputed verdicts, not redone*). On the merged code, `wait-on-writes`, `dial-awaited`,
   `opaque` and `drop` were killed and `unkeyed-killed` held 3 of 3. `dead-ask` and `unwired` survived, as in 996's run.
   They could not be redone here: there is no `/dev/kvm` (no emulator), and `app-painter` needs
   `ingest/.build/payload/libdecode.so` (a docker build) for `cargo check`.
5. **Nothing outside the brief** (*read*). The merge onto `claude/under-page-whole-fix-2` adds only 995's files and
   this row's evidence, docs and workflow header. `cargo test -p series-server` at the tip: 170 + 13 passed, 0 failed.
6. **Gate**: `--quick` stops at its prerequisites (no WASM client, no `wasm32` target in this container); log
   `gate.log`. The comment budget passes on the tip and on the merge onto fix-2. `docs/lines/native.md` is 12 282 B
   there. CI's gate did not run.
7. **Simpler form** (*read*). In `whole.rs`, 995's single wait for each series, zeroed by a landed frame, replaces
   996's per-branch tuple; nothing simpler gives both behaviours.

## Minors (none blocks)

* **m1**: both android jobs of CI 51971254189 end `failure`, at the step *The visits*. The cause is
  `verdict.py`'s exit 1, which the expected `ended` FAILED and the `dead-ask`/`unwired` SURVIVED rows trigger, as in
  996's run 51954748487. The page reads the run by its rows and does not say the run is red. One line would stop a
  reader of the run's badge from taking it for a regression.
* **m2**: "`wait-on-writes` … 5–35 ms apart" is over its first 20 dials only (`verdict.py` keeps `dialMs[:20]`). The
  page should say so.
* **m3**: `docs/lines/release.md` is 12 676 B on `claude/under-page-whole-fix-2`, over 12 288. It is not this PR's file
  (unchanged by it) and is 12 262 B on `claude/release-v0`. It is the target's own gate fault, met when fix-2 moves.

ready to merge: claude/under-page-whole-together, d42b8d2a0
