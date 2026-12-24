state: blocked
started: 2026-12-24 03:54 UTC
heartbeat: 2026-12-24 04:00 UTC
by: 8f9otYdw
outputs: no branch; findings docs/queue/VISIT-RECORDS-SWITCHES-REVIEW/findings.md at 60cd3426c; PR 798 reviewed at 9f7241182

## Resume

2026-12-24 03:58 UTC: B1 found: a pair (AV1 optimal) series' exact downloader also posts ended (view-worker.js connectExact) -> two breaks per drop, the runs used a non-pair HTJ2K series; 12 of 13 mutants killed. Next: gate on merged tree, findings, fix rows
2026-12-24 03:55 UTC: code read; a possible blocker: a pair series runs two downloaders, each posts ended -> two breaks per drop. Next: tests rerun, mutants, evidence page vs rows
2026-12-24 03:54 UTC: brief read (blind, §Reviews of queue-measure-2026-12-22.md); reading PR 798 claude/visit-records-switches 9f7241182 against release-v0 8d8f81d40. Next: code read, tests rerun, mutants, findings in docs/queue/VISIT-RECORDS-SWITCHES-REVIEW/findings.md
2026-12-24 03:54 UTC: claimed. Next: the brief.

## Result

Blocked on one blocker, fix row and its review appended (VISIT-RECORDS-SWITCHES-FIX, -FIX-REVIEW): `docs/queue/VISIT-RECORDS-SWITCHES-REVIEW/findings.md`.
B1: a series with an optimal-quality pair (every lossy AV1 series) runs two sessions and both downloaders post `ended` (`client/view/view-worker.js` lines 95 and 105), so one drop or idle timeout is two breaks the report cannot tell from two drops; the runs used a one-session HTJ2K series, so 18 of 18 holds for that series only. Fix: only the view's downloader reports (drop `onEnded` from `connectExact`), ADR §8 says so; a mutated test and one pair round.
Held (measured): the page pushed at `4c741bf43` before run 51493446330; `breaks_summary.py` reproduces `breaks.txt`; 0 to 24 ms recomputed; every touched test green; 12 of 13 mutants killed (m1: `!resuming` untested); merged tree clean onto release-v0, line docs within size.
Not run: the whole gate (no WASM client in this container, `gate.log`); no CI gate run exists on `9f7241182`, owed to the fix review.
Minors m2 to m5 (a byte-count comment, code 0 meaning no code, a doc list, no line doc of its own) in the findings.
For the owner, in plain words: the new connection-break list is right on the test series, but on the product's usual high-quality series the page has two connections and would write each break twice; the fix keeps only one.
