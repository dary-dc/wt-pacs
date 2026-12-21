state: done
started: 2026-12-21 20:59 UTC
heartbeat: 2026-12-21 21:03 UTC
by: ZvY75ENj
outputs: claude/network-change-ranking 9d4232fae, PR 594

## Resume

2026-12-21 21:03 UTC: 21:20 findings closed in 9d4232fae (pushed). Next: gate --quick --no-browser, PR 594 body, done
2026-12-21 21:01 UTC: 21:12 sources re-fetched (S1 c1c43e964068, S2 459c9023550d); B2 search: no second readable Wi-Fi/cellular rate (CNSM'16 403; ICNP'17/TNET'18 instabilities paper: IEEE 202 page, ResearchGate 403). Next: rewrite docs/transport/evidence/network-change-ranking.md closing B1-n3, push
2026-12-21 21:00 UTC: 21:03 claimed; branch claude/network-change-ranking at e25edf82a checked out. Next: re-fetch S2 (B1) and S1 Table 2 (M1), search a second Wi-Fi/cellular rate source (B2), then edit docs/transport/evidence/network-change-ranking.md
2026-12-21 20:59 UTC: claimed. Next: the brief.

## Result

Done 12-21: every finding of `docs/queue/NETWORK-CHANGE-RANKING-REVIEW/findings.md` closed in `docs/transport/evidence/network-change-ranking.md` on `claude/network-change-ranking` (9d4232fae), each in its §Corrections; PR 594's body and `docs/lines/transport.md` updated; sources only, nothing run, not merged.
B1: S2 re-fetched (sha256 459c9023550d) and quoted: "70.8% cellular failures last for less than 30 seconds", max 25.5 h "in remote regions"; rank 3, the cost table, §4 item 3, the short answer and the plain words now lead with the under-30 s majority (the session can outlive it if the client does not re-dial in vain).
B2: no second readable Wi-Fi/mobile switch rate (CNSM'16 still 403; ICNP'17 instabilities paper: no text, copy 403; no vendor or operator figure); ranks 1 and 2 by wait only, the 1.3/h out of every table and the plain words, an owner question added.
M1: rank 5 is down to 3G only (5.84%, ~4.2 a smartphone a day, 95th 1087 ms; 2G 0.001%). M2: reading-pause claims corrected by the idle-sessions ADR (Chromium's 15 s ping, measured; not leaned on).
m1 88.28% -> ~63 a smartphone a day; m2 address "no while suspended, maybe after teardown (theory)"; m3 carrier rows split (6, 6b); n1 244 days; n2 one basis; n3 named.
Fixtures: other populations (40M devices one European operator 2024; 70M Android phones one vendor 2020); waits from the 2026-12-10 single-phone rows and the lab relay.
Gate: --quick --no-browser stops at prerequisites (no built WASM client in this container); two Markdown files; CI is the check.
For the owner: the Wi-Fi pair still matters most per event, but how often readers meet it is unknown until someone reads the 2016 paper; most mobile outages are short enough that the connection can survive them if the viewer does not give up early.
Owner decision: fetch the CNSM 2016 PDF (doi 10.1109/CNSM.2016.7818434) so ranks 1 and 2 get a rate.
