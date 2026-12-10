state: done
started: 2026-12-10 18:17 UTC
heartbeat: 2026-12-10 18:20 UTC
by: s5vCDyrL
outputs: this file (findings B1; m1-m3; n1); fix rows RANKED-DEEP-CAUSE-FIX and -FIX-REVIEW appended to docs/queue-2026-12-09.md; nothing pushed to `claude/ranked-deep-cause` (read at `524756347`)
## Resume
2026-12-10 18:20 UTC: done. One blocker (B1), fix loop appended. Nothing to resume.
2026-12-10 18:17 UTC: claimed (docs/queue-2026-12-09.md: nothing stalled; HOST-OUTAGE running; rows above with needs unmet or not before 18:30; RANKED-DEEP-CAUSE done 18:16, by bALc2e4x, not this session).

## What was read and re-derived

* Order (*read*, `git log` of `claude/work-ledger` and `claude/ranked-deep-cause`, UTC commit times): theory and rule
  `b5432a190` 17:05:35; rig `4502d8eb0` 17:07; the smoke and (f)'s rule `62b057566` 17:13:26; the first counted row
  `t` 17:13:36; the void handling `8c22d47b0` 17:20:34, after round 0 (see m3). **The theory and both rules precede the
  counted rows.**
* The 100 rows of `lab/ranked-deep-cause/rows-1210.jsonl` (`524756347`) re-read with a script of my own, not
  `summary.py`: every median of `summary-1210.txt` reproduces (written ahead 14 · 16 · 16 · 9 frames for P · A · AB · AW;
  bytes on the wire, lost bytes, relay sent/overflowed equal to the digit). (f)'s share, (A − P written ahead) / (A − P
  delivered): **0.979 (J1), 0.977 (J3)**, past the 75 % rule. AA − P: 0 ahead, −52 B delivered. Twice, resets, STOP_SENDING:
  0 in all 100. **(f) is the cause of A's extra bytes over P: confirmed.**
* `session_test.mjs` 4 of 4 pass; three mutants of my own (`!asked` → `true`, the twice check off, `ended` never set)
  each fail one test. `scripts/comment_budget.sh` ok; `scripts/check_links.py` 0 unresolved on the branch.

## Findings

**B1 (blocker): the bbr arm contradicts the mechanism as written, and its lever verdict misreads written for sent.**
The ADR says "every frame written ahead of the jump crosses the link", the line doc "the opening fill's frames written
into quinn before a jump are all sent, wanted or not", and the lever list "AB does not remove it (16 frames ahead, as A)
but removes its cost ... the stale frames cost only their own link time". The rows say otherwise for AB (*measured*,
re-derived here, delivered = `udp_tx_bytes` − `lost_bytes`, against the frame bytes the log says were written):

| arm | delivered / written, J1 median [min-max] | J3 |
| --- | --- | --- |
| P, AA, A, AW | 1.019 [1.019-1.019] (written + QUIC overhead: everything written crossed) | 1.018-1.019 |
| AB | **0.686 [0.649-0.964]** | **0.797 [0.716-0.943]** |

Under `bbr` about 3.7 MB (J1) and 3.0 MB (J3) of the frames whose write began never crossed before the session's end,
in every one of the 20 AB visits; AB's 8.18 MB on the wire (J1) is less than AW's 9.93 MB, which wrote 7 frames fewer.
So under `bbr` the stale frames are **not** all sent, and cost no link time inside the fill: the asked frames overtake
them and the visit ends first. Whether frames written ahead cross is then not "nothing takes them back" but depends on
how many had already left quinn into the 800 ms FIFO when the ask came (Cubic's slow start fills it; BBR keeps it
short): *theory*, not read by any counter here. The verdict on A against P stands (its 98 % is measured in arms where
everything written crossed); the explanation, the AB line and the line doc's sentence do not. Fix: correct them in place
(a dated correction, as `docs/adr/disk-access.md` §2), AB's reading stated (written 16, crossed about 8-9 frames' bytes,
*derived* from the bytes), the mechanism's dependence on the controller labelled *theory*, and nothing implying that a
stream reset would remove A's cost (with Cubic the stale bytes may already be in flight: unread).

**m1: "written ahead" counts writes begun, not bytes quinn accepted.** `log.patch` logs `frame written` before
`write_all_chunks`. "Hands the opening fill's frames to quinn ... all within ~5 ms" and the bound column ("the one
stream's flow-control credit (~6 MiB, Chromium)") read write starts: P's 14 frames are 6.447 MB, above a 6 MiB (6.29 MB)
credit, so frame 13 was begun, not accepted, if the credit is 6 MiB. The bound is *theory*; say so in the table.

**m2: (d)'s pre-registered test not met as written, met in spirit.** The rule: (d) a consequence when A's extra lost
bytes fall to P's level (within 10 % of the extra bytes) in the arm that removes (f). AW's lost bytes fall to 1.09 MB,
far *below* P's 2.47, because AW also writes 5 frames fewer than P. The reading supports "lost bytes follow bytes
written ahead"; say it is read against the rule's spirit, not its letter.

**m3: (e) settled by arithmetic, not by its reading; voids decided after round 0.** (e)'s reading was the fill's delay
A − P against the extra bytes' link time; A's fill cost did not reproduce here (×0.998, ×1.032, intervals across 1), so
that reading cannot rule (e) in or out. Say "not read" rather than "not needed". The void handling was set after seeing
round 0 (7 of 10 void); it touches timings only, is disclosed, and leaves the bytes verdict untouched.

**n1**: §1's earlier gaps judged not to share the cause by *theory*, labelled so: fine, as the brief allows.

## Result
1. The theory and both rules were committed before the first counted row (17:05, 17:13:26 against 17:13:36).
2. Every median re-derived from the 100 rows with an independent script; (f)'s share 0.979 and 0.977: **the cause of A's
   extra bytes is confirmed**; (a), (b), (c) ruled out by their readings; tests pass, three mutants each fail one.
3. **B1**: under `bbr` (AB) only 69 % (J1) and 80 % (J3) of the frames written are delivered, so "every frame written
   ahead crosses" and "AB leaves the cause, its stale frames cost their link time" are contradicted by 20 of 100 visits.
   Fix rows appended: RANKED-DEEP-CAUSE-FIX, -FIX-REVIEW.
4. m1 written = writes begun; m2 (d)'s rule met in spirit only; m3 (e) not read, voids set after round 0.
5. Fixtures and limits, as the row's: one DBT volume (`dbts_b1-q8-g8`, `dbts_b1`), DEEP18 only on the userspace
   relay, one 4-vCPU container, headless Chromium, 42 of 100 visits voided for timing; nothing re-run here (rows only).
6. **For the owner, in plain prose.** When the viewer jumps, the server has already started writing the frames around
   the old position. With one stream per frame (A) it starts two more of them than the release's single stream does,
   about 0.93 MB, and with the default congestion control those two frames really do cross an 18 Mbit/s link with a
   deep queue: that is 98 % of A's extra bytes (*measured*, re-derived here). What the row got wrong is the general
   statement that such frames always cross. With `bbr` the server starts the same 16 frames, but about a third of the
   bytes never leave it: the jump's frames go first and the visit ends before the stale ones are sent. So whether stale
   frames cost anything depends on how far the sender had already pushed them into the network, not only on how many it
   started. The fix corrects that sentence and AB's line; the finding about A stands. Nothing to decide.
