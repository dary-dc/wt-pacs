# UNDER-PAGE-WHOLE-DIAL-ASIDE-FIX-REVIEW: findings (2026-12-26)

Blind review (this session wrote none of the work) of `claude/under-page-whole-dial-aside` at `313cd92b1` (draft PR 953
into `claude/under-page-whole-fix-2` at `e94159f0c`), by §Reviews of `docs/queue-measure-2026-12-22.md` and the row's plan.

## What was checked

* **Protocol before the run.** `0b1cbc68d` (protocol) is the parent of `bacb00c37` (fix, visit, mutant), pushed together;
  CI 51886361273 ran on `bacb00c37`, created 02:50:12 UTC after both. `313cd92b1` adds results below the protocol and does
  not edit it (`git diff 0b1cbc68d 313cd92b1` on the evidence file: additions after the protocol paragraph only).
* **Rows are what the page says, recomputed** (`rows.jsonl` of `android-dialaside-run-51886361273-bacb00c37/`). The step times
  of `after-1` to `after-5` (`before.page.steps[].ms`) are the table's to 10 ms in all three `exact-down` rounds and in
  `dial-awaited` (`after-4` 27 070 ms). The failure times (`sessions`, "exact dial failed: handshake: timed out") are 82.5,
  87.5, 87.4 and 87.0 s after the connect. One failure each, `frame k: lossless: handshake: timed out`. `verdict.json`:
  `exact-down` passed 3 of 3, `dial-awaited` killed, `whole`, `on-demand`, `change` passed 3 of 3, `ended` FAILED 3 of 3,
  `opaque`, `drop` killed, `unwired`, `dead-ask` SURVIVED: as the Result says.
* **Code** (`lab/app-painter/src/whole.rs` `serve`, `dial_aside`). The brief's option (1), as written: each dial a spawned
  task held as `Option<JoinHandle<Result<Session>>>`, its result a `select!` branch; the view dial's 1 s pause moved into
  the task, the exact dial's failure still fails the frames asked; a network change aborts both. Looked for and not found:
  a lost session (an aborted handle is `take`n before `abort`, so its branch is off), a spin (the view dial pauses 1 s on
  failure; a failed exact dial drains `exact_pending`, so no redial until the next ask), a stale session for a new series
  (`ExactSeries` always carries the same URL and certificate, `exact_on_view`). `Windows::default()` per dial is the same
  value as the one `serve` held. The runtime is current-thread and is dropped after `block_on`, so a dial in flight at the
  loop's end does not outlive it. Simpler form: none found; a boxed future in place of a task needs the same two slots
  and branches. `cargo check -p app-painter` clean on the fix and on the mutant (`dial-awaited.patch` applies), after
  `ingest/tools.sh`; the crate has no tests (`cargo test`: 0).
* **Nothing outside the brief changed.** Fourteen files: the fix, the visit (`whole.sh`, `drive.js`, `verdict.py`), the
  mutant patch, a new workflow triggered by its own branch only (`permissions: contents: read`, actions pinned as
  `gate.yml`), the rows, the evidence section, one design line, the line doc (12 250 bytes, under 12 288).
  `scripts/comment_budget.sh` ok; `scripts/check_links.py` 5 unresolved, the same 5 on the parent.
* **Gate.** `scripts/gate.sh --quick` stops at its prerequisites (no WASM client in this container), as at the fix; log
  `docs/queue/UNDER-PAGE-WHOLE-DIAL-ASIDE-FIX-REVIEW/gate.log`. CI's gate did not run.

## The mutant rerun (*measured*, behaviour only)

CI 51936652419 on `claude/under-page-whole-dial-aside-fix-review` at `7dd782fd2`: `313cd92b1` with one new workflow file
(its own branch's push, `ROUNDS: '1'`), the same Android 36 emulator job, loopback servers and 56-frame demo series; a
runner's times, never a phone's. Rows: `docs/native/evidence/under-page-whole/android-dialaside-rerun-51936652419-7dd782fd2/`
on that branch (`6eaf7f218`).

| visit | steps after the press | view frames landed while the exact dial was in flight | verdict |
| --- | --- | --- | --- |
| `exact-down` | 1.10, 1.10, 1.11, 1.20, 1.11 s | 4 (45–48) | FAILED, on the pre-press `step` check only (2 shows sent for one key) |
| `dial-awaited` (mutant) | 1.01, 1.00, 1.00, 1.01, 1.01 s | 0 | **SURVIVED** |

The rest as at CI 51886361273, but `unwired` was killed this time (its timing): `whole`, `on-demand`, `change` passed,
`ended` failed, `opaque`, `drop`, `unwired` killed, `dead-ask` survived.

## B1 (blocker): the visit kills the mutant only by chance

The mutant does hold the loop: no view frame landed between the exact server's end and the dial's failure (*measured*,
`landed` against `sessions`, both runs), and its view session died of the idle timeout meanwhile. But a step is slow only
when it asks a frame the view does not yet hold, and the visit's five `ArrowDown` steps from the frame on screen at the
press land on frames already held about as often as not. *Derived* from the rows, frames landed while the dial was in
flight: CI 51886361273 `exact-down` rounds 1, 2, 3: 0, 1, 4; mutant: 0 (killed because `after-4` was not held); rerun
`exact-down`: 4; mutant: 0 (survived: frames 42–47 were all held at the press). So `exact-down` round 1 of the counted run
passed without exercising the path, and "the mutant killed" was one draw of two. The fix's code is right by reading and
the trial's rows show the loop serving asks during the dial (rounds 2 and 3 and the rerun); what is not yet established
is that the visit tells the two apart. Fix: UNDER-PAGE-WHOLE-DIAL-ASIDE-FIX-2 (appended).

## Minors (none blocks)

* m1. The evidence says "the prediction holds", but the prediction named `after-1` as the held step and the mutant held
  `after-4`; it should say that part was refuted and why (B1's mechanism).
* m2. The table quotes the lossless failure from the connect (82.5–87.5 s); the prediction is from the press. *Derived*:
  the failure came 32.8–33.0 s after the server's end and so about 29.8 s after the press (the page presses 3 s after
  its mark, which the server's end follows), as predicted.
* m3. The rerun's `exact-down` failed its first `step` check: two `show` messages for one key before the press, a page
  behaviour this change does not touch; one in four `exact-down` rounds. For the gathering row, not a fix row.

Ends: not ready to merge; fix rows UNDER-PAGE-WHOLE-DIAL-ASIDE-FIX-2 and its review.
