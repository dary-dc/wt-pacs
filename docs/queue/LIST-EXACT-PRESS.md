state: done
started: 2027-01-02 12:57 UTC
heartbeat: 2027-01-02 14:53 UTC
by: 9YrVN7NW
outputs: claude/list-exact-press 15b5d0e30f, PR 1122 (draft); docs/queue/LIST-EXACT-PRESS/page.md

## Plan

*Decided:* the trial's rig, arms (T, L6, L2), rule and pilot unchanged; only the fixture and the press cells are new; nothing merged.
1. **The pair.** `scripts/demo-series.sh` on the public `dbts_b1` (its exact HTJ2K series and its AV1 view at Q 8), the
   repository's ingest at its pins; if the fetch or the coders' build cannot run here, the same ingest on a generated
   series (`ingest_coded.py` from a written volume), its limits named. Checked by `scripts/pair-check.mjs` and the page
   opening the pair in headless Chromium with the press landing the exact frame (byte-compared with the exact bundle).
2. **The cells.** PRESS (at rest: fill done, the press on the frame in view) and PRESS-FILL (the press during the
   opening fill), added to the rig's `CELLS`; judged: press to the exact frame shown. Each new check mutated.
3. **Theory first:** predictions from the list's theory page, pushed before any counted row.
4. **Run** on r40, c55, c725 only: pilot 2 rounds, the trial's n rule, counted rounds interleaved, rows pushed as they
   land; the host's lateness rule as the trial's. Then the page, the verdict with its scope, plain prose, draft PR.
*Simplest first:* the real ingest on public data; a generated series only if it cannot run (and said so).

## Resume

2027-01-02 14:39 UTC: 14:39: counted rounds 0-5 pushed (c7a7a583c4); round 6 running, ends ~14:50. If killed: drop the partial round, rerun FIRST=6 RUNS=1. Then: analysis, §4, verdict, plain prose, line doc, PR.
2027-01-02 14:20 UTC: 14:20: counted rounds 0-3 pushed (5473a91fc8); rounds 4-6 running, ends ~14:50. If killed: drop the partial round, rerun from it with FIRST=k RUNS=7-k. Then: analysis, §4, verdict, plain prose, line doc, PR.
2027-01-02 14:02 UTC: 14:02: counted rounds 0-1 pushed (64f637e035); rounds 2-6 running (FIRST=0 RUNS=7 via setsid), ends ~15:00. If killed: drop the partial round, rerun from it with FIRST=k RUNS=7-k. Then: analysis, §4, verdict, plain prose, line doc, PR.
2027-01-02 13:48 UTC: 13:48: counted round 0 pushed (7b57904031); rounds 1-6 running (FIRST=0 RUNS=7 via setsid). If killed: drop the partial round, rerun from it with FIRST=k RUNS=7-k. Then: analysis, §4, verdict, plain prose, line doc, PR.
2027-01-02 13:37 UTC: 13:37: pilot pushed (0e8880767c), asks 7 rounds. Counted rounds 0-6 running via setsid against-today.sh (PAIR=scratchpad/pair, FIRST=0 RUNS=7 LINKS=r40,c725,c55) into rows/exact-press.jsonl, ~10 min a round. If killed: drop the partial round's rows, rerun from that round. Then: against_today.py, §4 results, verdict, plain prose, line doc, PR into claude/ordered-list-only-trial.
2027-01-02 13:16 UTC: 13:16: protocol and predictions pushed (27f35b581b; ledger page.md). Pilot rounds 100-101 running via setsid against-today.sh PAIR=scratchpad/pair VIEW=dbts_b1-q8-g8 LINKS=r40,c725,c55 into rows/exact-press-pilot.jsonl. Next: against_today.py --visits, after-pilot paragraph, counted rounds from 0.
2027-01-02 13:05 UTC: 13:25: rig's PRESS and PRESS-FILL cells on --root pushed (c1b30b7443 and next); the pair's exact and q8-g1 built, q8-g8 building; T built, L building. Next: smoke run, theory section, pilot.
2027-01-02 13:00 UTC: 12:57-13:15: plan pushed; building the pair (scripts/demo-series.sh into scratchpad/pair, dbts_b1) and T's server (8f4e57e668 worktree). Next: L's build (this branch, lab-levers), the rig's press cells on --root, theory, pilot.
2027-01-02 12:57 UTC: claimed. Next: the brief.

## Result

**Done 2027-01-02.** Draft PR 1122 (`claude/list-exact-press` 15b5d0e30f into `claude/ordered-list-only-trial`, not merged). Page: `docs/queue/LIST-EXACT-PRESS/page.md`.
* The pair: `scripts/demo-series.sh` on the public `dbts_b1` (exact HTJ2K, 2.11 MB a frame; AV1 view Q 8 G 8), repository ingest at its pins, pair-check passed. The rig has `PAIR`/`VIEW` (`--root`) and the PRESS and PRESS-FILL cells, timed from `l` to *✓ Lossless*. Node and Chromium are pinned to cores 0–2: unpinned, the real decoders made all 6 smoke visits VOID.
* Theory was pushed before any counted row. Pilot of 2 rounds; it asked for 7 counted rounds, 126 visits. VOID r40 0/42, c725 2/42, c55 0/42. 124 of 124 presses were exact.
* **Measured.** At rest it is the same in every arm: r40 ~1.0 s, c725 0.30 s, c55 0.33 s. During the fill at r40: L2 − T +102 ms [+78, +116], L6 − T +182 ms [+113, +300], L6 − L2 +56 ms [+7, +211]. On c725 and c55, the same within the spread (±0.05–0.09 s).
* **Derived:** at r40, L6 had one more view frame (0.45 MB) ahead of the exact frame. Theory's bound of 0.24 s held for the medians. "W does not bind at r40" is refuted; the cause is not measured.
* Limits: one series, the press on frame 0 only, simulated links through one relay, one 4-core container, `bbr-bound` only, no phone. W 4 MiB was not run.
* Gate: local `gate.sh --quick --no-browser` stops at prerequisites (no WASM toolchain, none installed), as earlier rows' did. No CI runs on this base. comment_budget ok. Line doc under its 12 288-byte bound.
For the owner: a lossless press on a loaded picture is as fast with lists as today. Pressed while the first pictures still arrive on a slow link, it waits 0.1 s (2 MiB) to 0.18 s (6 MiB) longer. Today the exact picture jumps ahead of pictures already being sent; lists let those finish first. This is one more cost for your lists-only decision.
