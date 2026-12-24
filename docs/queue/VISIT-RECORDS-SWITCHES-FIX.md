state: done
started: 2026-12-24 04:34 UTC
heartbeat: 2026-12-24 05:42 UTC
by: shHVMdzD
outputs: claude/visit-records-switches, 11a9709bf, PR 798

## Resume

2026-12-24 05:25 UTC: pushed 11a9709bf (and to claude/release-visit-records-switches): §7 verdict, pair rows; PR 798 body updated; gate 51514416461 green at 55c1e2ff1; gate 51517491853 on the tip running. Next: read it, ledger done
2026-12-24 05:19 UTC: pushed 3133e2ae0: pair run 51515833505 no break (the view asked nothing in the cut, G 8), rows committed; G 1 rerun on push. Next: read it, rows, §7, gate 51514416461, PR body, done
2026-12-24 05:13 UTC: pushed a9403db2e: pair run 51514270835 failed at pair.py (aomenc --skip/--limit gave 8 units); one run, keyframes checked. Waiting on the next breaks-pair-drop run and gate 51514416461
2026-12-24 05:04 UTC: pushed 55c1e2ff1 (also to claude/release-visit-records-switches): CI gate 51512496308 failed only check_links on the ADR's backticked path from VISIT-RECORDS-SWITCHES, fixed. Waiting on pair run 51514270835 and the new gate run
2026-12-24 05:03 UTC: pushed ddcc96e54: pair run 51512374776 failed at the view's coding (runner ffmpeg has no libaom), now aomenc via brew aom; new breaks-pair-drop run on push. Gate run 51512496308 (release-visit-records-switches, 8964d0f0e) in progress. Next: read both, rows to lab/redial-after-drop/rows/breaks-pair/, §7 result, PR 798 body, done
2026-12-24 04:52 UTC: pushed da7fc8e9a (line doc, 12 288 bytes); CI gate run 51512496308 on claude/release-visit-records-switches (pushed, accepted) and breaks-pair-drop run 51512374776 in progress. Next: read both, commit pair rows to lab/redial-after-drop/rows/breaks-pair/, §7 result, PR 798 body, done
2026-12-24 04:49 UTC: pushed 8964d0f0e: pair round's tools (pair.py, run.sh PAIR=1, drive.py --pair, breaks-pair-drop.yml), §7 pre-registered with the Linux A/B (fix 1 break 3/3, mutant 2 3/3). Next: read CI run breaks-pair-drop on claude/visit-records-switches (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/visit-records-switches), commit rows to lab/redial-after-drop/rows/breaks-pair/, §7 result, gate, release-* push, line doc client.md
2026-12-24 04:36 UTC: 2026-12-24 04:36 UTC: pushed 5df2fd21f: B1 fix (connectExact without onEnded), its test mutated (restored onEnded: 2 !== 1), m1 (guard dropped, downloader tests ok), m2-m4. Next: the AV1 pair round of lab/redial-after-drop in CI (breaks-across-drops.yml), Chrome, removed-3s
2026-12-24 04:34 UTC: claimed. Next: the brief.

## Result

Done: B1 is closed. Only the view's downloader reports its ends: `onEnded` is dropped from `connectExact` (code removed, no field), and ADR §8 says the exact series' session is not recorded and why. Branch `claude/visit-records-switches` at `11a9709bf`, draft PR 798 updated.
Checked: a new `view-worker.test.mjs` test ends a pair's two sessions on one drop and expects one break; with the exact client's `onEnded` restored it fails (2 !== 1). The other touched tests are green by hand (downloader, consumer, telemetry, view).
On the page (*measured*, behaviour, `breaks-by-cause.md` §7). Linux headless Chromium 159, both servers stopped, arms interleaved: fix one break 3 of 3, mutant two 3 of 3. macOS Chrome 159 across a removed address (`breaks-pair-drop.yml`): run 51515833505 at G 8 gave no break, because the view asked nothing during the cut (the rig's fault; rows kept). Run 51516668722 at G 1 gave one `closed`, owed, its wait matching the rig's paint. That round did not show the exact session meeting the drop. Fixtures: synthetic AV1 frames and one grey HTJ2K frame, loopback, one container, one runner, one round on it.
m1: the `!resuming` guard in `lost()` is dropped; the per-session dedupe covers it. m2: the size in `MOST_BREAKS`'s comment is corrected. m3: ADR §8 says code 0 also means "no code". m4: `view.js` lists `ended`. m5: the line doc is updated.
Found and fixed: VISIT-RECORDS-SWITCHES's ADR link failed the gate's `check_links.py` (CI run 51512496308). CI's gate on `claude/release-visit-records-switches` is green: run 51514416461 at `55c1e2ff1` (product, lab, deploy) and run 51517491853 at the tip (product, deploy; this tip's parts skipped lab). The local gate stops at its prerequisite, the WASM client (`docs/queue/VISIT-RECORDS-SWITCHES-FIX/gate.log`).
For the owner, in plain words: a series shown at optimal quality talks to two servers. When the connection dropped, each one wrote its own line in the report, so one drop counted as two. Now only the main one writes, so one drop is one line. A drop that only the lossless side meets, while the person still sees a picture, leaves no line. Nothing here needs your decision.
