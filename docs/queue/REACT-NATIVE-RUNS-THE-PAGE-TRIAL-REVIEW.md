state: started
started: 2026-12-27 02:47 UTC
heartbeat: 2026-12-27 03:51 UTC
by: EPPeMRos
outputs: claude/react-native-runs-the-page-review 4e955db84 (CI runs 52046951968, 52050304797, next)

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
