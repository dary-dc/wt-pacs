state: done
started: 2026-12-27 03:46 UTC
heartbeat: 2026-12-27 04:18 UTC
by: xFDCrR6k
outputs: claude/shell-react-native 60ed4b3a9, PR 1006

## Resume

2026-12-27 03:59 UTC: docs done at 31faa1e33, PR 1006 body corrected; waiting on the iOS re-run of run 52020024786 (in progress since 03:46)
2026-12-27 03:48 UTC: claim corrected (ffed87775), line doc trimmed within size on a scratch merge onto claude/app-docs-gather (31faa1e33), PR 1006 body corrected; next: wait on the iOS re-run of run 52020024786
2026-12-27 03:48 UTC: claim corrected at ffed87775 on claude/shell-react-native; iOS job of run 52020024786 re-run requested 03:48; next: read the re-run, PR 1006 body, scratch merge onto claude/app-docs-gather and line-doc size
2026-12-27 03:47 UTC: claim corrected at ffed877753 on claude/shell-react-native; iOS job of run 52020024786 re-run requested 03:48; next: read the re-run, PR 1006 body, scratch merge onto claude/app-docs-gather and line-doc size
2026-12-27 03:46 UTC: claimed. Next: the brief.

## Result

Done on `claude/shell-react-native` at `60ed4b3a9` (PR 1006, body corrected). B1: the claim is corrected in place in
§Trial's Android `fill` and `cine` cells, its verdict and its plain words, in `docs/app/README.md`'s row and in the line
doc. Recounted from the committed rows (*measured*): 96 of 96 Android read-backs have `worst` 1, iOS 0 in every one. The
viewer's check fails that (`client/viewer/check.mjs` 557) in both arms, so by the protocol it is the plain shell's defect.
The viability verdict and iOS's cell stand. m2: the failed iOS job of run 52020024786 was re-run once and came back green:
12 visits, `fill`/`cine` 56 of 56 exact, `worst` 0. Its rows are under `run-52020024786-15e792c82/ios/`. No harness fix
was built. Fixtures: API 36 emulator (SwiftShader) and iOS 18.6 simulator on GitHub's runners, `dbts_a1`, behaviour only.
Checked: a grep of the branch finds the corrected phrases; the only "read-backs equal" left is iOS's, which holds. The
line doc is 12 287 bytes on a scratch merge onto `claude/app-docs-gather` (it was 12 396, trimmed). These are docs-only
changes: the full gate was not run and no CI run was started (the workflow ignores `docs/**`).
In plain words: on the Android emulator the picture on screen was one shade off the decoded picture in places, in the
plain app and in React Native alike. Our own check counts that as a failure, and the trial had reported it as a pass. It
is now written down as a failure that React Native did not cause, and its cause has a row of its own. React Native's
verdict does not change. The iPhone run that had failed to start came back green when re-run once.
