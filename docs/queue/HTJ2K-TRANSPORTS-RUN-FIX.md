state: done
started: 2026-12-22 06:23 UTC
heartbeat: 2026-12-22 06:27 UTC
by: FHzstP2H
outputs: claude/htj2k-transports 3f1c108eb, PR 603 (draft, not merged)

## Resume

2026-12-22 06:27 UTC: 3f1c108eb pushed on claude/htj2k-transports (B1, m1-m7); overflow.py on the ledger; next: gate --quick --no-browser, PR 603 body, done
2026-12-22 06:25 UTC: claimed; recomputed ratios (review's recompute.py) and the overflow table (own script, to be committed under docs/queue/HTJ2K-TRANSPORTS-RUN-FIX/); next: edit §11, design.md, lines/transport.md on claude/htj2k-transports
2026-12-22 06:23 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: B1 and m1-m7 amended on `claude/htj2k-transports` at `3f1c108eb` (PR 603, draft, not merged), docs only, no rerun; three files: the evidence page, `docs/transport/design.md`, `docs/lines/transport.md`.
B1: §11 gains the server->client overflow per arm and form, recomputed by this row's own `overflow.py` (here): at 150 ms 98-100 % of QUIC visits overflow > 5 000 packets, median share 0.48-0.52, TCP arms 0-2 %, 0.022-0.029; at 40 ms QUIC 15-60 %, TCP none; no client->server overflow. F, G and J say which cells the two senders may explain (theory); WT against H3 is one sender. *What it does not say*, the plain words and `design.md`'s line carry it; `design.md` *Open* gains "quinn's `bbr` or the relay", its options, what decides it.
m1: every figure the findings name corrected from the review's `recompute.py` (0 mismatches) and my rerun; also design.md's HTTP/2 F ×1.02 -> ×1.01 (rows: 1.014). The c40 WT J with/without overflow is 2.22/1.80 s by my >5 000 threshold (review: 2.24).
m2 theory labels; m3 head, §10 before §11, "Nothing has been run yet" replaced; m4 row name out of the line doc; m5 "WT and H3 fill fastest"; m6 the amendment's three readings named, strict reading recomputed: no verdict changes; m7 the 20 jobs ran at once.
Outcome C unchanged on every lossy form. Checks: `check_links.py` the same 3 pre-existing unresolved links; `gate.sh --quick --no-browser` cannot run here (the WASM client's built package missing; `gate.log` here); no gate run on the branch.
Next: HTJ2K-TRANSPORTS-RUN-FIX-REVIEW.
