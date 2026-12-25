state: done
started: 2026-12-25 20:42 UTC
heartbeat: 2026-12-25 21:27 UTC
by: Wy6z57Fw
outputs: claude/link-total-cost ef67a53ec (code aeadd76c2, results 28249020d), commits on PR 908, run 51845614987

## Resume

2026-12-25 21:26 UTC: run 51845614987 done, rows pushed; UI thread port 1.11 s/GiB (was 1.93), shared 1.82 (2.48); next: results + verdict in link-total-cost.md, line doc, line-doc size check, result
2026-12-25 21:06 UTC: still waiting run 51845614987 (android job running); next as before
2026-12-25 20:56 UTC: waiting run 51845614987; then: gh api artifacts, extract, python3 -I apart.py (scratch reader of UI thread apart, same as read.py's windows), results into link-total-cost.md §Posting from the relay's thread
2026-12-25 20:46 UTC: code aeadd76c2 pushed; run 51845614987 (link-total-cost [android]) started; gate --quick stops at prerequisites (no WASM build here, nothing installed); next: wait the run, download artifact, read UI thread apart, results into link-total-cost.md
2026-12-25 20:45 UTC: pre-registration pushed 1a4657c71 (link-total-cost.md §Posting from the relay's thread); Carrier.post change in work tree, gate then push with [android] to start the run
2026-12-25 20:43 UTC: claimed; on claude/link-total-cost at a2eec047e; next: (1) read androidx.webkit and Chromium sources for postMessage's thread rule
2026-12-25 20:42 UTC: claimed. Next: the brief.

## Result

Done. Source read (quoted, `link-total-cost.md` §Posting from the relay's thread): androidx.webkit `androidx-webkit-release` 0e29e75f6 marks `WebMessagePortCompat` `@AnyThread`; Chromium 162.0.8239.1 `AppWebMessagePort`: "public methods may be called from any thread", and `postMessage` hands the encode and mojo send to the UI thread itself (`PostTask.runOrPostTask(TaskTraits.UI_DEFAULT, ...)`, also at 120.0.6099.338).
Change `aeadd76c2`: `Carrier.post` calls `port.postMessage` on the relay's thread, its `Handler` removed. Pre-registered at `1a4657c71`, before the run.
Run 51845614987 (`link-total-cost.yml` [android], 5 rounds interleaved, 1 GiB a visit, one ubuntu-24.04 runner's android-36 emulator, WebView 162.0.8232.0; *measured*, ratios only): 40 visits, no miss, every decode-on visit 896/896 exact.
UI thread alone (tid = pid), decode off, s a GiB: `port` 1.90–2.00 → 1.08–1.14; `shared` 2.43–2.85 → 1.73–2.40; `wt`/`ws` 0.05–0.07 unchanged. Processor ratio to `wt`: `port` 1.22 → 1.18, `shared` 1.43 → 1.30 (cross-run, as ratios). Read apart with a scratch reader equal to LINK-TOTAL-COST-FIX's B1 (`main-threads-apart.txt`); that row's `read.py` should reread these visits.
Predictions: P-off-1 (≥1.5 s) fails for `port`, holds for `shared`; its refutation (<1.0) not met. P-off-2, P-off-3 hold.
Verdict (one emulator, WebView 162): allowed, but the UI thread does not leave the path: ~1.1 s a GiB stays for `port`, the port's price on Android (Chromium's send thread, no app-side fix); the ring's remaining notices are RING-FEWER-NOTICES's. No new fix row.
Not run here: `scripts/gate.sh --quick` stops at prerequisites (no WASM build in this container; nothing installed); CI's run is the check of the Kotlin build. Line doc within size on a scratch merge onto claude/app-docs-gather.
In plain words: the app was making its main thread do the hand-off of every chunk of frames to the page. Android allows the hand-off from the network thread, so we moved it there; the main thread's load during a transfer fell by about two fifths, to roughly a tenth of its time, with every frame still exact. The rest is Android's own work, which the app cannot move; a phone run of the kit at or after aeadd76c2 will say whether a tenth is felt.
