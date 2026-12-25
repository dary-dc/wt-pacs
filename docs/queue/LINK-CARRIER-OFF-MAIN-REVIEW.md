state: done
started: 2026-12-25 23:31 UTC
heartbeat: 2026-12-25 23:35 UTC
by: YQ6KxZiL
outputs: claude/work-ledger docs/queue/LINK-CARRIER-OFF-MAIN-REVIEW/findings.md; ready to merge claude/link-total-cost ef67a53ec; PR 908 not merged

## Plan
Decides: is LINK-CARRIER-OFF-MAIN (claude/link-total-cost 1a4657c71..ef67a53ec, PR 908) right; ends "ready to merge" or fix rows (not merged).
(1) Pre-registration 1a4657c71 before run 51845614987's first counted visit (commit time vs the run's start; rows at 4066f7253).
(2) Sources: the quoted androidx.webkit @AnyThread and Chromium AppWebMessagePort lines checked at their tags.
(3) Code aeadd76c2: Carrier.post only, Handler gone, nothing else changed; simpler form looked for; ordering of posts from one relay thread vs several.
(4) Rows: recompute UI thread (tid = pid) and CrRendererMain apart from the raw samples, independent of apart.py/read.py; numbers against the page.
(5) No message lost or reordered: the contract's app-link clauses, every decode-on visit 896/896 exact, sequence in the rows.
(6) Claims inside the fixtures (one emulator, WebView 162); arms below their best; verdict and plain words.

## Resume

2026-12-25 23:35 UTC: 2026-12-26 00:10 UTC: findings pushed (docs/queue/LINK-CARRIER-OFF-MAIN-REVIEW/findings.md): no blocker, m1-m6; next: ledger.py done
2026-12-25 23:34 UTC: 2026-12-25 23:58 UTC: pre-registration before run (20:45:16 < run 20:45:42), sources checked at tags, UI thread (tid=pid, comm acs.viewershell) and CrRendererMain recomputed independently from both runs' visits, equal to the page; next: docs diffs, §Names, order/close race, findings into docs/queue/LINK-CARRIER-OFF-MAIN-REVIEW/findings.md
2026-12-25 23:31 UTC: claimed. Next: the brief.

## Result

Done, blind review of LINK-CARRIER-OFF-MAIN (`claude/link-total-cost` 1a4657c71..ef67a53ec, PR 908). No blocker. Ready to merge: claude/link-total-cost, ef67a53ec (the tip 59ec723c4 waits on LINK-TOTAL-COST-FIX-REVIEW); not merged, as the row's line says.
Pre-registration 1a4657c71 (20:45:16 UTC) before run 51845614987 started (20:45:42). Sources re-read at their tags and quoted (androidx 0e29e75f6 @AnyThread; Chromium 162.0.8239.1 "public methods may be called from any thread", postMessage lock-free, runOrPostTask(UI_DEFAULT); also at 120.0.6099.338).
Code aeadd76c2 touches only Carrier.kt, the brief's simplest form.
Raw rows (*measured*, one ubuntu-24.04 runner's android-36 emulator per run, WebView 162): in all 80 visits of both runs the UI thread is the app's tid = pid thread (`acs.viewershell`, same pid at both ends); an independent reader reproduces every range in the page's table and the processor ratios.
No loss or reorder: 40 of 40 visits 16 fills × 56 frames, failed 0, every decode-on visit 896/896 exact. OkHttp 4.12.0 reads on one thread (RealWebSocket.kt l. 194–195).
Six minors (`docs/queue/LINK-CARRIER-OFF-MAIN-REVIEW/findings.md`): m1 cross-runner times (anchored within the round the drop holds: port −43 %, shared −26 %, *derived*); m2 medians unlabelled; m3 the compat adapter not quoted; m4 close can come from OkHttp's writer thread (harmless); m5 a row name in docs/; m6 decode off checks counts only.
Gate: `--quick --no-browser` stops at prerequisites here (no WASM build); CI's gate did not run on the PR; comment budget and line doc (6 824 bytes on a scratch merge) ok.
In plain words: the change is right and safe. Android allows the hand-off from the network thread, and nothing was lost or put out of order. The main thread's share really did fall, by about two fifths for the port, even when measured inside each run rather than across machines. What is left belongs to Android itself.
