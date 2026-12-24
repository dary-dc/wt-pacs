state: started
started: 2026-12-24 21:17 UTC
heartbeat: 2026-12-24 21:23 UTC
by: Ed6bKpw2
outputs: (none yet)

## Plan

Decided: whether ZERO-RTT-ARM's verdict (no 0-RTT arm for N, nothing built) holds. No server change was made, so the replay attack
is turned on the change the verdict declines and on decision §3's replay sentence.
(1) Every quote found verbatim at its pin (`decision.md` §3 at `985f1eb9a`, `reconnect-0rtt` §(e) at `d90d0e217`) and §3 unchanged by
its review's findings. (2) The server refuses 0-RTT today: read in `server/src` (tickets' early data, `into_0rtt`, the replay filter).
(3) Replay: what a replayed early-data read could do on this server (reads only? any state a read moves: cache, metrics, admission,
session), and whether "a disk read and at most three times its bytes" holds. (4) The derived numbers recomputed (3.3 KB budget vs
first frame, one R as 2–8 % of 1.43–2.65 s). (5) The refuter named and whether N's direction (migrate or dial ahead) is what the
decision page says. Checked by: the quotes and code lines cited with paths. Ends with fix rows or no blocker; not merged.

## Resume

2026-12-24 21:23 UTC: 22:08 UTC: findings pushed, ZERO-RTT-AT-OPEN appended; next: done.
2026-12-24 21:21 UTC: 21:55 UTC: checks done; verdict holds; M1 (arm F re-dials with a frame owed: the stated reason is wrong, the numbers right), M2 (the open with a token: R for any frame, omitted by decision §3); next: findings.md and a theory row for M2.
2026-12-24 21:20 UTC: 21:40 UTC: quotes at 985f1eb9a and d90d0e217 found verbatim; refusal today confirmed in rustls 0.23.46/wtransport 0.7.2 defaults; replay on a fill read in quinn-proto 0.11.19. Next: N's direction on the decision page, then findings.
2026-12-24 21:17 UTC: claimed. Next: the brief.

## Result
