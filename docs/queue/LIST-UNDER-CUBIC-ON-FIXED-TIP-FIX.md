state: done
started: 2026-12-27 18:54 UTC
heartbeat: 2026-12-27 18:56 UTC
by: 1ajAD7FG
outputs: claude/list-under-cubic b16e123c4, PR 1041

## Resume

2026-12-27 18:56 UTC: b16e123c4 pushed (B1, m1, line doc). Next: gate --quick --no-browser, PR 1041 comment-free (pushed = updated), ledger done.
2026-12-27 18:54 UTC: claimed. Next: the brief.

## Result

Done: findings B1 and m1 closed on `claude/list-under-cubic` `b16e123c4` (PR 1041, draft, updated by the push); wording only, no row, test or verdict changed.
B1: §5 test 4 at c725 now gives milliseconds (**measured**, recomputed with `under_cubic.py` from `fixed-tip-gestures.jsonl`): FLICK 934 against T's 762 ms, not under 0.90 × T; RUN 5 against 4 ms, a held frame within 1 ms, scored as the tie §3 predicted failing the bar; NORMAL and TURN-CLOCK held frames within 1 ms; JUMPS unclaimed (3 of 6 L visits VOID); BURST 319 against 282 ms, named as not a test-4 cell; SMALL's bytes 1.072 (`fixed-tip-small.jsonl`). The prediction's refutation at c725 now rests on FLICK alone. The owner's paragraph gives the 934 against 762 ms scroll in place of "13 to 25 % slower".
m1: set 2 is 580 visits (`fixed-tip-opening.jsonl` has 580 rows). The earlier row's Result says "600 opening"; it sits in the ledger, outside this row's scope, and is left as it is.
Line doc `docs/lines/transport.md`: Owed moved to this fix's review; 12 287 bytes (limit 12 288).
Checks: `check_links.py` reports 5 unresolved, the same 5 as before the change (ledger paths). `scripts/gate.sh --quick --no-browser` stopped at its prerequisites: this container has no built WASM client. The change touches docs only.
Fixtures as §5 states them: cloud containers, headless Chromium, the userspace relay, no loss, no phone.
For the owner, in plain words: the page now says what the fast cellular test link actually showed. A quick scroll there waits about a sixth of a second longer for its image with the list on (934 against 762 thousandths). Images already on screen show within a thousandth of a second of today's. The earlier "13 to 25 % slower" mixed those two things. The conclusion is unchanged: the list stays off.
