# START-UNDER-BLACKOUT-REVIEW: findings (2026-12-22, blind)

Reviewed `claude/start-under-blackout` at `b8436ca0f` (PR #681, draft, into `claude/release-v0`, whose tip is still its base
`524e57ed0`), against the row's brief and plan. The reviewer wrote none of the work.

## What was rerun (measured, this container)

* **The clause.** `client/contract/dispatch-rig.ts` through the downloader in headless Chromium, TS client
  (`page.html?rig=dispatch&client=ts`, as `client/contract/run_browser.sh` runs it without its WASM check): tip 756/756.
  Mutants of `firstDial` (`client/transport/downloader.js`), each run whole:
  | mutant | result |
  | --- | --- |
  | the parent's condition (retry only `DialTimeoutError`) | caught, 755/756: "a first dial failed 2 times starts on the next" |
  | one dial too many (`n > tries`) | caught, 754/756 (this clause and the hung-dial clause) |
  | one dial too few (`n >= tries - 1`) | caught, 755/756 |
  | `closed ||` dropped (a closed client keeps dialling) | **survives, 756/756** (m1) |
* **The reproduction.** `PAST="release=524e57ed0" VARIANTS=release,built lab/session-survival/cells.sh dark-start 5`
  on the tip, arms interleaved by the cell's rotation (r b b r r b b r r b): `release` failed to start 5 of 5, "the
  downloader failed to start: Opening handshake failed.", 0 frames; `built` started 5 of 5, 2 dials each, 80/80,
  19.8–20.1 s. Matches the page's 7 of 7 / 7 of 7. Rows: [`rows/`](rows/). The `stall` arm was not rerun.
* **The page's counts** recomputed from the branch's rows: dark-start 0/7, 0/7, 7/7 (19.8–20.0 s); dark 3/3
  (132.0–149.8 s) and 3/3 (65.5–71.8 s); dark-more release 2 of 4 done, unfinished with 56 and 72 frames, stall 4/4
  (60.0–66.0 s). All as written. The protocol (`d37c621ef`, 22:07) precedes the first counted rows (`7e0885f13`,
  22:26) and is unchanged since; the four added `dark` rounds are labelled as outside it.
* Also green: `downloader.test.mjs`, `consumer.test.mjs`, the downloader rig over TS 52/52, type-check, comment budget.
  **Not run here:** the full gate (no `wasm-pack` in this container: the WASM client, the `-wasm` rigs and the contract
  across implementations); nor has CI, which gates only `claude/release-*` pushes. It is owed on the merge's tree.

Fixtures: loopback, `lab/scripts/link_impair.py` drop mode, headless Chromium as `run.mjs` launches it, one 4-core cloud
container; behaviour and order only, no reader's time.

## Scope

Product change: `firstDial`'s one condition and its doc line, the clause replacing `aRefusedFirstDialFailsAtOnce`, and
`ARCHITECTURE.md`'s rule corrected in place. Everything else is under `lab/session-survival/` (the rig the reproduction
needs), the evidence page, the rows and the line doc. Nothing outside the start path in the product changed. The
simpler form: none found; the change is a condition removed and one added.

## Findings

No blocker.

* **m1.** The new `closed` guard in `firstDial` is untested: dropping it passes every clause. Without it a viewer closed
  during a failing first dial keeps dialling up to `tries` times (each dial is then not adopted, so the cost is dials,
  not a wrong state). Action: FIRST-DIAL-CLOSED-CLAUSE (appended), a clause that fails without the guard.
* **m2.** `c4e841cbd` copies `claude/stall-from-oldest-ask`'s rig (#668) by hand; merging both into the release
  conflicts in `lab/session-survival/cells.sh` and `docs/lines/transport.md` (`git merge-tree`, both tips today).
  Action: none here; whichever merges second resolves it (the coordinator's merge order).
* **m3.** The page's cost line ("reported after 5 dials and 4 s of waits") is derived from `tries` and `redialMs`; not
  measured against a refusing server. It is labelled *derived*; nothing to do.

ready to merge: claude/start-under-blackout, b8436ca0f
