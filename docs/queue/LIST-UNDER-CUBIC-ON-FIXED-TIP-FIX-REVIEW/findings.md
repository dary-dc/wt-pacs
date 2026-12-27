# LIST-UNDER-CUBIC-ON-FIXED-TIP-FIX-REVIEW: findings (2026-12-27)

Blind (§Reviews): this session wrote none of LIST-UNDER-CUBIC, its fix, the rerun or its review. Read: `claude/list-under-cubic`
`b16e123c4` (PR 1041) against `2d03f483b`, `docs/queue/LIST-UNDER-CUBIC-ON-FIXED-TIP-REVIEW/findings.md` B1 and m1, rows
`lab/want-message/rows/fixed-tip-{small,opening,gestures}.jsonl`. Nothing run on a link; what is checked is the record.

## What holds

* **Scope.** `git diff 2d03f483b b16e123c4` touches two files: `docs/design/evidence/list-under-cubic.md` (set 2's count,
  §5 test 4, the owner's paragraph) and `docs/lines/transport.md` (the Owed clause). No row, test, script or verdict changed.
* **B1 closed.** Test 4 at c725 now gives milliseconds, RUN scored as §3's predicted held-frame tie, the refutation at c725
  resting on FLICK alone, BURST named as not a test-4 cell, JUMPS unclaimed; the owner's paragraph drops "13 to 25 %".
* **Every changed number recomputed** (**measured**), by this session's own script and by `under_cubic.py`, both agreeing:
  c725 FLICK L 934 (932–937) against T 762 (757–767) ms, +172; RUN L 5 (5–5) against T 4 (4–5); NORMAL L 5 against 4;
  TURN-CLOCK L 5 against 4.5; JUMPS L 3 of 6 visits VOID; BURST L 318.8 against T 281.7 ms (319 against 282); SMALL L
  bytes 1.072 (1.072–1.073).
* **m1 closed.** `fixed-tip-opening.jsonl` has 580 rows (r40 220, r150 180, c725 180); the page says 580. No "600
  visits" or "13–25 %" left under `docs/` or `lab/`.
* **Checks.** `check_links.py`: 5 unresolved, the same 5 at `2d03f483b` (ledger paths). Line doc 12 287 bytes (limit
  12 288). Author and committer as CLAUDE.md names; no trailer. Gate not run: docs only, and the container has no built
  WASM client (as the fix's Result names).

## Ends

No blocker, no minor. Ready to merge: `claude/list-under-cubic`, `b16e123c4`. Not merged (the row's rule).

Fixtures as §5 states them: cloud containers, headless Chromium, the userspace relay, no loss, no phone.

**For the owner, in plain words.** The correction asked for is made, and only it: the page now gives the fast cellular
link's real waits (a quick scroll 934 against 762 thousandths of a second; images already on screen within one
thousandth of today's) instead of "13 to 25 % slower", and counts the opening set as the 580 visits the records hold.
Every number was worked out again from the raw records and agrees. The conclusion is unchanged: the list stays off.
