state: blocked
started: 2026-12-23 17:03 UTC
heartbeat: 2026-12-23 17:07 UTC
by: SP2tchzw
outputs: claude/app-trial-named-buffer, 4b0f6d3ed, PR 764

## Resume

2026-12-23 17:06 UTC: a3abe5303: blocked by the runners (no iOS 27 simulator), evidence page and line doc pushed; next: gate --quick --no-browser, draft PR into claude/app-trial-no-socket, ledger done --state blocked
2026-12-23 17:03 UTC: f4fe444cc on claude/app-trial-named-buffer: a runners probe (macos-26/15/latest) for an iOS 27 simulator; next: read its run, then the shell's buffer leg (lab/viewer-shell/ios/Shell.swift, client/transport/ts/app-session.ts)
2026-12-23 17:03 UTC: claimed. Next: the brief.

## Result

Is the scheme still needed on iOS 27? Yes, for now. This was not measured: GitHub's standard macOS runners give no iOS 27 simulator, so the trial did not run.
The runners' own lists, from run 51389423051 at `f4fe444cc`, quoted:
* `macos-26` and `macos-latest`: `ProductVersion: 26.7.3`, newest `/Applications/Xcode_26.6.app` (SDK 26.5). Runtimes: `iOS 26.2 (26.2 - 23C54)`, `iOS 26.4 (26.4.1 - 23E254a)`, `iOS 26.5 (26.5 - 23F77)`.
* `macos-15`: `ProductVersion: 15.8.3`. Runtimes: `iOS 18.5`, `iOS 18.6`, `iOS 26.0`, `iOS 26.1`, `iOS 26.2`.
No Xcode has the iOS 27 SDK, so neither the API (`ios(27.0)`) nor an iOS 27 runtime is available. The raw logs are in `docs/native/evidence/viewer-named-buffer/runners-51389423051-f4fe444cc/`.
How the trial would run is written in `docs/native/evidence/viewer-named-buffer.md`. This is derived from the WebKit sources at `c6cb3010c` and was not built: the page's existing `port:` link, bridged on the page's main thread by a document-start script to a message handler (asks) and to `addBuffer:name:contentWorld:` (frames). The product's code would not change.
Unblocked by: an Xcode 27 image on `macos-26`. Rerunning the probe job of `.github/workflows/app-trial-named-buffer.yml` shows when one exists. Until then, nothing is to be done.
The gate was not run in full: this container has no WASM client build. The line-doc size and link checks pass, apart from 3 broken links already on the base branch.
For the owner: we wanted to know whether iOS 27's new way of passing data into a web page could replace the web address the app answers itself. GitHub's Macs have no iOS 27 tools yet, so we could not try it. iOS keeps today's way, which works.
