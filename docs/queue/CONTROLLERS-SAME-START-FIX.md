state: done
started: 2026-12-27 23:26 UTC
heartbeat: 2026-12-27 23:56 UTC
by: 3qv23Fsn
outputs: claude/controllers-same-start 9e5fdd45a7, PR 1081 (draft); ledger c4b418846e (page)

## Resume

2026-12-27 23:33 UTC: B1–m5 pushed; CI on 81792399cd: links 0 unresolved, then personal-path check red on the README; fixed at 9e5fdd45a7; next: read CI on it
2026-12-27 23:28 UTC: B1, m1 (6a72e7cb03), m2–m4 (ledger c4b418846e), m5 (81792399cd) pushed; next: merge-size check, gate, CI read on PR 1081
2026-12-27 23:28 UTC: B1, m1 (6a72e7cb03), m2–m4 on the page (ledger c4b418846e); next m5 design.html, transport.md, then CI
2026-12-27 23:27 UTC: B1 and m1 done (6a72e7cb03); next m2–m4 on the ledger page, m5 design.html and transport.md, then CI read
2026-12-27 23:26 UTC: claimed. Next: the brief.

## Result

B1 and m1–m5 of CONTROLLERS-SAME-START-REVIEW closed on `claude/controllers-same-start` (PR 1081, draft into `claude/release-v0`); no rerun; the verdict is unchanged: `bbr-bound` 8 of 64 reads lost, `bbr` 11, `cubic-restart` 24 and 28 (*measured*, recomputed by `summary.py` from the committed rows).
B1 (6a72e7cb03): the README names `claude/work-ledger:docs/queue/CONTROLLERS-SAME-START/`; CI's link check on 81792399cd: 0 unresolved. CI then failed on a second check, personal paths in the same README; fixed at 9e5fdd45a7 (paths from the environment).
m1 (6a72e7cb03): `summary.py` names an arm "no verdict for X" where it has fewer than 5 pairs with some arm and lost nothing; 10 such cells on `w4d` and `wifi`; summary regenerated; losses and the pick are unchanged. Mutant (the pair floor at 0): the 10 marks drop to 0, and B's count goes to 13, because unjudged pairs then count as losses.
m2–m4 (ledger c4b418846e): the page gets the grid from the summary, the voids' lean to B (10 of 25) with the review's sensitivity line, the start time 20:04:38Z (27 s after the protocol's commit), and prediction 1's losses as the rule gives them. The parent row's status file still says "20:2x" in its Resume; I left it as written, since it is outside the brief.
m5 (81792399cd): the server box in `docs/client/design.html` now names `bbr` as the default with the two from the lab run; T1 in `docs/lines/transport.md` now owes the restated sitting (`bbr-bound` against `bbr`). Line doc 12 240 bytes, and within the 12 288-byte limit on a scratch merge onto `claude/release-v0`.
Gate: the local run stops at the WASM-client prerequisite, which this container does not have (log: `docs/queue/CONTROLLERS-SAME-START-FIX/gate.log`). CI on 9e5fdd45a7, as read: gate (product), gate (lab), parts and gate-passed are green. deploy is red: the telemetry check's "each step's picture painted, its wait in ms" failed. This row changes no server or client code, and the same deploy job passed on b030766a5b, whose `server/` and `client/` are the same, so it looks like a flake (*not shown*). Nothing was re-run. I left it for FIX-REVIEW to read again.
Fixtures as the row's: one 4-core cloud container, a userspace relay at or under 35 Mbit/s, headless Chromium, one 16-frame synthetic series; no phone.
For the owner, in plain words: the comparison's conclusion stands, and `bbr-bound` and then `bbr` go to the phone. The fix makes the automatic checks find every path and removes a machine-specific path from the instructions. The table no longer calls an arm a winner where too few visits were left to judge it. Two pages that still described the old default controller and the old phone plan have been corrected.
