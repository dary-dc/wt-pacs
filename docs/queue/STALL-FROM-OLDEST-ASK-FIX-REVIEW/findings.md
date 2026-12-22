# STALL-FROM-OLDEST-ASK-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/stall-from-oldest-ask` `5992f7db2..cbf18c58d` (draft PR
#668 into `claude/release-v0`), against STALL-FROM-OLDEST-ASK-FIX's brief (B1, m1 of
`docs/queue/STALL-FROM-OLDEST-ASK-REVIEW/findings.md`). 2026-12-22, by the reviewing session.

## What changed

Three commits, three files: `docs/transport/evidence/stall-at-a-reading-pace.md` (the verdict's `dark` line and the
owner paragraph, each corrected in place with a dated *Corrected* clause), `client/contract/dispatch-rig.ts` (one clause,
registered once), `docs/lines/transport.md` (the line doc, as the procedure asks). Nothing in `client/transport/`,
`server/` or `lab/` changed. Nothing outside the brief.

## B1, against the rows (*measured*, recounted from `lab/session-survival/rows/stall-pace-2026-12-22/`)

| run | rounds | `release`: hung silently (0 delivered, no error, 600 s) | `built`: hung silently | `built`: failed at the start with an error |
| --- | --- | --- | --- | --- |
| `dark-first.txt` | 0–5 (6; round 6 lost to the browser closing) | rounds 2, 4 | none | round 2, "Opening handshake failed." |
| `dark.txt` | 0–6 (7) | rounds 1, 3, 4 | none | none |
| both | 13 a arm | **5 of 13** | **0 of 13** | **1 of 13** |

The fix's counts match the rows. The brief's "11" was a miscount (6 + 7 = 13); the fix says so in its Result and
uses 13. The page no longer gives the start hangs as the release's: both corrected passages say the cause is not found,
that the change does not touch the start, and that the `release` arm's `worker.js` was hand-made and not committed.
The 66.1 s against 155.7–198.1 s stays, scoped to completed fills; recomputed from `dark.txt`: `built` median of 7
66 115 ms, `release` completed 155 727, 173 739, 190 971, 198 058 ms. Both retracted claims are kept and marked, not
dropped (CLAUDE.md §Docs).

## m1, redone (*measured*, this container, headless Chromium, TS client only)

The clause is the previous review's probe, word for word. Order run: clean, mutant, clean.

| tree | dispatch rig over TS |
| --- | --- |
| `cbf18c58d` | 758/758 |
| mutant A2: `downloader.js:602` `return void (owedSince = 0);` changed to `return;` | **757/758**, failing only "an ask after a 900 ms pause with nothing owed keeps its session (2 dials)" |
| `cbf18c58d` again, mutant reverted | 758/758 |

TS type-check (the gate's four `tsc` projects): typed. `scripts/comment_budget.sh`: ok.

## Not run

The gate (`--brief --quick`) stops at its prerequisites on the missing WASM client build (`gate.log` here); this container
has no wasm-pack, and none is installed (the procedure's step 6). So the WASM client's rig is not run. No CI run exists
on `cbf18c58d`. The decoder vendor was fetched with `client/decode/wasm/fetch_openjph.sh` and `fetch_xxh3.sh` so that
the rig's four vendor clauses ran (740/740 without them).

## Notes (none blocks)

**n1.** The corrected `dark` verdict line takes its 66.1 s and 155.7–198.1 s from `dark.txt` alone, and the next
sentence counts both runs. With `dark-first.txt`'s completed fills (in §Misses) the ranges are 59.9–71.7 s against
143.6–215.0 s; "about a third" holds either way. Naming the run beside the figures would remove the doubt.

**n2.** §Misses still traces `dark-first.txt`'s start failures to a blackout outliving one page into the next page's
first dial, which `run.mjs` now waits out. The corrected lines count those three with `dark.txt`'s as the brief asked.
`dark.txt` alone, after that rig fix, still shows `release` hung in 3 of 7 and `built` in 0 of 7: START-UNDER-BLACKOUT
(already appended) is where that is looked into. Nothing new to append.

## Verdict

B1 closed, m1 closed (the clause kills A2), nothing else changed, no blocker.

ready to merge: `claude/stall-from-oldest-ask`, `cbf18c58d`

Fixtures and limits: the rig's fake transport in headless Chromium, TS client only, one container; the rows recounted,
not rerun; the WASM client and the whole gate not run here; nothing on a phone or the lab host.
