state: done
started: 2026-12-25 21:09 UTC
heartbeat: 2026-12-26 03:02 UTC
by: WzBSobzR
outputs: claude/iphone-memory-doors, 5e21bf46f, PR 954

## Resume

2026-12-26 03:01 UTC: 2026-12-26 03:00 UTC: page complete (4f3fc3aa7): iOS 26 counted + repeated, iOS 27 not measured (runner stops answering, 5 jobs); next: line doc, gate, draft PR into claude/app-docs-gather, ledger done
2026-12-26 02:48 UTC: 2026-12-26 02:48 UTC: run 51880252198: iOS 26 green with the scene app; xcode-27 job still running; next: read it
2026-12-26 02:10 UTC: 2026-12-26 02:10 UTC: run 51880252198 (c8138500d, the app in a scene) running on both runners; next: read it
2026-12-26 01:53 UTC: 2026-12-26 01:53 UTC: run 51871296045's xcode-27 job wedged to its 80 min limit, no artifact; theory: the app (no UIScene) does not launch with iOS 27's SDK; pushed c8138500d (scene lifecycle); next: read its run
2026-12-26 01:04 UTC: 2026-12-26 01:04 UTC: waiting on run 51871296045's xcode-27 job (iOS 27 diagnostics); next: read it
2026-12-26 00:46 UTC: 2026-12-26 00:46 UTC: iOS 26 counted (51865418978, 76922e98e), Results written: data channel with both ends in our worker delivers during a held main thread 10/10; run 51871296045 (f5b790d6f) running for iOS 27 diagnostics; next: iOS 27, then verdict, line doc, PR
2026-12-26 00:31 UTC: 2026-12-26 00:31 UTC: run 51865418978: iOS 26 green; iOS 27.0 and 27.2 boot, the app launches but writes no row (no screenshot either); pushed f5b790d6f (stdout/stderr, crash reports); next: read it
2026-12-26 00:04 UTC: 2026-12-26 00:04 UTC: run 51865418978 (76922e98e): iOS 26 job green; xcode-27 job running; next: read it
2026-12-25 23:47 UTC: 2026-12-25 23:47 UTC: run 51862470730: iOS 26.2 64 rows, 26.5's install hit its 120 s limit; pushed 1f0b6ed01 (900 s limits, 65 min step); run 51865418978 (76922e98e) running for iOS 27; next: read both
2026-12-25 23:38 UTC: 2026-12-25 23:38 UTC: run 51862470730: xcode-27 boots iOS 27.0 in 3 min, then simctl launch hung 120 s (exit 142); pushed 76922e98e (launch limit 300 non-fatal, simulator log kept, runtimes regex); next: read it
2026-12-25 23:12 UTC: 2026-12-25 23:12 UTC: run 51856917321's xcode-27 job hung again past its 40 min step limit (no log yet); pushed 82c11a2bb: default Xcode, limits on every simctl, progress.txt; next: read the new run
2026-12-25 22:35 UTC: 2026-12-25 22:35 UTC: setup run 51856917321 (861414b91): iOS 26 job green: WebRTC data channel with both ends in our worker delivered 1 MiB exact while the page's main thread was held (9 of 10); file door snapshot, held; xcode-27 job running; next: read 27, commit rows, counted run
2026-12-25 22:23 UTC: 2026-12-25 22:23 UTC: setup run 51849326285 (4e17596db): iOS 26 rows (artifact memory-doors-26), the xcode-27 job hung to its 60 min limit with no log; pushed 861414b91 (data-channel door, 16 MiB arms, command limits, progress lines); next: read its run, then counted run
2026-12-25 21:46 UTC: 2026-12-25 21:46 UTC: setup run 51849326285: iOS 26 job done (file door works, snapshot; worker file read held by main thread); iOS 27 job still running; local edits: data-channel door, 16 MiB per arm; next: read the 27 job, push the edits
2026-12-25 21:32 UTC: 2026-12-25 21:32 UTC: setup run 51849326285 at 4e17596db running on macos-26 and xcode-27 (the xcode-27 label works); uncommitted locally: the WebRTC data-channel door (worker holds both ends); next: read the run's logs/artifacts, fix, push
2026-12-25 21:17 UTC: 2026-12-25 22:05 UTC: protocol pushed 12d9d110f; app+job pushed 4e17596db (first run = setup); next: read the run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/iphone-memory-doors), fix, counted run, then source doors section
2026-12-25 21:12 UTC: 2026-12-25 21:35 UTC: found the runner label xcode-27 (macOS 27, Xcode 27.0-27.3, iOS 27.0-27.3 simulators, runner-images xcode-27-arm64-Readme 20261216); WebKit-7626.1.17.10.8 read: addBuffer, runOpenPanel on iOS 18.4, evaluateJavaScript forces a user gesture; next: lab/devices/memory-doors/ probe app + .github/workflows/iphone-memory-doors.yml
2026-12-25 21:10 UTC: 2026-12-25 21:20 UTC: branch claude/iphone-memory-doors at aa62b4f8d (from claude/app-docs-gather); next: WebKit source read at a tag, then the simulator job (.github/workflows/iphone-memory-doors.yml)
2026-12-25 21:09 UTC: claimed. Next: the brief.

## Result

Done. Branch claude/iphone-memory-doors at 5e21bf46f, draft PR 954 into claude/app-docs-gather; page docs/app/evidence/iphone-memory-doors.md (protocol pushed 12d9d110f before any counted run); job iphone-memory-doors.yml, app lab/devices/memory-doors/.
Counted run 51865418978 at 76922e98e, repeated 51880252198 at c8138500d: iOS 26.2 and 26.5 simulators, iPhone 17, behaviour only; rows under the page's runs/.
Measured: a WebRTC data channel with both ends in our worker carried 1 MiB exact during a held page main thread 18 of 20 (derived from WebKit: packets and channel messages go to the worker's context directly): the one door past the main thread. The file the app hands through runOpenPanel (iOS 18.4) is exact, copied whole at each pick (a snapshot), and the worker's read waits for the main thread, as the scheme's fetch (0 of 20 each). JavaScriptCore in the app: no-copy ArrayBuffer, live both ways, WebAssembly yes, no Worker/fetch/document. encodeInto not exact; loop and wasm string builtins exact, 2.5-20x a plain copy (runner, interleaved).
Read only (WebKit-7626.1.17.10.8, Apple pages): IOSurface/WebGPU/video frames, data stores (restoreData: local storage only), extension messages (text), private channels, BrowserEngineKit (own engine only, EU/Japan): no door.
Not measured: iOS 27's named buffer. The xcode-27 runner (macOS 27, iOS 27.0-27.2 simulators, found this row) stopped answering in 3 of 5 jobs and the app wrote no row in 2; the named buffer stays source-read (0 copies for a read-only page-aligned map, then a script pass on the main thread).
Two mutants (app fill, page converter) fail every exact check they touch.
Nothing in the product to fix: no defect or waste a reader pays found; the data channel goes to the total-cost trial's iPhone arm (the app's own WebRTC peer is not built: owed there).
Gate: stopped at prerequisites (WASM client not built in the container); links (3 unresolved, as the base), personal paths, comment budget, line-doc size pass by hand. CI's gate did not run (PR not into the release).
Owner: none asked by this row.
