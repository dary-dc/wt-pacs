state: done
started: 2026-12-24 20:52 UTC
heartbeat: 2026-12-24 23:46 UTC
by: URepGVHh
outputs: claude/app-shell-phone-cell fa97dcebe, PR 844

## Resume

2026-12-24 23:40 UTC: draft PR 844 into claude/release-v0 opened at 195548bc5; reading its CI gate
2026-12-24 23:40 UTC: 82a965479: dry run rows + sections committed. Next: draft PR into claude/release-v0, read its CI gate, result, done
2026-12-24 23:21 UTC: run 51681425642: android job building; waiting
2026-12-24 22:52 UTC: gate not runnable in this container (wasm-pack absent: prerequisites step; not installed by rule), CI's gate to be read on the PR; scratch merge onto release-v0 clean, line docs within size, comment budget ok; waiting on run 51681425642
2026-12-24 22:51 UTC: 50d3fc189: dry run 51674105573 read (VS return refused ?fill=0, b_max page fills its 256 MiB window, WebView 133 not isolated, snapshot 162 ran the bench); fixes pushed; waiting on run 51681425642, then commit rows and fill §Dry run sections
2026-12-24 22:27 UTC: run 51674105573 at c34a2fc01: android job building Compose (both ABIs); waiting
2026-12-24 21:57 UTC: c34a2fc01: serve.sh fix (app-session.js absent on release-v0); waiting on run 51674105573
2026-12-24 21:27 UTC: a1f0fc3cb: bench ref fixed (full hash); waiting on run 51669902621
2026-12-24 21:13 UTC: waiting on run 51667212822 (series job building dbts_a1/b1/b_max); then the android job: kit + dry runs. Resume: gh api repos/dary-dc/wt-pacs/actions/runs/51667212822/jobs; read artifact dry-run; fill the three §Dry run sections
2026-12-24 21:07 UTC: 3c75198e7: phone sections + pre-registrations pushed (viewer-in-app-shell.md, client-cost-emulated.md §On a phone, decoders-in-app-shell.md). Next: wait for the app-shell-phone-cell run on this commit, read dry-run artifact, fix, fill §Dry run sections
2026-12-24 21:04 UTC: 3b770e332: workflow app-shell-phone-cell.yml pushed (kit + emulator dry run). Next: watch its run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/app-shell-phone-cell), meanwhile write §On a phone sections and decoders-in-app-shell.md pre-registration
2026-12-24 21:00 UTC: c8721bda2: run.sh edits + kill reader (costs.py, 9 tests, 5 mutants). Next: bench visit (shell page + DevTools reader), workflow app-shell-phone-cell.yml (APKs + emulator dry run)
2026-12-24 20:56 UTC: inputs read (VS, client-cost-emulated, decision.md §4, review B2/M2, static bench on claude/middle-phone-bench). Next: run.sh edits (prebuilt APK, ADDR, CHROME, no adb root), kill reader in costs.py, workflow app-shell-phone-cell.yml building APKs (two ABIs for Compose) + emulator dry run, then pre-registrations
2026-12-24 20:53 UTC: branch claude/app-shell-phone-cell e1bc5b4b6 (app-client-cost + release-v0 merged) pushed; next: read viewer-in-app-shell.md, app-client-cost protocol, middle-phone-bench cell 1; then CI workflow for arm64 APKs
2026-12-24 20:52 UTC: claimed. Next: the brief.

## Result

Done 2026-12-24: `claude/app-shell-phone-cell` fa97dcebe, draft PR 844 into `claude/release-v0`. Nothing run on a phone or the lab host.
Kit (CI run 51681425642 at 50d3fc189, `phone-kit`; SHA-256 in docs/native/evidence/viewer-in-app-shell/dry-run-51681425642-50d3fc189/SHA256SUMS): the shell (no native code, any ABI), the page kept for dbts_a1 and dbts_b_max (63d2333c8), Compose for arm64-v8a and x86_64 (91cd4ac4e), the series.
Commands, each page's §On a phone (A1 viewer-in-app-shell.md; A3 client-cost-emulated.md; A4's WebView arm decoders-in-app-shell.md, new). Each protocol is run as written. What the phone changes: the kit's APKs; no adb root; Chrome's and Compose's QUIC go over the Wi-Fi (ADDR), because adb reverse carries TCP only; pm clear wipes Chrome, so B uses an installed channel. A3 has a phone decision table pushed before any run: a kill refutes; far above means at least 1.5 × the emulator's median (2.97 × memory, 2.60 × processor). A false crossOriginIsolated counts as a result.
Leans on the unreviewed APP-CLIENT-COST-EMULATED for its 1.98 ×/2.12 × peak and 1.73 ×/3.56 × processor only.
Dry run (measured, behaviour only; one x86_64 Android 16 emulator, WebViews 133 and 162, Chrome 133, one round): every command ran unrooted. The shell held every pass but the read-backs' known |Δ| 1, and the relay void rule read as written. The app's cost: 6 of 6 exact, no kill. The bench: Chrome isolated, WebView 133 not isolated (as predicted), WebView 162 isolated and ran 14 arms.
Found and acted on: claude/release-v0's serve.sh named app-session.js, which it never builds, fixed here. The release refuses ?fill=0, so the return visit uses ?preset=on-demand. On dbts_b_max the page holds 9 of 53 frames (its 256 MiB window) where Compose holds all 53 (1.55 GB): the arms do different work, so that series decides by kill only (said before any phone run). Compose is a lab arm, so nothing to fix.
Gate: lab part green on the tree merged onto claude/release-v0 (ledger gate.log). The full gate needs wasm-pack, absent here and not installed, and gate.yml does not run on PRs into claude/release-v0: owed to the review or CI.
Times (theory): A1 about 30 min, A3 70-90, the WebView arm about 45.
In plain words: everything the phone evening needs for "our page inside an app" is now built and checked on a pretend phone. That is the small apps, ready to install, with fingerprints, and a script for each test. The tests are: does the viewer work in the app, what does the app cost in memory and processor against a no-web-page app and Chrome, and do our decoders run as fast in the app's web view as in Chrome. The pretend phone ran every script once. Along the way we fixed a broken file in the release branch and a renamed page setting. We also found that on the biggest study the web page keeps only 9 pictures in memory while the native app keeps all 53, so that study now only tells us whether the phone kills the app.
Owner decisions: whether the sitting's phone's own Chrome may be wiped each visit (else install Chrome Beta for B); open UDP 4434-4435 on the laptop to the phone's Wi-Fi.
