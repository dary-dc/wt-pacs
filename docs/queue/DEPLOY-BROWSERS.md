state: done
started: 2026-12-26 20:05 UTC
heartbeat: 2026-12-26 22:35 UTC
by: 4KtQU6md
outputs: claude/deploy-browsers 7e638ab85, draft PR 1033; docs/queue/DEPLOY-BROWSERS/page.md

## Resume

2026-12-26 22:16 UTC: rows of 3 runs on the ledger (215c3d781); release line doc at 7e638ab85 (PR 1033); waiting on run 52015475687 (aa961ecde): desktop and iOS. Next: their rows, the page's Results, done
2026-12-26 22:05 UTC: iOS 26.4.1 driven (run 52012556086): every step passes on both commits but one candidate round whose report steps met round 0's kept yes, the reader attached to a restored tab; fixed at the tip with the proxy's restart for 26.5. Next: the tip's deploy-browsers run (desktop, iOS), then the page
2026-12-26 21:49 UTC: run 52010402991: desktop Chrome every step both commits; Safari every reader step both, its page check loses WebGL2 both; Firefox every step both but the candidate's beacon unseen by the reader (resource timing added at the tip); Android 5 of 8 pass, 3 fail after a commit switch on one origin (mixed builds from the HTTP cache: stale-client-code.md, the owner's 12-18 decision). Next: iOS (run at 7fa7db2be), Firefox's beacon (run at the tip)
2026-12-26 21:39 UTC: run 52010402991 (9ec918197): iOS visits failed in the reader (the inspector's outer answer taken for the inner), fixed at the branch tip; desktop and Android of that run still running. Next: iOS from the tip's run, the rest from 52010402991
2026-12-26 21:27 UTC: draft PR 1033 into claude/release-v0 (CI's gate there; the container lacks wasm-pack, gate not run here). Counted run 52010402991 at 9ec918197 in progress. Next: its rows into page.md, the line doc, done
2026-12-26 21:21 UTC: run 52007357246: Android 8 of 8 visits pass on both commits (pinned: WebTransport; supplied: the WebSocket, reports kept after a yes); iOS 26.4.1/26.5 inspector reached, reader bug fixed. Counted run: the one at 9ec918197 (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/deploy-browsers). Next: its rows into page.md
2026-12-26 21:09 UTC: harness at the beacon count (see branch tip); run 52005347827 macOS desktop: every step passes in Chrome 159, Firefox 162, Safari 27.2 on both commits but the reader's own faults (report kept: by design none from WebDriver; f893d7743 reports no carrier) and Safari's page check (WebGL2 context lost, both commits); Linux WebKit: no WebGL2, both commits. Next: runs 52007357246 and the next one
2026-12-26 20:53 UTC: harness fixes to 15b1d7e62 (run 52007137307); found: Linux WebKit without WebTransport through nginx gives no result on the candidate, completes on f893d7743 (runs 52004395882, 52005347827); run 52006034234 carries WebKit's console. Next: read that log, then the apple and android rows
2026-12-26 20:40 UTC: run 52004395882 (f9d9d4143) desktop failed on bash 3.2 (fixed d431e6087, run 52005347827 queued); dry-run rows on the ledger. Next: read both runs' artifacts (gh api .../actions/runs/ID/artifacts), fix harness faults, rows into page.md
2026-12-26 20:29 UTC: f9d9d4143 on claude/deploy-browsers: lab/deploy-browsers/ (reader.py, serve.sh, pair.sh, apple.sh, android.sh) and deploy-browsers.yml, pushed; local dry run in headless Chromium all steps pass, two mutants caught. Next: read the deploy-browsers run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/deploy-browsers), fix harness faults, then rows into the page
2026-12-26 20:11 UTC: page.md pushed (ledger 047686649) with the protocol. Next: lab/deploy-browsers/ (reader.py, serve.sh) and .github/workflows/deploy-browsers.yml on claude/deploy-browsers from 1a5f52324
2026-12-26 20:05 UTC: claimed. Next: the brief.

## Result

No new fault: on every engine reached, no step fails on the candidate `1a5f52324` that passes on `f893d7743`; no fix row (`docs/queue/DEPLOY-BROWSERS/page.md`, protocol pushed at `047686649` before the first run).
Counted run 52015475687 (`claude/deploy-browsers` `aa961ecde`, page and server identical to `1a5f52324`); Android and Linux also run 52010402991, same outcome; rows in `docs/queue/DEPLOY-BROWSERS/rows/`.
Chrome 159 and Firefox 162 on macOS 26.7: every step, 2/2 each commit (Firefox over the WebSocket: its WebTransport refused the runner's local root). Safari 27.2: every reader step on both; its own page check loses WebGL2 on both (where-safari-holds-the-asks.md §6).
Safari on the iOS 26.4.1 and 26.5 simulators: candidate 4/4 every step over WebTransport; `f893d7743` 3/4 (one inspector link lost at a hide). Chrome 133 on the Android 16 emulator through the deployment: every visit not right after a commit switch passes, on both.
Notice where it belongs (none in Chrome; Firefox and Safari theirs; the iPhone one in iOS Safari). Visit report: offered, nothing sent before a yes, kept after a yes (iOS, Android); under WebDriver beacons left and the server kept none, by design.
Old, met at this update (both commits): a visit right after a switch of commit on one origin failed 3 of 4 switches on Android (`DownloaderClient.join is not a function`, Lossless check failed, no ask): modules without Cache-Control, a returning reader's cache mixes two builds (stale-client-code.md).
Limits: CI runners, simulators and an emulator, no real GPU or phone, no time read; Safari before 26.4 seen only as Linux WebKit, which has no WebGL2 there; a finger's drag not driven.
Outputs: `lab/deploy-browsers/` and `deploy-browsers.yml` on `claude/deploy-browsers` `7e638ab85`, draft PR 1033 into `claude/release-v0` (CI gate green; the container lacks wasm-pack, so the gate was not run here).
For the owner, in plain words: the new version behaves like the deployed one or better in Chrome, Firefox and Safari on a Mac, Safari on simulated iPhones and Chrome on a simulated Android phone; pictures are exact and the visit report waits for a yes. One known risk shows up at this update: a recent visitor may see a broken page for a while, as their browser keeps old code.
Owner decision: keep the 12-18 choice (no `no-cache` on the client's modules) for this deploy, or add the one-line `no-cache` before it (stale-client-code.md option 1).
