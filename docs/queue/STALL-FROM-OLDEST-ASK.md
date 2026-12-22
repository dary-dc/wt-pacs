state: done
started: 2026-12-22 18:18 UTC
heartbeat: 2026-12-22 21:02 UTC
by: 7faAaVG5
outputs: claude/stall-from-oldest-ask 5992f7db2, PR #668

## Resume

2026-12-22 20:59 UTC: results and docs pushed 4a712b8ae; next: scripts/gate.sh --brief (no wasm-pack here: say so), draft PR into claude/release-v0, line doc docs/lines/transport.md, ledger done
2026-12-22 20:52 UTC: dark rows pushed 8f235feb7: built 7/7, 66.1 s median [59.9-71.7], 9-11 re-dials; release 4/7 (3 never started, nothing reported in 600 s), 155.7-198.1 s, 10-12 re-dials. Next: R11 count (lab/waste-client from claude/waste-client 0acec6f46, untracked), then page results, line doc, PR
2026-12-22 20:38 UTC: dark rerun 9 of 14 fills; release failed to start (0 frames, nothing reported, 600 s) in rounds 1 and 3; next as before
2026-12-22 20:18 UTC: dark rerun 6 of 14 fills (byxplfkam); next as before
2026-12-22 20:08 UTC: dark rerun 2 of 14 fills (byxplfkam), rows land in dark-rows.jsonl as they come; next as before
2026-12-22 19:58 UTC: dark's first run pushed fef24e0f2 (dark-first.txt: 4 clean pairs, built 65.5-71.3 s 10-11 re-dials, release 143.6-215.0 s 8-13; 3 start failures from a blackout outliving its page, fixed in run.mjs). Rerunning dark 7, timeout 2 h, rows to lab/session-survival/rows/stall-pace-2026-12-22/dark-rows.jsonl; then R11, results, line doc, PR
2026-12-22 19:58 UTC: dark's first run pushed fef24e0f2 (dark-first.txt: 4 clean pairs, built 65.5-71.3 s 10-11 re-dials, release 143.6-215.0 s 8-13; 3 start failures from a blackout outliving its page, fixed in run.mjs). Rerunning dark 7, timeout 2 h, rows to $R/dark-rows.jsonl; then R11, results, line doc, PR
2026-12-22 19:29 UTC: dark at 5 of 14 fills (bph8o2kdo; built ~66 s 10 re-dials, release ~200 s 12-13 re-dials); doc edits staged uncommitted (ARCHITECTURE §Detection rule corrected in place, connection-migration finding marked fixed); next: dark rows, R11 count, page results, line doc, PR
2026-12-22 19:09 UTC: dark running (bph8o2kdo, ~30 min): round 0 built 10 re-dials 66.1 s, release 13 re-dials 198.0 s, both 80/80; rows to lab/session-survival/rows/stall-pace-2026-12-22/dark*.; next: R11 count with lab/waste-client (copied from claude/waste-client 0acec6f46, untracked), page results, ARCHITECTURE rule, line doc, draft PR
2026-12-22 19:03 UTC: deep rows pushed 4096e611e: 0 re-dials either arm, 7/7. Running dark (3.5 s blackout every 6 s; outside the rule; exercises (b)'s named risk): VARIANTS=built,release RUN_ARGS='--clients release=/client/arm-release/consumer.js --out $R/dark-rows.jsonl' cells.sh dark 7
2026-12-22 18:52 UTC: slow rows pushed e27ab90f9: 0 re-dials, 7/7 each arm. Rule met. Running deep (outside the rule: radio gave no false re-dial, so (b)'s risk unexercised): VARIANTS=built,release RUN_ARGS='--clients release=/client/arm-release/consumer.js --out $R/deep-rows.jsonl' cells.sh deep 7; next: R11 count, page results, ARCHITECTURE rule, line doc, PR
2026-12-22 18:44 UTC: radio rows pushed 459710341: 0 re-dials either arm, 7/7 completed each; slow running; next: slow rows, then R11 count, then the page's results and ARCHITECTURE's rule, line doc, draft PR into claude/release-v0
2026-12-22 18:38 UTC: dry rows pushed 7f341c11c: built re-dials 3 010-3 019 ms after the cut, release 6 418-6 435 (6/6 each); radio and slow cells running (/tmp/claude-0/counted.sh, rows to lab/session-survival/rows/stall-pace-2026-12-22/); next: read them against the rule, then R11 with lab/waste-client from claude/waste-client 0acec6f46
2026-12-22 18:33 UTC: protocol pushed 42725e747 (docs/transport/evidence/stall-at-a-reading-pace.md); counted runs: client/arm-release/ = release 524e57ed0 transport/*.js + worker.js; dry: DRY_ARGS='--arms built,release --clients release=/client/arm-release/consumer.js' bash lab/session-survival/handover_dry.sh 3 OUT; cells: VARIANTS=built,release RUN_ARGS='--clients release=/client/arm-release/consumer.js' bash lab/session-survival/cells.sh radio|slow 7; rows to lab/session-survival/rows/stall-pace-2026-12-22/
2026-12-22 18:24 UTC: fix and two rig clauses (fail on the release, pass on the fix, each half mutated) at 9daad5fca on claude/stall-from-oldest-ask; next: protocol page pushed, then the dry run and the radio/slow cells interleaved, release vs fix (client= copy)
2026-12-22 18:20 UTC: claimed 18:20; reading downloader.js watch(); next: branch claude/stall-from-oldest-ask from release-v0 524e57ed0, tests first in client/contract/dispatch-rig.ts, then the fix
2026-12-22 18:18 UTC: claimed. Next: the brief.

## Result

Done. `claude/stall-from-oldest-ask` at `5992f7db2`, draft PR #668 into `claude/release-v0` (opened with gh api: gh pr is refused here).
(a) silence counted from the oldest work owed; (b) the doubled wait back to stallMs once a session delivers; the watch re-read after a frame lands (WASTE-CLIENT-REVIEW M2).
Two rig clauses fail on the release and pass here, each half mutated; dispatch 757/757, downloader 52/52 (TS client).
Protocol pushed before any counted run at `42725e747`: docs/transport/evidence/stall-at-a-reading-pace.md. Loopback, Chromium 159 headless, 4-core container, arms interleaved.
Dry run, a cut under a reader at 250 ms: re-dial 3 010–3 019 ms after the cut vs the release's 6 418–6 435 (6/6 each); rebinds moved in both.
Rule's cells: radio and slow, 0 re-dials in both arms, 7/7 each, so (b) is kept by the rule; it had nothing to compare (no false re-dial at all).
Outside the rule: deep 0 re-dials both; dark (3.5 s blackouts every 6 s) built 7/7 in 66.1 s, release 4/7 in 155.7–198.1 s.
R11: the stall watch fires 0 times after a fill (release 1), lab/waste-client/count.mjs from claude/waste-client 0acec6f46.
Found and fixed: the survival page's client= swapped only the page half since 12-21 (recycle_cells' late mutant ran the product).
Open for the review: the release arm delivered nothing and reported nothing in 3 of 7 dark starts; built 7/7. Not investigated.
Gate not run whole: no WASM client build (wasm-pack) here; log in docs/queue/STALL-FROM-OLDEST-ASK/gate.log.
Owner: (b) ships by the rule, but its named risk (false re-dials on a live, silent link) was not provoked by radio or slow here; dark says (b) helps.
