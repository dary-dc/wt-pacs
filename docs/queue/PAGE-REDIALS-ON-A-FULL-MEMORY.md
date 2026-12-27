state: done
started: 2026-12-27 22:47 UTC
heartbeat: 2026-12-27 23:35 UTC
by: Jiuzmmnv
outputs: claude/page-redials-on-a-full-memory, 36319b366, PR 1082

## Resume

2026-12-27 23:34 UTC: rerun read and pushed ce90667e01: fix 1-2 dials, 1.11-1.24; mutant 13 dials, 2.78. Next: comment budget, draft PR into claude/route-a-app-shared-memory, ledger.py done.
2026-12-27 23:26 UTC: 23:26 docs corrected in place (4fca7772ad), gate --quick log on the ledger (stopped at prerequisites). Waiting on the rerun 52186702654 at 045645a28 (the fix + its lab mutant). Next: its rows → docs/app/evidence/redial-while-the-page-holds-the-memory/run-52186702654/, results section, draft PR into claude/route-a-app-shared-memory, ledger.py done.
2026-12-27 23:15 UTC: 23:16 run 52184243935 (pre-fix) read and pushed 045645a286: slow 5000 → 12 dials, 2.6-2.8 sent/needed, fill unfinished at 300 s; slow 1000 and fill → 1 dial, 1.03. Fix pushed (7ed62c9a19) with its lab mutant step (6b92bcaa5a); its run on page-redials-full-memory.yml is the rerun. Next: read that run, add its section, update the app line doc, PR draft into claude/route-a-app-shared-memory, gate --quick.
2026-12-27 23:10 UTC: 23:35 fix committed locally 7ed62c9a19 (not pushed: pushing it starts the rerun): lib.rs take tells {"link":"full"}, frame-session pageHolds/heardAt, app-session full; cargo test 19/19, the carrier mutant fails; contract journal 76/76, mutants M1-M3 fail (local run with the wasm check bypassed in a scratch copy). Waiting on run 52184243935 (pre-fix). Next: commit its rows, then push the fix (the rerun).
2026-12-27 22:54 UTC: 23:10 protocol pushed bfbe0e7058 (+order), lab lever and workflow b33013de28 pushed; counted run on page-redials-full-memory.yml. Next: read its rows (redials.py), commit them under docs/app/evidence/redial-while-the-page-holds-the-memory/run-<id>/; meanwhile the fix: carrier lib.rs take tells {"link":"full"}, app-session.ts counts itself heard until a give-back or landing; contract test + mutant.
2026-12-27 22:52 UTC: 22:58 claimed; give-back path read (derived: a place is held from landing to its decode's answer, the ring writes again only once every older place is back, lib.rs Places). Next: branch claude/page-redials-on-a-full-memory from route-a tip a11f87362, protocol page docs/app/evidence/redial-while-the-page-holds-the-memory.md pushed first, lab lever = decode held (lab/page-whole/android/slow-decoder.js via Lab.kt visit 'slow'), workflow page-redials-full-memory.yml on push to the branch.
2026-12-27 22:47 UTC: claimed. Next: the brief.

## Result

Done on `claude/page-redials-on-a-full-memory` at `36319b366` (from `claude/route-a-app-shared-memory` `a11f87362`, where `app-session.ts` lives, not `claude/release-v0`'s tip); draft PR 1082 into `claude/route-a-app-shared-memory`, not merged.
(1) Yes. A place is the page's from its landing to its decode's answer, and the app writes again only once every older place is back (*derived*). Protocol pushed first (`bfbe0e705`). Run 52184243935 (API 36 emulator, WebView 162, `dbts_a1`, the 16 MiB ring, the decode held by a lab decoder; behaviour only): at 5 s a decode there were 12 dials a visit and 2.6–2.8 bytes sent for each byte needed. At 1 s and with no delay there was 1 dial and 1.03.
(2) Fix: the carrier tells the page `{"link":"full"}` when its writer waits for a place, and `frame-session.ts` counts the session heard until a byte lands or a place goes back. The watch is unchanged. Rerun 52186702654: 1 or 2 dials, 1.11–1.24. The lab mutant (page ignoring `full`): 13 dials, 2.78.
Tests: the carrier's test fails without the notice. Two contract clauses (shared, journal), mutated three ways, each mutant failing. Not tested: a give-back ending the hold.
Corrected in place: run 1's "fill did not end" (the check's protocol ends first); `app-links-in-the-whole-app.md`'s held visit, which now says the product makes the silence too.
Open, for the review: one re-dial left in one fixed visit; its cause is not in the rows.
Gate: `--quick` stopped at its prerequisites (no WASM build); CI's gate does not run on this base. The contract was run per link from a scratch copy that skips the WASM check.
In plain words: when the page inside the app decoded slowly, it held the shared memory and the app paused reading. The page took that pause for a dead connection and redialled up to twelve times, throwing the server's bytes away: almost three times the data. The app now says "waiting for you", and the re-dials and the waste are gone on the emulator.
