state: done
started: 2026-12-24 05:23 UTC
heartbeat: 2026-12-24 05:54 UTC
by: s3ZiR2hP
outputs: claude/truncated-frame-owed 915c790df PR 810; claude/truncated-frame-owed-port 6204ea562; claude/truncated-frame-owed-run b97bb5ba3 (run 51518750435)

## Resume

2026-12-24 05:54 UTC: Rerun done: 6/6 painted exact once at Wi-Fi loss (b97bb5ba3 on claude/truncated-frame-owed-run); PR 810 body updated. Next: ledger.py done.
2026-12-24 05:45 UTC: Still waiting on run 51518750435 (port leg); PR 810 open. Then: artifact change-frame-port-fixed -> claude/truncated-frame-owed-run docs/app/evidence/change-with-frame-on-wire/run-51518750435-e627d6271/port/, verdict.py port, dated section.
2026-12-24 05:35 UTC: Draft PR 810 (claude/truncated-frame-owed 915c790df into claude/release-v0); gate --quick stops at prerequisites (no WASM build/wasm-pack) — named. Waiting on run 51518750435; then download artifact change-frame-port-fixed into claude/truncated-frame-owed-run docs/app/evidence/change-with-frame-on-wire/run-51518750435-e627d6271/port/, verdict.py port, dated section.
2026-12-24 05:34 UTC: Rerun pushed: claude/truncated-frame-owed-run e627d6271, run 51518750435 (app-change-frame-fixed, port 6 pairs, PORT_TREE 6204ea562). Next: gate on claude/truncated-frame-owed (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/TRUNCATED-FRAME-OWED/gate.log), draft PR into claude/release-v0; then wait on the run (gh api repos/dary-dc/wt-pacs/actions/runs/51518750435), download artifact change-frame-port-fixed, verdict.py port, evidence section.
2026-12-24 05:33 UTC: Port tree fixed: claude/truncated-frame-owed-port 6204ea562 (63d2333c8 + 1d6f2eec4 + app-session markClosed + clause; clause fails app-port/app-scheme without the line). Next: rerun branch claude/truncated-frame-owed-run off origin/claude/app-change-frame-owed, new workflow, port job only, PORT_TREE=6204ea562.
2026-12-24 05:30 UTC: a1e52e232 on claude/truncated-frame-owed: clause aCutIsTheSessionsLossOnlyAtItsEnd + downloader test aCutAtTheSessionsEndIsAskedAgain (both mutated) + CLIENTS.md. Next: port tree fix branch claude/truncated-frame-owed-port from 63d2333c8 (markClosed + app-session), then rerun branch claude/truncated-frame-owed-run off claude/app-change-frame-owed with PORT_TREE set.
2026-12-24 05:27 UTC: Read: the release's carriers already mark closed before a cut is named (ws-session markClosed, 1d6f2eec4, 12-23; WT/WASM read errors owe); the port's tree 63d2333c8 predates it and its app-session.ts ends the media stream unmarked. Plan: (b), no downloader timer. Next: release PR (contract clause + downloader test + CLIENTS.md line) on claude/truncated-frame-owed; port tree fix on claude/truncated-frame-owed-port (63d2333c8 + markClosed); rerun on claude/truncated-frame-owed-run.
2026-12-24 05:23 UTC: claimed. Next: the brief.

## Result

Done. The cause was the trial's app carrier (`app-session.ts` at `63d2333c8`, not in the release). It ended its one media stream at the link's close before it marked the session closed, so the downloader read the cut frame as a refusal on a live session. The release's WebSocket carrier already marks closed first (`1d6f2eec4`). WebTransport and WASM owe what a lost connection's reads leave (from the code).
Fix: option (b). The session names its own end; no downloader timer and no wire field.
- PR 810 (draft, `claude/truncated-frame-owed` `915c790df` into `claude/release-v0`) adds a contract clause, `aCutIsTheSessionsLossOnlyAtItsEnd`. Its mutant, ws `markClosed` removed, fails it. On the trial tree it fails app-port and app-scheme without the fix.
- The same PR adds a downloader test, `aCutAtTheSessionsEndIsAskedAgain`: the frame is asked again on the next session and delivered once, and on a live session it still fails. Its two mutants each fail it. It also adds the rule to CLIENTS.md.
- The trial carrier is fixed on `claude/truncated-frame-owed-port` `6204ea562`.
- The rerun was run 51518750435 (evidence on `claude/truncated-frame-owed-run` `b97bb5ba3`). Slice 20 was painted exact, once, in 6 of 6 changes (before: 0 of 6).
- Bytes were 2.0 per byte needed: the relay stand-in sent the whole frame into the dead link, then again. *Theory:* that is the stand-in's, not the product's, so no fix row; the QUIC leg's excess has its own row (OLD-SESSION-CLOSED).
- Native client (from its code): it has no re-dial, so there is no owed path to get wrong.
Fixtures: `dbts_a1` (56 frames), an Android 16 emulator on GitHub runners, WebView 133, TCP relay stand-in, rate-only bucket. Behaviour only, no phone time.
Not run: the full gate. `--quick` stops at its prerequisites (no WASM build or wasm-pack here), and the gate's CI does not run on this branch. The WASM contract and the browser rigs wait for the merge's gate.
For the owner: a page that loses Wi-Fi mid-frame used to show an error and a black view. It now asks the frame again on the new link, and the image arrives intact. The only cost is that frame sent twice in this lab setup.
