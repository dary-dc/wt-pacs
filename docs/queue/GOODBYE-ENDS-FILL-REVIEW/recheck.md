# GOODBYE-ENDS-FILL-REVIEW: the arms rechecked

Written 2026-12-22 by the reviewing session, pushed before its first row. Why: GOODBYE-ENDS-FILL's 48 rows carry no
binary identity, and outcome B (arms alike) is also what two copies of one binary would give, so the rows alone cannot
show the arms differed. The check: build both arms here from source (parent `822bfd511`, fix `8e83df669`, each
`--release --features series-server/lab-levers`, own target dir), record each `series-server`'s sha256, and run the
page's protocol as written (`docs/queue/GOODBYE-ENDS-FILL/run.mjs` over `claude/waste-disk` `b11678b9c`) for 2 rounds:
16 rows, `rows.jsonl` here. Not a new count of the waste: a check that the page's outcome recurs with arms known to differ.

Prediction (from the page's P2 and its trace): both arms read frames after the close in the same range (0 to ~60 on
s164k, 0–4 on s2500k); no cell's parent median above the fix's by more than 2. Refuted by the parent's s164k counts
consistently above the fix's (that would say the 48 rows' arms were not what they claim).

Fixtures and limits: as the page's (synthetic s164k, s2500k; one 4-vCPU cloud container; loopback; one session at a
time; counts, not time); 2 rounds only, so a check of direction, not a distribution.

## Result (2026-12-22, rows pushed after this page's commit `3e549848c`)

Built here: parent `822bfd511` `series-server` sha256 `8df933f9f3db58ec…`, fix `8e83df669` `accadc5a7fd74314…` (they
differ). 16 rows, 2 rounds in `lab/order.mjs` order, none failed or rerun. `frames_read_after_close`, rounds 0–1 (measured):

| cell | parent | fix |
| --- | --- | --- |
| s164k warm | 51, 26 | 44, 26 |
| s164k miss | 5, 21 | 3, 4 |
| s2500k warm | 4, 4 | 1, 3 |
| s2500k miss | 0, 0 | 0, 4 |

With arms known to differ, the fix still reads up to 44 frames after the client's `close()`: the page's P1 refutation
and outcome B recur. The parent is at or above the fix in all four s164k pairs (by 0 to 17), inside the spread the page
measured within one arm (0 to 61), so 2 rounds cannot tell it from noise; the prediction's refutation clause
("consistently above") is not met on this evidence. Scope: as above; 2 rounds.
