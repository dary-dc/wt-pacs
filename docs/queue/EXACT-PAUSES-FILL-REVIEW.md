state: done
started: 2026-12-23 01:22 UTC
heartbeat: 2026-12-23 01:28 UTC
by: yrX8bT5Y
outputs: claude/exact-pauses-fill-review, cd686c6be, PR 695; docs/queue/EXACT-PAUSES-FILL-REVIEW/findings.md

## Plan

Blind review of EXACT-PAUSES-FILL (PR 694, `claude/exact-pauses-fill` `c79063c68`) by §Reviews of `docs/queue-measure-2026-12-22.md`; this session wrote none of it.
1. Page before run: the page's commit time against the first counted row's time and the run log's start.
2. Rows: what the page says (arms, cells, rounds, Williams order, misses), counted from the raw jsonl.
3. Recompute: the result's medians and intervals from the rows with the page's own summary script, and once independently.
4. Scope: each claim inside the fixtures (one container, headless Chromium, software decode, relay forms, no phone, no host).
5. Arms at their best: P, B, R, P′ as built against exact-behind-fill §5 and §8; P's "bytes twice" from the resume as built.
6. Code: tests run, two mutants redone, diff stays inside the brief, simpler form looked for.
Ends "ready to merge: branch, commit" or blockers with their fix rows appended. Nothing merged (the row's table line).

## Resume

2026-12-23 01:26 UTC: 02:10: claims recomputed independently (own bootstrap, seed 7) and agree; check_links' 3 unresolved identical on release-v0; findings so far minor (an against-P CLEAN figure is against REL; one PR visit pressed 787 ms late unreported); next: findings file, simpler form, result
2026-12-23 01:25 UTC: 01:55: tests green (ts run, downloader, controller 80/80); 4 mutants redone, each fails its test (step held, no resume, controller no unpause, later head not stopped); next: page vs rule, scope, arms at best, diff scope
2026-12-23 01:24 UTC: 01:40: page pushed 22:25:20 before first counted visit 22:30:16 (GitHub activity); rows 1120 = 112 cells x 10, Williams prev chain consistent, 0 void/err; both summaries recomputed byte-identical; next: tests, mutants, page claims vs rule, arms at best
2026-12-23 01:22 UTC: claimed. Next: the brief.

## Result

Blind review of EXACT-PAUSES-FILL (`claude/exact-pauses-fill` `c79063c68`, PR 694): **no blocker**. Findings: `docs/queue/EXACT-PAUSES-FILL-REVIEW/findings.md`.
Page pushed 22:25:20 UTC, first counted visit 22:30:16 (GitHub's activity; measured); nothing ran changed after it.
Rows as the page says: 1 120 = 112 cells × 10 rounds, Williams order, 0 miss, 0 void; both summaries rerun byte-identical, nine headline cells recomputed independently and agreeing.
Tests green; four mutants redone, each fails its test; client changes behind the lab key; check_links' 3 unresolved links are the same on `claude/release-v0`.
Arms at their best: P's press verdict holds against a better resume (the resume runs after the exact frame lands; read); P's refill cost is an upper bound.
Minor m1-m3 corrected in place on `claude/exact-pauses-fill-review` `cd686c6be`, draft PR 695: an against-P figure that was against the release, one late press unreported, "jumps faster" overstated (ties on three nearby forms).
Fixtures, as the page: `dbts_b1-q8-g8`, one 4-vCPU container, headless Chromium with software decode, the relay's four forms; no phone, no host cell.
Ready to merge: `claude/exact-pauses-fill-review`, `cd686c6be` (`c79063c68` and the three corrections). Not merged.
For the owner: the measurement is sound and its numbers come back the same from its rows. Pausing the download alone does
not bring the lossless picture sooner; pausing it and cancelling what is already on the way does, by about 1.3 s on a lossy
link and 0.8 s on a deep-buffered one, with jumps as fast or faster, at about 0.7 s more to finish the download and about
4.5 MB sent twice a press. Your decision stands as the page puts it: adopt P with R, or keep the release.
