state: done
started: 2026-12-26 17:37 UTC
heartbeat: 2026-12-26 18:32 UTC
by: tpT9ipeW
outputs: claude/page-whole-phone-prebuilt f5e9c9d84, draft PR 1012 into claude/page-whole-phone-kit, run 51986699115 artifact page-whole-phone-apks

## Resume

2026-12-26 18:22 UTC: Run 51986699115: kit built and uploaded (page-whole-phone-apks); dry run in progress. Next: read rows and hashes, write the evidence section, line doc, done.
2026-12-26 18:03 UTC: Draft PR 1012 into claude/page-whole-phone-kit opened; waiting on run 51986699115. Next: its result (run, artifact page-whole-phone-apks, hashes) into page-whole-phone-cost.md and docs/lines/app.md, then done.
2026-12-26 18:02 UTC: Run 51984080534 failed in Compose's arm64 decoders (the sed copy in /tmp lost the tree); fixed 0d1ee9877, run 51986699115 in flight. Gate here cannot run: wasm-pack absent (prerequisites step). Next: the run's result into the evidence page, line doc, draft PR.
2026-12-26 17:41 UTC: Code 7bad23cad and the evidence page's one command pushed; waiting on CI run 51984080534 (workflow page-whole-phone-prebuilt). Next: its result into page-whole-phone-cost.md (run, artifact, hashes), line doc, draft PR into claude/page-whole-phone-kit.
2026-12-26 17:40 UTC: 7bad23cad pushed: app takes wt_url/cert_sha256/ws_url at start, build.sh, run.sh PAGE_APK=, workflow page-whole-phone-prebuilt.yml. Next: read its CI run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/page-whole-phone-prebuilt), the evidence page's one command and mutant line, line doc, draft PR into claude/page-whole-phone-kit.
2026-12-26 17:37 UTC: claimed. Next: the brief.

## Result

Done. The phone kit's app is now built once by CI, and the laptop runs the kit without an Android SDK (behaviour only, on one API 36 x86_64 emulator on GitHub's ubuntu-24.04, with dbts_a1).
- The app learns its server when it starts (`--es wt_url`, `--es cert_sha256`), not when it is built. The relay-on-host mutant passes `--es ws_url` instead of rebuilding. The proof's lines are unchanged. The asset file is kept for lab/page-whole/android/run.sh.
- `lab/page-whole/cost/build.sh` builds the page's APK for one series. `run.sh` with `PAGE_APK=` builds nothing for Android and refuses an APK built for another series' metadata.
- Workflow page-whole-phone-prebuilt, run 51986699115 at 0d1ee9877: artifact `page-whole-phone-apks` holds page-whole.apk (sha256 5a4e06c8…f6470, 9 663 585 B) and compose.apk (6a127363…c5f688, 34 115 492 B), each for arm64-v8a and x86_64, plus dbts_a1, COMMIT, libs.txt and SHA256SUMS. The dry run used those files with GRADLE and NDK unset: 8 of 8 visits counted, both mutants void, 5 minutes.
- Command: `PAGE_APK=kit/page-whole.apk lab/page-whole/cost/run.sh kit/dbts_a1.sbnd kit/dbts_a1.metadata.json kit/compose.apk` (ADDR=, CHROME=).
- Limits: the arm64 libraries were built and listed but not run on any arm64 device. The first CI run (51984080534) failed in Compose's arm64 decoder script and was fixed.
- scripts/gate.sh could not run here: its prerequisites step stopped because wasm-pack is not installed. CI's gate does not run on a PR into the kit's branch. The comment budget and the line-doc size were checked by hand.
- In plain words: GitHub builds both apps once and keeps them with their fingerprints. The laptop downloads them and runs one command, and the app is told which server to use when it starts.
