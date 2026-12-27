state: done
started: 2026-12-27 02:47 UTC
heartbeat: 2026-12-27 04:06 UTC
by: EPPeMRos
outputs: claude/react-native-runs-the-page-review 0f5b31fcf (review runs 52046951968, 52050304797, 52051088519); findings docs/queue/REACT-NATIVE-RUNS-THE-PAGE-TRIAL-REVIEW/findings.md; fix rows appended

## Plan

Blind review (this session wrote none of the trial), of `claude/react-native-runs-the-page` 4fcf98491 (PR 1011) against
the trial's brief and plan, by §Reviews:
* C1: each `client/` module in the app diffed against `claude/release-v0` 2c2fc1849 (and the release's tip now); the
  bundle-time rewrite (`transformer.js`) read for what it changes; `unchanged.sh` and its mutant rerun here.
* C7: the built app read, not the file lists only: the APK's dex classes and the iOS binary's links from the CI
  artifacts, if kept; otherwise from a rebuild in CI on a review branch.
* The mutants redone: the verdicts recomputed from the committed rows with `verdict.mjs`; each check broken once
  more by a mutant of my own where the rows allow it; the app's own mutants rerun in CI on
  `claude/react-native-runs-the-page-review` (a new workflow file, that branch only).
* The page: protocol pushed before the first counted run (70e6fffa2 before 52020444626's commit), rows match the
  claims, numbers recomputed, scope kept; nothing outside the brief changed; the simpler form looked for.
Ends "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-27 03:51 UTC: 03:51 UTC: waiting on run 52050304797 (Android, its dex read) and the run on 4e955db84 (iOS read); then rows to docs/queue/<ROW>/, findings final, fix rows.
2026-12-27 03:32 UTC: 03:32 UTC: run 52046951968 iOS: every check holds and every mutant fails in both launches; its Mach-O read stopped after hermesvm (grep under pipefail), fixed 4e955db84. react-android 0.89.1's AAR names no android.webkit.WebView (CookieManager, MimeTypeMap only): the APK's one WebView type is another library's. Runs 52050304797 (Android dex read) and the next (iOS read) going; artifacts of 52046951968 in /tmp/claude-0/art. Next: read both, commit rows to docs/queue/<ROW>/, fix rows.
2026-12-27 03:24 UTC: 03:24 UTC: run 52046951968 Android: C1-C6 hold and mutants fail in launch 1; launch 2 C2 false (netstats.txt holds no rb row for the uid though 56 filled: the instrument, B3); the APK's dex names android.webkit.WebView once, the instruction read failed (grep under pipefail), fixed 8e990c58e, its run going. iOS of 52046951968 still in its rounds. Next: both runs' artifacts; which class names WebView.
2026-12-27 03:04 UTC: 03:04 UTC: still waiting on run 52046951968; next: its artifacts (review-android, review-ios: webview-read.txt, verdict.jsonl), then findings.md and the fix rows.
2026-12-27 02:54 UTC: 02:54 UTC: findings so far (not pushed as a file yet): B1 C1 blind to bundle-time changes + wasm-glue.js stand-in unlisted; B2 §1, The answer and docs/app/README.md's row not corrected to the measured result; minors: Fixtures and limits stale, launch 2's netstats cumulative, C2 mutant's change unlabelled, client/native from the base branch not the release. Merge onto app-docs-gather clean, line docs and comment budget ok. Waiting on run 52046951968.
2026-12-27 02:53 UTC: 02:53 UTC: C1 rerun here (holds; its mutant fails) and a mutant of my own: a bundle-time rewrite of controller.js in transformer.js passes C1 (B1 candidate, with wasm-glue.js's unlisted stand-in). Review branch claude/react-native-runs-the-page-review 571a165a1: the trial's workflow copied, its built app read for a web view; run 52046951968 going. Next: wait (gh api repos/dary-dc/wt-pacs/actions/runs/52046951968), read out/webview-read.txt and verdicts of both artifacts, then findings.
2026-12-27 02:50 UTC: 02:50 UTC: read lib.rs, HybridCore.cpp, view-scope.js, painter.js, App.js, metro/transformer, unchanged.sh, verdict.mjs; protocol 70e6fffa2 before the counted run; verdicts recomputed from committed rows equal (52020444626, 52024681096; only done.json absent in the latter); found: wasm-glue.js swapped but not in the list. Next: npm ci + C1 mutants locally (/tmp/claude-0/rn worktree at 4fcf98491); review branch claude/react-native-runs-the-page-review for a CI rerun that reads dex/Mach-O for web view.
2026-12-27 02:47 UTC: claimed. Next: the brief.

## Result

Done (review, blind): `claude/react-native-runs-the-page` 4fcf98491 (PR 1011) not ready to merge: three blockers, fix rows appended (REACT-NATIVE-RUNS-THE-PAGE-TRIAL-FIX and its review). Findings and raw rows: `docs/queue/REACT-NATIVE-RUNS-THE-PAGE-TRIAL-REVIEW/`; the rerun's workflow on `claude/react-native-runs-the-page-review` 0f5b31fcf (no PR; not to merge).
Checked: protocol 70e6fffa2 before the counted run; verdicts recomputed from the committed rows equal; deliveries and bytes recomputed; C1 and its mutant rerun here; merge onto claude/app-docs-gather clean, line docs and comment budget ok.
Mutants redone (*measured*, behaviour only; the trial's fixtures: dbts_a1, 56 HTJ2K frames, Android 36 emulator under SwiftShader, macos-15 iOS simulator): runs 52046951968, 52050304797, 52051088519, 12 launches: every mutant fails; C1 runtime, C3 to C6 hold in all; C2 holds in 11 of 12.
C7 read in the built app (*read*): Android's dex names android.webkit.WebView only in androidx LinkifyCompat's static findAddress, nothing constructs or extends a web view; no iOS Mach-O (app, React, ReactNativeDependencies, hermesvm) links WebKit or names WKWebView. No web view on either system.
B1: C1 checks the work tree, not the bundle: a bundle-time rewrite of controller.js passes it (my mutant); client/decode/wasm-glue.js is swapped for a stub and missing from the list.
B2: the measured result did not reach §1, The answer or docs/app/README.md's React Native row (still derived; consumer.js still "changed").
B3: Android C2's byte reading failed once (no netstats row for the uid though 56 frames filled); the bytes are a cumulative per-uid bucket. Minors m1 to m6 in the findings.
Gate: not run here (no wasm-pack in this container; the review changed no product code); CI's gate did not run (no PR into release-v0).
For the owner, in plain words: the trial's main finding holds up when repeated twelve times: React Native runs our planning code unchanged, our Rust does the network inside the app, every frame arrives intact, uncopied and painted exactly, and the built app contains no web view on either system. What needs fixing is the bookkeeping: the check that our files are unchanged would not notice a change made while bundling, one swapped file was left off the list, the summary pages still carry the pre-trial wording, and one Android network-byte reading is unreliable. None of this changes the answer; it is all emulator and simulator, nothing yet on a phone.
