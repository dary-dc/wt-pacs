state: done
started: 2026-12-24 21:17 UTC
heartbeat: 2026-12-24 21:23 UTC
by: Ed6bKpw2
outputs: docs/queue/ZERO-RTT-ARM-REVIEW/findings.md at 185ef2390; ZERO-RTT-AT-OPEN appended; no branch or PR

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

**No blocker: ZERO-RTT-ARM's verdict (no 0-RTT arm for N, nothing built) holds for N**; not merged (nothing to merge). Findings: `docs/queue/ZERO-RTT-ARM-REVIEW/findings.md`.
Checked (*source*, read, nothing run): both quotes verbatim at `985f1eb9a` (decision §3, untouched by its review) and `d90d0e217` (`reconnect-0rtt` §(e)); the server refuses 0-RTT today (wtransport 0.7.2 sets nothing, so rustls 0.23.46's `max_early_data_size: 0` holds; `bloom` not in `Cargo.lock`); the rustls and quinn lines `reconnect-0rtt` quotes, at their lines in the published crates; 2–8 % recomputed.
Replay, attacked first: a ticket's early data runs once per process (`take`), so a read at most twice; one accepted replay of `stream_frames` can read up to quinn's 10 MB send window of frames and hold them to the 30 s handshake timeout, more than decision §3's "a disk read" (m1), but no more than any dial on the native ALPN can cause, which has no credential and no write (*theory*).
M1: "neither case is N's" is wrong for arm `F`, which re-dials with a frame owed; the verdict stands on that case's own ≈ 0 (frames ≫ the 3.3 KB budget, no token valid for the new address, a quiet server).
M2: decision §3 omits the open on a network used before, where 0-RTT with an address token gives one `R` (33–111 ms, *derived*) for any frame; "earn nothing to keep" is N's scope only. ZERO-RTT-AT-OPEN and its review appended (theory on the decision page, after NATIVE-TRANSPORT-DECISION-FIX-REVIEW); m2 (table says two server changes, §3 three), n1 (2–8 % is Wi-Fi lost's; 1.2–3.4 % mobile to Wi-Fi) folded in.
Fixtures: none run; the 2026-12-10 single-phone rows' arithmetic on a quiet server. No output branch, PR or line-doc change.
For the owner: the sitting rightly skips 0-RTT. Reopening the app at home might show the first picture a round trip sooner; a theory row writes that into the decision page for you to judge.
