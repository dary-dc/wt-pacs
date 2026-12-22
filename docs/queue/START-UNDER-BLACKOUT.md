state: done
started: 2026-12-22 21:46 UTC
heartbeat: 2026-12-22 22:59 UTC
by: NkjNTtuT
outputs: claude/start-under-blackout, b8436ca0f, PR #681

## Resume

2026-12-22 22:58 UTC: results pushed (c381383ef). Next: gate --quick, line doc, draft PR into claude/release-v0, fix row for the stall page's '5 of 13 hung' line, done.
2026-12-22 22:37 UTC: cell 2 done (e5bfdf08f): release 3/3 completed 132-150 s, stall 3/3 65-72 s; no unfinished page. Running 4 more dark rounds (outside the protocol, labelled) → dark-more*. Then results, line doc, PR.
2026-12-22 22:26 UTC: cell 1 done and pushed (7e0885f13): release 0/7, stall 0/7 'Opening handshake failed.', built 7/7 in 2 dials. Running cell 2: dark 3 rounds release,stall --timeout 300000 → rows/start-blackout-2026-12-22/dark*. Next: results into the evidence page, ARCHITECTURE.md §A dial that never settles, line doc, draft PR into claude/release-v0.
2026-12-22 22:07 UTC: protocol pushed at d37c621ef (docs/transport/evidence/start-under-a-blackout.md). Running cell 1: PAST="release=524e57ed0 stall=1b9e2b0a3" VARIANTS=release,stall,built cells.sh dark-start 7 → lab/session-survival/rows/start-blackout-2026-12-22/. Next: cell 2 (dark 3, --timeout 300000, release,stall), results, ARCHITECTURE.md rule, line doc, PR.
2026-12-22 22:07 UTC: fix at ac49f77db: firstDial retries every failure (clause aFailedFirstDialIsTriedAsARedialIs failed first, 2 mutants caught; dispatch 756/756, downloader 52/52 ts; wasm rigs not run here: no wasm-pack). Release 'hang' = rig misreport: unfinished page counted 0 delivered (run.mjs fixed). Next: pre-register protocol page in docs/transport/evidence, push, then counted dark-start (release,stall,fixed) and dark (release,stall) runs.
2026-12-22 21:59 UTC: rig on branch at eada90068: past_client.sh, dark-start cell, dev-server --transport fix (first run rewrote the cell's file to :4433). dark-start smoke: BOTH arms fail at once 'Opening handshake failed.' (Chromium QUIC_NETWORK_IDLE_TIMEOUT 4 s pre-handshake), firstDial retries only DialTimeoutError. Running: dark 3 rounds DEBUG smoke to see release's silent hang. Next: firstDial retries a dial the server never answered; downloader test failing first.
2026-12-22 21:47 UTC: claimed; branch claude/start-under-blackout at release tip 524e57ed0 (no commits yet). Next: rig — arms written by a script (lab/session-survival/arm_from.sh REV NAME), --blink-at 0 poking before the first dial, a dark-start cell; then reproduce release (524e57ed0) vs stall-from-oldest-ask tip 1b9e2b0a3, interleaved.
2026-12-22 21:46 UTC: claimed. Next: the brief.

## Result

Done. Draft PR #681 (`claude/start-under-blackout` into `claude/release-v0`, tip b8436ca0f); page `docs/transport/evidence/start-under-a-blackout.md`, protocol pushed at d37c621ef before the first counted run.
Failure to start: the product's, in both 524e57ed0 and 1b9e2b0a3. Chromium ends a first dial that hears nothing for 4 s with "Opening handshake failed.", like a refusal, and `firstDial` retried only its own DialTimeoutError. Fix: a first dial is tried as a re-dial is (tries dials, 1 s apart). Measured, `dark-start` (a 3.5 s blackout over the first dial), 7 rounds interleaved: both old arms failed to start 7 of 7, the fix started 7 of 7 in 2 dials.
Clause aFailedFirstDialIsTriedAsARedialIs failed first; a one-try-too-many mutant is caught. dispatch ts 756/756, downloader ts 52/52, node tests, type-check, comment budget green; the full gate not run here (no wasm-pack for the WASM build): CI's.
Silent "hang": the rig's. run.mjs printed a page its timeout ended as "0/80 delivered"; two such release pages had 56 and 72 frames (dark, 4 rounds added after the protocol's 3 showed none). Fixed in run.mjs; also the dev server now serves the cell's own transport file, and past_client.sh writes arms.
Fixtures: loopback, link_impair.py drop mode, headless Chromium, one 4-core container; behaviour and order only.
Appended STALL-PAGE-HANG-FIX and its review: the stall page's "5 of 13 hung" counts done:false rows as hangs.
For the owner: a viewer opened during a few seconds of total silence used to give up for good; it now retries and loaded every time. The trade: a server that truly refuses is reported about 4 s later than before (ARCHITECTURE.md's rule changed in place) — yours to accept or reverse.
