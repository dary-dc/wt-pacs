# SCHEME-CHECK-SAMPLER-WRITE-REVIEW: findings (2026-12-28, blind)

Reviewed: `claude/scheme-check-sampler-write` at `f3e669d03d` (PR 1092, draft, into `claude/iphone-scheme-check-stall`), against the
SCHEME-CHECK-SAMPLER-WRITE brief and `docs/app/evidence/scheme-check-stops-short.md` §The sampler's write (protocol and results).

**Verdict: no blocker. Ready to merge: claude/scheme-check-sampler-write, f3e669d03d.** Not merged here.

## Checked

* **Scope (*read*).** From the merge base `21e8f00af6` (the base's tip): `server/telemetry/src/path.rs`, a new workflow
  `.github/workflows/scheme-check-sampler-write.yml` (push to this branch only, `contents: read`, no secret, actions pinned
  by commit), the evidence page, the two runs' rows and `docs/lines/app.md`. No product path outside `telemetry`.
* **The write's ms (*measured*, recomputed from each run's `host/ticks.log` by a script of this review's own):**

  | run | rows (`path.jsonl`) | `append_row` median | longest | >= 100 ms | `row_write` >= 100 ms, longest |
  | --- | --- | --- | --- | --- | --- |
  | 52233365271 (open, write, close) | 269 | 0.8 ms | 1 050.1 ms | 27 | none logged |
  | 52238189320 (file opened once) | 466 | 0.1 ms | 234.3 ms | 4 (150.9, 116.6, 110.0, 234.3) | none logged |
  | 52242810659 (writer thread) | 351 | 0.0 ms | 157.1 ms | 2 (157.1 at 1798441513090, 123.1 at 1798441598510) | 9, 756.7 ms |

  All as the page. Late samples (periodic rows' gaps >= 500 ms): 25.6 % of 250, 17.4 % of 442, 14.3 % of 335, longest 3.5,
  2.9, 3.1 s: as the page. Each `append_row` call has its row in `path.jsonl` (269, 466, 351): no row lost on the channel in run 3.
* **The rule (*read*).** Step 1's reading at `5a9234798b` precedes run 52238189320 at `104b34d4a7`; its four rows >= 100 ms
  take step 2 by the reading fixed before the run. The writer thread's reading `13c30a83d5` is the commit before its code
  `8c7103b40b`, in the same push that started run 52242810659.
* **Tests (*run*, `cargo test` in `server/telemetry` at `f3e669d03d`).** All four `path` tests pass. Mutants of
  `sessions_rows_land_whole_and_in_order`: the row not handed: fails (rows lost, after its 10 s wait); a thread per row in
  place of the one writer: fails (out of order); the line and its newline in two writes: passes, as the page says.
* **Gate (*run by hand*, the merged tree `a11932b520` = base + `f3e669d03d`, merges clean).** `scripts/gate.sh --quick
  --no-browser` stops at the WASM prerequisite (no `wasm-pack` in this container); by hand: `series-server` tests with and
  without `telemetry`, `--no-default-features` check, `cc-classify` and `server-telemetry` tests green; comment budget ok;
  `docs/lines/app.md` 12 284 bytes (limit 12 288). CI's gate does not run on a PR into this base. Log: `gate.log`.
* **Simpler form (*read*).** The writer thread is the brief's own step (2); a `spawn_blocking` per row would reorder rows
  (the thread-per-row mutant), a mutex-held file would keep the block on the worker. None simpler found.

## Minors (no fix row of their own: §Rules of this file, the gathering row)

* **m1 (the page's wording).** "the slow windows no longer hold a long write" / "none over 25 ms after either form" is true of
  the worker's `append_row`, not of the write: in run 52242810659 path 0's slowest window's longest gap (6.8 s, to its
  closing row) holds a 756.7 ms `row_write`, path 4's a 99 ms one (`windows.py` here). Say "no long hand-off on a worker",
  and name the writer thread's write in the window. It bears on SCHEME-CHECK-SAMPLER-HANDOFF's question (the process held).
* **m2 (test coverage, *read*).** `write_line`'s one-`write` rule is guarded by no test of our code: with one writer a split
  write cannot interleave in-process, and `concurrent_appends_do_not_interleave` tests the OS's append, not `write_line`.
  It matters only for two processes on one path; the page states the survival honestly.
* **m3 (*theory*, not seen).** Rows still on the unbounded channel when the process exits are lost (the writer thread is
  detached, never joined). Not seen: every run-3 `append_row` has its row. Nothing to do for a lab-only log whose last rows
  are written within a 250 ms interval of a session's close.

Fixtures and limits: as the page — `dbts_a1`, iOS 27.2 simulator, one `xcode-27` runner (3 cores) per run, loopback relay,
`SLOW=6`, `VISITS=24`, one run per form, not interleaved; behaviour only, no iPhone's time. This review ran no job.
