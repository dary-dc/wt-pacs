state: started
started: 2026-12-30 22:00 UTC
heartbeat: 2026-12-30 22:06 UTC
by: cSmnXXTM
outputs: (none yet)

## Plan

Blind (this session wrote none of LIST-UNDER-WAY-LIMIT, its review or its fix). Second round: ends "holds" or blocked for the owner. Against the brief and the findings' words:
1. B1: read quinn-proto 0.11.19 from crates.io (send_buffer.rs, streams/send.rs, state.rs) against the model's new `Quic.room()`; the §1 quotes checked verbatim; the loss holes and reset path read; the piece writer's arm read against `link.rs:305`.
2. Predictions pushed before the rows: `016b72471` before the first commit of `under-way-window.jsonl`; §7 unchanged since.
3. Rows recomputed: rerun a few slices byte for byte at `c07d78497`; the reader script's counts (idle 166-199 of 812, S+p2MB 0 outside loss, c725 stops 400/337/217 vs 739/563/274) recomputed from the jsonl; §4's 2 842 rows.
4. Mutants: the segment count's two named mutants rerun, one of my own (free on partial ack).
5. B2, m1-m3 checked by their fix words; nothing outside the brief changed (diff fd01909a5..c07d78497); gate log read; line doc size.
Findings in docs/queue/LIST-UNDER-WAY-LIMIT-FIX-REVIEW/findings.md on the ledger. Not merged.

## Resume

2026-12-30 22:06 UTC: 22:35 counts recomputed (under-way-window.txt identical; own script agrees, stops, loss sums); mutants: holes-ignored 0/12 as page; free-at-prefix killed 13/13 (page says 7/13, its form not committed); reset clause never reached. Next: B2/m1-m3 wording, diff outside brief, findings
2026-12-30 22:05 UTC: 22:20 quinn-proto 0.11.19 read: model count matches buffered(); 4 slices rerun byte for byte (2080 rows). Found: 40 identical stray N.args.jsonl (11 MB) committed in 45d0365a3. Next: under_way_window.py recompute, own idle counts, mutants
2026-12-30 22:01 UTC: 22:05 plan pushed. Next: read diff fd01909a5..c07d78497, quinn-proto 0.11.19 source, rerun slices
2026-12-30 22:00 UTC: claimed. Next: the brief.

## Result
