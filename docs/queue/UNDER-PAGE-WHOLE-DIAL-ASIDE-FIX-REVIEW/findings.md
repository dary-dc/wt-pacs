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
