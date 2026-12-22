state: done
started: 2026-12-22 20:11 UTC
heartbeat: 2026-12-22 20:16 UTC
by: J9EsndNw
outputs: review of PR 663 at 7183d705a; findings docs/queue/RETURN-SEEN-WAIT-REVIEW/findings.md; RETURN-SEEN-WAIT-FIX appended

## Plan

Decided: PR 663 (`claude/return-seen-wait` 7183d705a) against its brief, blind (this session wrote none of it).
1. Page before rows: the page and rig commit (0f3f0baf4) precede every diagnosis row; §5's pre-registration (c68934fb1) precedes every fix row (smoke excluded).
2. Diagnosis from the logs: recompute the split from `rows/diag.jsonl` with `split.py`; check H1 refuted / H2 claim against stamps.
3. Summary recomputed: `summary.py` on `rows/fix.jsonl` against `fix-summary.txt` and §6; apply the §5 rule by hand.
4. Test mutated: run `downloader.test.mjs` on parent and fix; redo the 3 mutants and add one of my own.
5. Code: nothing outside the brief, simpler form looked for; claims stay in the fixtures; any arm below its best.
Checked by: each step's commands and outputs in `docs/queue/RETURN-SEEN-WAIT-REVIEW/findings.md`.

## Resume

2026-12-22 20:14 UTC: test passes on 7183d705a, fails on parent; mutants M1-M3 redone + 2 own (no left check, no promote pump) all killed; diag split recomputed from raw stamps: round 2 D had 31-33 decoding 429 ms of its 559 ms return, page §4 says one or none (m1); next: gate --quick, findings.md, fix rows
2026-12-22 20:12 UTC: page before rows confirmed by GitHub push times (page 18:52:35 < smoke 19:10; §5 19:22:17 < fix-smoke 19:22:32); split.py and summary.py outputs reproduce; independent recompute matches; next: test + mutants on branch review-rsw (node client/transport/downloader.test.mjs)
2026-12-22 20:11 UTC: claimed. Next: the brief.

## Result

Done. Reviewed PR 663 (claude/return-seen-wait 7183d705a) blind; findings: docs/queue/RETURN-SEEN-WAIT-REVIEW/findings.md.
No blocker in the work: page pushed 18:52:35 before the first row (19:10), §5 pre-registered 19:22:17 before the fix's smoke (19:22:32), by GitHub's push log; split.py and summary.py reproduce their files byte for byte and an independent recompute gives the same medians, void and Fisher p 0.61; rounds interleaved.
Diagnosis from the raw stamps holds (D's waits order with old-run decode overlap, Spearman 0.94 over 6, derived; DW none), with m1: round 2 had frames 31-33 decoding through 429 ms of its 559 ms return, not "one or none"; m2: paint 30 to 94, not 28; m3: SIL30's slow mode "the same in all three arms" is unmeasured.
Test: passes on the branch, fails on the parent; the author's three mutants and two of this review's (left-check dropped, promote's pump dropped) all fail.
Not ready to merge as a product change: the change failed its own pre-registered rule (SIL30 +338 vs 148; SCROLL +38 vs 35). RETURN-SEEN-WAIT-FIX (m1-m3, a 16-round mode-count run of SCROLL, SIL30, RETURN, pre-registered) and its review appended.
Gate: --quick stops at prerequisites (transport wasm unbuilt, wasm-pack absent, not installed); by hand comment budget ok, cache/consumer/downloader tests pass, the 3 unresolved links are release-v0's own. No line doc touched: this row has no branch of its own; the fix row updates docs/lines/client.md.
Fixtures: the author's rows only (dbts_b1-q8-g8, 20 Mbit/s 40 ms relay, 4-core container, software AV1, headless Chromium, no phone); no visit run here.
For the owner, plainly: the work checks out and the slow return's cause is real, but the fix made another case look worse, probably by chance; by its own rule it waits for the deciding run, now queued.
