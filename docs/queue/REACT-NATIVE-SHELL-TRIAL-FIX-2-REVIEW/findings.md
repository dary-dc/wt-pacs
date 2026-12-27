# REACT-NATIVE-SHELL-TRIAL-FIX-2-REVIEW: findings

Blind review, 2026-12-27, of REACT-NATIVE-SHELL-TRIAL-FIX-2: `claude/shell-react-native` `15e792c82..60ed4b3a9` (PR 1006,
draft, into `claude/app-docs-gather`), against its brief (B1 and m2 of `REACT-NATIVE-SHELL-TRIAL-REVIEW/findings.md`) and
§Reviews. The reviewer wrote none of the work.

## Checked, and holding

* **Only the brief's files changed** (`git diff --stat 15e792c82 60ed4b3a9`): `docs/app/evidence/shell-react-native.md`,
  `docs/app/README.md`, `docs/lines/app.md`, and the re-run's four files under `run-52020024786-15e792c82/ios/` (the same
  four the other iOS runs commit). Three commits, author and committer as CLAUDE.md names, no trailer.
* **Each corrected sentence against the rows** (*measured*, `REACT-NATIVE-SHELL-TRIAL-REVIEW/recount.py` run on the
  branch's committed rows at `60ed4b3a9`): Android, runs 51987803708, 51991751345, 51997414594: 32 read-backs each, every
  one `worst` 1, both arms: 96 of 96, as §Trial's `fill` cell, the `cine` cell, the verdict, README's row and PR 1006's
  body say. `fill` and `cine` received 56, exact 56, inexact 0 in every visit (the hash check, which the cells keep). Renderer
  in all 24 Android visits "Android Emulator OpenGL ES Translator (Google SwiftShader)". iOS `worst` 0 in every read-back.
* **The check cited** is the one that fails: `client/viewer/check.mjs` 557 at `956fa267d`,
  `say(!b.error && b.worst === 0, ...)`. **The verdict's reasoning** follows the protocol's own outcome, verbatim: "a check
  that fails in both → the plain shell's defect, not React Native's". Viability unchanged; iOS's cell unchanged.
* **Corrected in place**, as `docs/adr/disk-access.md` §2: the old text kept, the refuting rows and the corrected claim
  beside it, dated. No "read-backs equal" or "every image exact" left on the branch but iOS's, which holds.
* **The iOS re-run** (`gh api`): run 52020024786 attempt 2, iOS job success 2026-12-27 04:17:53 UTC at `15e792c82`; attempt
  1's iOS job failure. Artifact 17953638379's `rows.jsonl`, `apps.jsonl`, `device.txt`, `Podfile.lock` are byte-equal to
  the committed four. Recounted: 12 rows (6 a arm), `fill` and `cine` 56 of 56 exact, 32 read-backs all `worst` 0, sizes
  1179×1998 and 1179×2277 (plain at both), as the page says. No harness fix was built, as the brief asks on green.
* **Line doc**: a scratch merge of `60ed4b3a9` onto `claude/app-docs-gather` (`863b412e6`) is clean; `docs/lines/app.md`
  12 287 bytes, every line doc within the gate's 12 288. Docs only: the gate was not run here and CI starts no run
  (the workflow ignores `docs/**`).

## Blockers

None.

## Minors (no fix row)

* **m1.** The tip run's Android job (52020024786 attempt 1, artifact 17941421422, 23:08 UTC) is not committed nor counted:
  recounted here, its 32 read-backs are also all `worst` 1 on SwiftShader, so it agrees with the correction (128 of 128
  with it). Worth committing beside the iOS rows when the branch next changes.
* **m2.** The plain words' "differed from the decoded one by one level of 256 in places": the rows carry only each
  read-back's `worst`, not how many pixels differ, so "in places" is not measured (ANDROID-PAINT-ONE-LEVEL-CAUSE may say).
* **m3.** PR 1006's body carries the correction but not the iOS re-run's green; the page and the line doc do.

ready to merge: claude/shell-react-native, 60ed4b3a9
