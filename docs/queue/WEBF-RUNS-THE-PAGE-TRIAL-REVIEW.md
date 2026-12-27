state: done
started: 2026-12-27 04:57 UTC
heartbeat: 2026-12-27 05:02 UTC
by: PWLiUxrJ
outputs: claude/work-ledger docs/queue/WEBF-RUNS-THE-PAGE-TRIAL-REVIEW/findings.md; claude/webf-runs-the-page cdce80abf3 (line doc), PR 1013; fix rows appended

## Plan

Decided: a blind review of PR 1013 at `2a74475502` (trial commits `6d153b71d8`..`2a74475502`), no product code. Steps, simplest first:
(1) the app holds no web view: `lab/shells/webf-page` pubspec, lockfile, Android and iOS build files grepped for webview_flutter, WebView, WKWebView;
(2) the raw rows: the three runs' artifacts downloaded by `gh api` and diffed against `lab/shells/webf-page/runs/`; §6's counts recomputed from them;
(3) each of §5's predicted cases read against its log line (both phones, both links), misses reported as written;
(4) the workflow by §CI machines (new file, push to its branch only, contents: read, no secret, actions pinned);
(5) the page was pushed before the first counted run (§5 at or before `6d153b71d8`); claims stay inside behaviour, no time quoted.
Ends "ready to merge: branch, commit" or fix rows plus their reviews in the queue file. Findings in `docs/queue/WEBF-RUNS-THE-PAGE-TRIAL-REVIEW/findings.md`.

## Resume

2026-12-27 05:00 UTC: artifacts of runs 52047931555 52049234462 52050445792 match committed rows; cases read against logs; a 4th run 52051755533 unreported; Android-over-HTTP miss cause contradicted by rows. Next: findings.md, fix row + review in queue file, ledger.py done
2026-12-27 04:58 UTC: plan pushed; app read (no web view in pubspec.lock, main.dart, run.sh, workflow). Next: download artifacts of runs 52047931555 52049234462 52050445792, diff against lab/shells/webf-page/runs/, read §5/§6 of docs/app/evidence/webf-runs-the-page.md
2026-12-27 04:57 UTC: claimed. Next: the brief.

## Result

Blocked on its own findings: two blockers, fix rows appended (not merged; ready to merge only after WEBF-RUNS-THE-PAGE-TRIAL-FIX and its review).
Reviewed PR 1013, `claude/webf-runs-the-page` at `2a74475502`; findings in `docs/queue/WEBF-RUNS-THE-PAGE-TRIAL-REVIEW/findings.md`.
Holding: the app has no web view (pubspec, both lockfiles, main.dart, template); the committed rows of runs 52047931555, 52049234462, 52050445792 equal their artifacts byte for byte; §5 unchanged since `7efcfd091b`, before the first run; every §6 case matches its log line (Worker at view.js:25 via viewer.js:59; assets: import and scheme failures; APIs undefined; webgl2 null; 12/15 imports from files; toucharea 1/12/1 on the iPhone); WebF's source lines quoted are as cited in the 0.24.27 archive; the workflow meets §CI machines.
B1 (measured, from the rows): the Android-over-HTTP miss is blamed on listeners not yet attached, but the probe's listeners were attached at 1.2-1.7 s, drags at 4.0-6.9 s, WebF's onLoad at 10.3-12.8 s; no event reached even <webf-toucharea>. Cause unknown (no touch before onLoad is a hypothesis); "Android and iPhone agree in every case" is false for that cell.
B2: a fourth successful run, 52051755533 at `fa549bc6c4` (run 3's code), is unreported; its rows agree with run 3.
Minors m1 (cite §5's commit), m2 (slider and inset predictions missed in form, not reversed).
Fixtures: WebF 0.24.27, Flutter 3.41.9 debug; one Android API 36 emulator, one iOS 18.6 simulator; behaviour only.
Line doc `docs/lines/app.md` updated (`cdce80abf3`), within size on the merge onto `claude/app-docs-gather`. No gate run: docs-only change by this row.
For the owner: the trial's results hold as written, except one explanation. On Android over plain web loading, the page's touch handlers were in place but WebF still passed no touch to them, even inside its own touch element; the trial said the handlers weren't there yet, which its own logs contradict. A fourth run was also left out. A docs-only fix row corrects both; WebF's rank does not change.
