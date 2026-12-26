state: done
started: 2026-12-26 07:16 UTC
heartbeat: 2026-12-26 08:20 UTC
by: ArATyjHw
outputs: claude/page-whole-iphone 0609db250, draft PR 974 into claude/page-whole-android; appended PAGE-WHOLE-IPHONE-RETURN-FIX and its review

## Plan

Decided: whether `lab/loopback-relay` serves iOS as it is, and how many Swift lines the shell takes (estimate ~70,
page-kept-whole.md §4). Lab code only, on `claude/page-whole-iphone` from `claude/page-whole-android`.
Simplest first: (1) a C entry in the relay (`ios.rs`, `#[cfg(target_os = "ios")]`, start/network_changed/stop, the
same three calls as `android.rs`), built as a staticlib for the simulator; (2) a new `lab/page-whole/ios` Swift shell:
`WKURLSchemeHandler` serving the page from the bundle with the product's headers, the per-launch key in the relay's
query, `NWPathMonitor` calling network_changed; (3) a macOS workflow `page-whole-iphone.yml` (push to this branch
only, contents: read) building it for the simulator and running visits: fill exact, on-demand exact, UDP dropped
(the deadline then the server's WebSocket), the key-less mutant at the relay's door (403). Ruled out: the page
served on a loopback port (iOS serves in-process, §1). The simulator cannot show a real network change, suspension
or memory: listed as owed. Checked by the visits' exact flags and the mutant; the count table, estimate beside built.

## Resume

2026-12-26 08:04 UTC: counted run 51917097087 re-run: series ok, ios job running; line doc edited locally (not pushed); next: rows, results + counts, line doc, ledger done
2026-12-26 07:53 UTC: counted run 51917097087: series job failed (runner's clone of dav1d 403), failed jobs re-run; gate --quick --no-browser --parts lab,native OK (ledger gate.log); next: wait run, rows into lab/page-whole/rows/ios-51917097087, results + counts, line doc
2026-12-26 07:43 UTC: draft PR 974 into claude/page-whole-android; counted run 51917097087 at 611e3e8e1 running; gate lab,native running locally; next: wait run, rows, results + counts, line doc
2026-12-26 07:43 UTC: 611e3e8e1 pushed: setup rows lab/page-whole/rows/ios-setup-51914819378 (all checks pass, key mutant 403); counted run at 611e3e8e1 (3 rounds) running; found: return after 60 s pays a re-dial (QUIC timed out while suspended), same as Android's PAGE-WHOLE-RETURN-FIX; next: wait the counted run, rows into lab/page-whole/rows/ios-<run>, results + counts into the page, line doc, draft PR into claude/page-whole-android
2026-12-26 07:32 UTC: waiting on setup run 51914819378 at 53bf637f0; next: read it, fix, counted push
2026-12-26 07:22 UTC: 1cd548f7f pushed: protocol page docs/app/evidence/page-whole-iphone.md (before any counted run); setup run 51914819378 at 53bf637f0 running; next: read its jobs/logs, fix, then a counted push (no [setup]), rows into lab/page-whole/rows/ios-<run>, results + counts
2026-12-26 07:21 UTC: 53bf637f0 pushed: relay ios.rs C entry, lab/page-whole/ios (App.swift shell, Lab.swift visits, run.sh), workflow page-whole-iphone.yml; setup run on CI; next: read it (gh api actions/runs?branch=claude/page-whole-iphone), fix, write docs/app/evidence/page-whole-iphone.md protocol, push before the counted run
2026-12-26 07:16 UTC: claimed. Next: the brief.

## Result

Built page-kept-whole.md §6 step 6 as lab code (claude/page-whole-iphone 0609db250, draft PR 974 into claude/page-whole-android); page docs/app/evidence/page-whole-iphone.md, protocol pushed at 1cd548f7f before the counted run.
The library as it is: lab/loopback-relay built for aarch64-apple-ios-sim as a static library with one edit, `mod ios;` under its cfg, and ios.rs, a C entry of the same three calls as android.rs; Swift linked it with no extra flag.
Simulator (iOS 26.2, Xcode 16.4, macos-15, run 51917097087 at 611e3e8e1, 3 rounds, behaviour only): fill 56/56 exact 3 of 3, on demand exact, with UDP dropped (pf) each session went over the server's WebSocket after the 1 s deadline, exact; first picture median 2593 vs 2175 ms passing (interleaved, the simulator's, not a phone's); the relay's door 403/403 to curl without and with a wrong key; mutant (key left out of ws_url) drew nothing, six 403s.
Found: the return after 60 s away pays a re-dial at the first ask (467-691 ms vs 100-410), the QUIC having died while the simulator suspended the app, as on Android: appended PAGE-WHOLE-IPHONE-RETURN-FIX (merge PAGE-WHOLE-RETURN-FIX's shared change and check iOS) and its review.
Counts: shared Rust 370 (Android's 368 + the module line); ios.rs 39 vs ~20; App.swift 88 vs ~70 (1.26 x, just past the 1.25 set): the scheme 33 (est. ~50), monitor and C calls 19, key and transport file 17 and the app's entry 19 not estimated; the page 0.
Verdict: one Rust library serves both systems; Swift slightly over the estimate, by parts the estimate left out. iOS's own: the scheme in place of a page server and cookie, a network named by the shell (iOS gives no handle), the relay started on the monitor's first path.
Limits: one simulator runtime, loopback only; owed to an iPhone: a real network change, a phone's suspension, memory, any time; no real certificate; step 1 not built. Gate: --quick --no-browser --parts lab,native OK (ledger gate.log); product part and browser not run here; CI's gate did not run on PR 974.
