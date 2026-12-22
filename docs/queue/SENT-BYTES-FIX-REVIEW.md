state: done
started: 2026-12-22 19:00 UTC
heartbeat: 2026-12-22 19:16 UTC
by: dtAyw3M6
outputs: docs/queue/SENT-BYTES-FIX-REVIEW/findings.md on claude/work-ledger; PR 658 reviewed, not merged; SENT-BYTES-FIX-TEST appended

## Plan
Blind review (§Reviews) of PR 658, `claude/sent-bytes-fix` 1ccc0726a, against SENT-BYTES-FIX's brief and Result; not merged.
1. Scope: diff against its base (`claude/sent-bytes` + `claude/jump-wait`); nothing outside the brief changed.
2. Code: `delivered_window.rs` read against quinn's BBR; its 3 tests rerun; the 3 mutants redone, plus one of my own; opt-in only, no default changed.
3. Measurement: page pushed (86b7c4009) before the counted run's commit 7a3822edc and run 51128907800; amendment ea82b86d3 also before; rows are what the page says.
4. Recompute: summary and aa_rule from `lab/sent-bytes/fix-rows/counted/`; the Result's numbers (0.59-0.61, 1.04, CPU 0.48, jump 1.24-1.29) against them.
5. Claim within fixtures; any arm below its best (bbr-bound, the pacer not built: its reason checked from the text).
6. Simpler form looked for. Blockers append fix rows + review; else "ready to merge: branch, commit".
Checked by: commands' output in findings.md under `docs/queue/SENT-BYTES-FIX-REVIEW/`.

## Resume

2026-12-22 19:07 UTC: 19:20 UTC: page before counted run checked (86b7c4009/ea82b86d3 < run at 7a3822edc); summary.md, aa/*.json, medians.md recomputed byte-identical from rows; arms' banners right; overflow counts, F/G medians match. Next: cargo test delivered_window (building), mutants, quinn source quote, findings.md under docs/queue/SENT-BYTES-FIX-REVIEW/.
2026-12-22 19:00 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: blind review of PR 658 (`claude/sent-bytes-fix` 1ccc0726a); not merged; findings `docs/queue/SENT-BYTES-FIX-REVIEW/findings.md`.
Measurement stands: page 86b7c4009 and its timeouts amendment ea82b86d3 precede counted run 51128907800 (at 7a3822edc); all 1 000 rows name ea82b86d3; arms' server banners right.
Recomputed (measured here): summary.md, every aa/*.json and medians.md byte-identical from the rows; §9's F/G medians, overflow counts (WT-delivered 0 of 20 on c40 and c150-q400) and P5 as written; no failures, every frame exact, busiest core <= 0.47.
Sources: quinn-proto 0.11.19's `send_rate.min(ack_rate)` and max filter quoted right; pacer and send check read `window()`, so the cap brakes both. Pacer-not-built reason derived and labelled.
Code right as read; no simpler form found. Tests 3 pass; server 184 (202 with lab features); comment budget ok. gate.sh stops at the WASM prerequisite here; no CI check on 1ccc0726a (m6).
Mutants: 4 killed; best-of-ten -> least and -> last round survive (B1); floor (m1) and metrics (m2) untested.
B1: the test named for "the best of ten rounds" does not test the best; a change of default rests on it. Fix row SENT-BYTES-FIX-TEST and its review appended (test, floor, m3-m5 wording).
Fixtures: as the row's: GitHub ubuntu-24.04 runners, headless Chrome, one HTJ2K series, 20 Mbit/s, 40/150 ms, tail drop or kernel tbf, 1 % loss on one form; not a phone.
For the owner, plainly: the numbers hold up — I rebuilt every table from the raw rows and got the same answer. The code change is sound, but one of its tests would still pass if the code kept the worst recent speed reading instead of the best, so a small test fix is queued before it can merge. Making it the default stays your call.
