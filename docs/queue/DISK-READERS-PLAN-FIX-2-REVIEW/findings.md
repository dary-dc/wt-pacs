# DISK-READERS-PLAN-FIX-2-REVIEW: findings

Blind review of PR 648, `claude/disk-readers` at `461b927e0` (fix commits `2c79149f2`, `461b927e0` over `f77f6cc58`),
against M6, m4 and m5 of `../DISK-READERS-PLAN-FIX-REVIEW/findings.md`, 2026-12-22. The reviewer wrote none of it.
Nothing was timed.

**Verdict: M6, m4 and m5 are closed as the findings file states them; nothing else changed. No new blocker or major.
Ready to merge: `claude/disk-readers`, `461b927e0`** (the line doc's note of this review is `ac7319f44` on top; not merged:
this file's rows do not merge).

## The diff `f77f6cc58..461b927e0`

Four files, 11 lines in, 10 out: the page's §The fill and its prediction 4, `summary.py`'s fill block and its constant,
`run.sh`'s plan line, the codecs line doc. Nothing outside the three findings.

## Each finding

* **M6, option (a).** §The fill now says a 16-frame session opens with 1 to 2 misses, 6.3–12.5 % **(D)**, so the run
  cannot test the ADR's 0.7–1.1 % steady state; prediction 4 is replaced by "No prediction is made for the fill".
  `summary.py` drops `FILL_MISSES_MEASURED` and prints each fill's miss share under a line naming why, with no verdict.
  The (D) checked against the code: `FillReader::read` (`server/src/media/read_path.rs`) reads the first frame pooled in
  its `_` arm and starts the next pooled before `advise` runs. No other line of the page, the ADR or the design reads a
  fill verdict (grep for prediction 4, the constant, `REFUTED`, the window arm). The old summary at `f77f6cc58` on `b1`
  printed `fill1 miss share 6.25% REFUTED`; the new one prints the share alone. **Closed.**
* **m4.** `synthetic.py b1|b1warm|m1|m2|m5|aawide` regenerated here: rows byte-identical to the fix's, and the summary at
  `461b927e0` byte-identical to each `<case>.txt`. Reverts redone:
  * `A2`'s gate on its cell's `A1` removed: only `b1warm` changes, losing `LEFT OUT s1 A2 r1: its cell's A1 row was not
    cold` (the output equal to the fix's `b1warm.nogate.txt`). **Killed.**
  * the smaller of two resolutions taken (`min(noises)`): `aawide`'s `ring against pool, 1 at once` p50 and p99 go from
    `tie -19.3% (resolution 30.8%)` to `RESOLVED (resolution 1.8%)` at s1 (equal to the fix's `aawide.min.txt`); `b1`,
    `b1warm` and `m2` change too, `m1` and `m5` do not. **Killed.**
  **Closed.**
* **m5.** `run.sh --plan`: forced, "asks a session 256 32 32 32 at depth 8" with no fill's N; past RAM, "… 256 16 16 16
  at depth 8, a fill's 16", a ~103 GiB series on this container's 16 GiB. **Closed.**

## Note, no action

* n1. The summary's fill line says "a 16-frame session" while `ASKS` can be set; the page fixes 16 frames for the
  protocol's fill cells, and a run with another `ASKS` is off protocol. Nothing to do.

## Each arm's advocate

The fix touched no asked-frame arm, no contrast and no check: A1, A1aa, A2, A3, A4, A5, A5aa stand as the last review
found them, at their best. The fill is no longer judged against a bar its short sessions cannot meet; the two questions
are still apart.

## Gate and fixtures

`--quick --brief` stops at its prerequisites (no WASM client built in this container; `gate.log`). Its runnable steps by
hand (`gate-steps.log`): comment budget ok; `docs/lines/codecs.md` 12 283 bytes after this review's line, within 12 288;
links: the same 3 unresolved as before; no personal path; `run.sh` parses; `summary.py` compiles. Fixtures: one cloud
container, code read, synthetic rows (not measurements) and the plan's printout; the fill's 6.3–12.5 % is derived, not
measured.

## In plain words

The second fix does what was asked. The check of the fill no longer reports a problem that each short test session
creates by itself; it prints the number and says why it cannot be judged. The two checks that had no test now have one,
and breaking each made its test fail. The plan is ready for the three hosts' runs.
