state: done
started: 2026-12-26 04:27 UTC
heartbeat: 2026-12-26 04:34 UTC
by: 6M7vAKoM
outputs: docs/queue/LINKS-FROM-RECORDINGS-REVIEW/findings.md on claude/work-ledger 440b3f051; reviewed claude/links-from-recordings 09bd9a1b3, PR 962, not merged

## Plan

Blind review (§Reviews of docs/queue-measure-2026-12-22.md) of claude/links-from-recordings 09bd9a1b3, PR 962, against its brief and plan.
1. Protocol pushed before the first counted run: 74157dd66's page vs the rows' timestamps and the commit that adds them.
2. Rows are what the page says; recompute every quoted number (relay check pass counts, p99 lateness, the 0.84x and 36 %) from rows and scripts.
3. Sources: each quoted line checked against its source (licence, year, what was recorded); claims stay inside fixtures (4-core container).
4. Code: run the scripts' own checks, mutate one per script, look for the simpler form; nothing outside the brief changed.
5. Brief coverage: five behaviours, at most six, busy Wi-Fi missing handled per brief (synthetic or why not); relay delivers each recording's rate.
6. Findings file docs/queue/LINKS-FROM-RECORDINGS-REVIEW/findings.md; blockers append FIX and FIX-REVIEW rows to the queue file. Not merged.

## Resume

2026-12-26 04:33 UTC: 04:50 sources verified (licences, CellReplay quotes, Raca README); segments and the 5G/LTE stats reproduced; mutants: relay_check passes a 50 ms-shifted delivery (B2), the 2x-fall base rate 14% unreported (B1). Next: gate on 09bd9a1b3 in /tmp/wt-rev, findings file, fix rows
2026-12-26 04:29 UTC: 04:40 read the page, code and rows at 09bd9a1b3; table recomputed from rows (matches). Next: fetch.sh in /tmp/wt-rev, rerun segments.py and rate_log_steps.py, mutate, findings in docs/queue/LINKS-FROM-RECORDINGS-REVIEW/findings.md
2026-12-26 04:27 UTC: claimed. Next: the brief.

## Result

done 2026-12-26: blind review of `claude/links-from-recordings` 09bd9a1b3 (PR 962): two blockers, not ready to merge; findings in `docs/queue/LINKS-FROM-RECORDINGS-REVIEW/findings.md`; LINKS-FROM-RECORDINGS-FIX and its review appended.
Right: protocol (74157dd66, 04:00) before the rows (03369833e, 04:16); every relay-table cell recomputed from the 24 rows; segments.py and the 5G/LTE p10/p50/p90 reproduced from the fetched bytes (SHA-256s match); licences and every CellReplay and dataset quote found verbatim; brief met (five, no controller judged, busy Wi-Fi's absence said).
B1: the 2× fall after 5G → LTE (36 %) given without its base rate (14 % of ordinary seconds, M) or the reverse change (LTE → 5G 35 %); a mode change either way makes a fall ~2.5× likelier, the opposite of the headline's and plain prose's reading.
B2: `relay_check.py` passes on the total, not per 100 ms bin as the page says; a 50 ms-shifted mutant passes (worst bin 208). W3, W4, C50 hold either way; C100 is 1 of 3 per bin, not 2; the 50–100 Mbit/s ceiling stands.
m1 the run's stated time (04:30–04:50) is after the row ended; m2 `lte-driving-2013` names a 2012 recording.
Gate: stops at prerequisites here (WASM package); by hand on the tree merged onto release-v0 2c2fc1849: comment budget, line docs, links (base's 3), personal paths pass. CI: gate (lab), parts, deploy green; gate (product) still running.
In plain words: the recordings are the right ones and the numbers are honest, but two readings go too far — switching between 5G and LTE does make drops more likely, and the replay check would wave through a link imitator that is late in bursts. Both are small fixes.
