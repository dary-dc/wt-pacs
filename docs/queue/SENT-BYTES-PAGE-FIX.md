state: done
started: 2026-12-22 17:16 UTC
heartbeat: 2026-12-22 17:18 UTC
by: GQvYXUqc
outputs: claude/sent-bytes, ff95d10b7, PR 633

## Resume

2026-12-22 17:18 UTC: page and design.md fixed at 035aba7bd, test at 6244e0fcd; next: line doc, PR 633 body, done
2026-12-22 17:17 UTC: m6 test pushed (mutant killed); next: page §9 corrections (B1, M1, m1-m5) and design.md's bbr option, on claude/sent-bytes
2026-12-22 17:16 UTC: claimed. Next: the brief.

## Result

Done. SENT-BYTES-REVIEW's B1, M1, m1 to m6 closed on `claude/sent-bytes` (PR 633 updated, body appended), docs and one test, no new run; §1–§8 unchanged.
* B1: `design.md`'s `bbr` option now states the 40 ms overflow as measured (4–6 of 20 QUIC visits an arm up to 2.1 × what crosses, no TCP visit; `exact-frames-under-loss.md` §11's clean `c40` rows) in place of "none at 40 ms"; `sent-bytes.md` §9 gets a dated correction of §1's, §3's and the scope's 40 ms reading, saying §3's 2 × BDP theory misses those visits. Recomputed here from `lab/htj2k-transports/rows/counted/c40-run-*.jsonl` (plain, offered ÷ crossed > 1.001): WT 6/20 max 2.00, WT′ 5/20 2.09, H3 4/20 2.06, WS and H2 0/20 — the review's counts.
* M1: P7 reads refuted, favourably.
* m1: `c150-kernel` WT-bound resent 0.08 (median 0.0846, recomputed). m2: §9 says the kernel count uses `segs_out` (largest count-check gap recomputed: 0.0035 % quinn, 0.0022 % WS). m3: headers stated as the remainder, carrying lost packets' 28 B. m4: pacing rate per form (59.5 / 38.9 / 20.4 Mbit/s, recomputed). m5: "the reader's browser".
* m6: `checks.test.mjs` test "the relay's offered bytes include its random losses"; 24 pass; mutant (lost term dropped) fails it.
* Comment budget ok. Gate not run (container lacks the WASM package, as the row and review found); no product code changed.
Commits: 6244e0fcd (test), 035aba7bd (page, design.md), ff95d10b7 (line doc). Next: SENT-BYTES-PAGE-FIX-REVIEW.
