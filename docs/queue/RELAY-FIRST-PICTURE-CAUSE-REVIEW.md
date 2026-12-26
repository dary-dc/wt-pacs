state: done
started: 2026-12-26 17:08 UTC
heartbeat: 2026-12-26 17:12 UTC
by: PynPoFTJ
outputs: claude/work-ledger: docs/queue/RELAY-FIRST-PICTURE-CAUSE-REVIEW/findings.md; fix rows in queue-measure-2026-12-22.md; PR 1002 not merged

## Resume

2026-12-26 17:11 UTC: 2026-12-26 17:25 UTC: read 576abb791 against its brief; rows recomputed (first_picture.py reproduces first-picture.jsonl), mutants killed, run 51977163871 one job one runner after the protocol c2124fd4b. One blocker found (B1: the segment to the last byte is cut at different points in the two arms; the relay's store-and-forward adds only the loopback tail, 25-46 ms). Next: findings.md, fix row and its review into queue-measure-2026-12-22.md, done.
2026-12-26 17:08 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/relay-first-picture` `576abb791` (PR 1002): one blocker, not merged; findings in `docs/queue/RELAY-FIRST-PICTURE-CAUSE-REVIEW/findings.md`.
Holds: the protocol `c2124fd4b` precedes run 51977163871 (one job, one runner) and is untouched after it; `first_picture.py` reproduces `first-picture.jsonl` byte for byte and every §Results figure; 8 of 8 visits counted; three test mutants each fail; workflow rules kept; a scratch merge onto the kit's tip is clean, line docs within size.
"The gap is not reproduced" stands (−212, −4, +384, −421 ms; emulator, 4 rounds).
B1: the relay's cost is misattributed. The two arms' `sessionOpen` stamps sit at different points, so the relay's dial moves into "to the last byte"; from `dial` to the last byte (a) − (b) is +2, +94, −21, +22 ms (derived), both signs. And because decoding waits for the last byte in both arms, holding the whole frame adds only the delivery after the relay's last read: 25 to 46 ms (derived), not a frame's wire time, and no more on a slower link.
Minors m1 to m3: the order put (b) first in 3 of 4 rounds; the stated per-arm spread is loose; "the dry run was the emulator's spread" is an inference.
Action: RELAY-FIRST-PICTURE-CAUSE-FIX (documents only) and its review appended; RELAY-FORWARD-AS-READ's brief corrected (its cost is that tail; its prediction is read from `dial`).
Gate not run (no WASM build in this container); CI ran no gate on PR 1002. Line doc not touched: it is on another row's branch, and the fix row updates it.
In plain words: the review agrees the one-second gap was emulator noise. It disagrees on how much the relay costs. Passing bytes on as they arrive can save at most about 25 to 46 ms here, not 0.1 s or more, and that saving does not grow on a slow network.
