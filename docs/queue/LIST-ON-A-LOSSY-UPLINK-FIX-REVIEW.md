state: done
started: 2026-12-31 02:54 UTC
heartbeat: 2026-12-31 03:01 UTC
by: 5e5Gd4W6
outputs: claude/work-ledger a949c62600 (findings), d7224c348d (client line); no PR

## Resume

2026-12-31 03:01 UTC: 03:20 UTC: findings pushed (a949c62600), holds, n1-n3 wording. Next: docs/lines/client.md line, ledger.py done
2026-12-31 02:57 UTC: 02:59 UTC: held.py at efd95fdcc3 rerun over b2dc42c546's rows (50000 gestures+opening, 2000 small): both outputs equal line for line. Next: page diff 484907bbbc..efd95fdcc3 against B1, m1-m4; quiche/Chromium sources; findings.md
2026-12-31 02:54 UTC: claimed. Next: the brief.

## Result

Holds. Blind, §Reviews, theory and reading, no run but the model's replay: `docs/queue/LIST-ON-A-LOSSY-UPLINK-FIX-REVIEW/findings.md` (ledger `a949c62600`).
`held.py` at `c7d1bd8a3f` rerun (seed 20261231, 50 000 gestures+opening / 2 000 SMALL over `b2dc42c546`'s kept rows): both outputs equal line for line.
B1 closed: the per-gesture table (list / today / own, mean and felt, 1 and 3 %, c725 included) recomputed from the outputs, every cell; the Answer says "more often on flicks and bursts"; §5 quotes spec §9 verbatim and ends "as built" put to the owner to accept, else the stream per list.
m1 closed: quiche `55ace91a9` read (kMinReceivedBeforeAckDecimation 100, ack every 10 retransmittable packets, min(max_ack_delay, 0.25 min_rtt)), quinn-proto 0.11.19's 1452-byte upper bound; ACK wait 14.5 / 2.8 ms recomputed. m2: Chromium's TODO quoted verbatim at `d2c5c62b4e`; wtransport's per-stream task read. m3: the dated line is in place. m4: visits, upper ends, 0.19 / 7 MB recomputed.
Nothing on the page changed outside B1 and m1–m4. Three wording minors, no fix row: n1 (§2's "three cells" omits SMALL today's moved shares; RUN r150's srtt is 209, not 237 ms), n2 ("four to seven times" is 3.5–6.9×; c725 2.2–4.4×), n3 (wtransport's 4-deep uni channel: the "does not hold the next" holds while under four headers are outstanding).
Fixtures and limits: the kept rows (dbts_b1 2.1 MB and SMALL; r40, r150, c725 emulated under `cubic-restart`); no loss on the uplink measured anywhere; quinn's packet size on the lab links not checked.
For the owner, in plain words: the fix does what was asked; the page now says a lost list costs the same wait as today but comes several times as often at the end of a flick, shows it per gesture and link, and sets it against your adoption rule. I reran its model and got the same numbers.
Owner decision (unchanged from the fix): accept the slower tail on flicks and bursts over a lossy uplink and keep the list as built, or have each list sent on its own stream ordered by its ID.
