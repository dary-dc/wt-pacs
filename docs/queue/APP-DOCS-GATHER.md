state: done
started: 2026-12-25 13:39 UTC
heartbeat: 2026-12-25 13:48 UTC
by: UKgeVbmu
outputs: claude/app-docs-gather 71a22ae33, PR 877

## Resume

2026-12-25 13:45 UTC: draft PR 877 into claude/release-v0 at 71a22ae33; next: read CI's run on it (if any), then done
2026-12-25 13:44 UTC: merged + line doc trimmed (5.8 KB) + comment budget fixed at 71a22ae33; next: gate.sh --brief --log /tmp/wt-ledger/docs/queue/APP-DOCS-GATHER/gate.log, then draft PR into claude/release-v0
2026-12-25 13:42 UTC: six branches merged --no-ff on claude/app-docs-gather e4266f3f1 (origin.rs/WIRE.md/deploy README from app-features-by-route left out: not in PR 862 nor RELEASE-GATHER-8); next: line doc trim under 12288, links in docs/app, workflow triggers, gate, draft PR into claude/app-docs-gather? (base: release-v0)
2026-12-25 13:39 UTC: claimed. Next: the brief.

## Result

Done. `claude/app-docs-gather` `71a22ae33`, draft PR 877 into `claude/release-v0`, not merged. It merges six branches `--no-ff` from the release's tip `2b7610d05`, each at its reviewed commit, and each last review found no blocker: channels-joined `d7297b7b0` (PRs 707, 823, 832, 848, 853, 864 to 868), channels-port-to-worker `3c600f750` (870), app-features-by-route `15723b1fc` (838), app-on-computers `65330a87b` (831), app-shell-phone-cell `1a046b39a` (844) and app-shell-tauri-arm `1b848dfc9` (847).
Conflicts: `docs/lines/app.md` takes both sides' entries, with every review marked done, rewritten at one entry per page (5.8 KB). `lab/viewer-shell/serve.sh` and `android/run.sh` also take both sides (844's fallback form and prebuilt APK, 847's adb retry and packing). Two comments were cut to keep the comment budget.
Held out as a product change: `origin.rs`'s two test cases, plus `docs/WIRE.md` and `deploy/README.md` on the app's origin (`857e5ee20`, `f49d66796`). Neither PR 862 nor RELEASE-GATHER-8 carries them, so they stay on `claude/app-features-by-route`.
Not gathered: `claude/paint-under-page-android` and `claude/webview-fetch-fill-cell`. Their pages cite client and server code of their own (`lab_get.rs`, `client/viewer`, `client/transport`) on a base 980 commits behind the release.
Workflows: nine new files. Each runs only on a push to its own study branch, none on the release's pushes, and no existing workflow is changed.
Checked: the links (the release's own 3 unresolved, none in `docs/app`), line-doc sizes and the comment budget pass. `gate.sh` stops at its prerequisites because no WASM client is built here (log in this row's folder). CI did not run, since gate.yml's pull_request does not list `claude/release-v0` yet (GATE-ON-RELEASE-PRS).
For the owner: the app study's pages now sit on one branch with one PR into the release, instead of fifteen PRs stacked on each other. Merging PR 877 puts all of them into the release. No server or viewer code changes with it. The app-origin change is product behaviour, so it needs its own release merge. Two older studies wait until their code reaches the release.
