# MIGRATION-DOCS-INTO-RELEASE-FIX-REVIEW: findings (2026-12-22)

Reviewed blind (a session that wrote none of it): `claude/migration-docs-review` `45954012a`, its three first-parent commits over
`53baca07f`, against `docs/queue/MIGRATION-DOCS-INTO-RELEASE-REVIEW/findings.md`. `claude/release-v0` at `aa8e4958e` (unmoved).
Fixtures: one cloud container (a partial clone, no lab host, no browser run here) and CI's run on GitHub's runner; measured = redone here.

## What was checked, and how (measured)

* **Scope**: `git diff --stat 53baca07f 45954012a`: six files, all under `docs/`; no code, lab or `docs/transport/design.md` change.
* **`77a08017e` (M1, m1)**: parents `53baca07f` and `059adb62b`, the tip of `claude/network-change-theory`. `git merge-tree` redone:
  one conflict, `docs/lines/codecs.md`, resolved as `53baca07f` has the file (codecs.md unchanged by the merge). The merge's
  `network-change.md` change is line for line the study's own (`363ae8df5..059adb62b`, diffed: identical), so no study word
  changed. T8 restores all four items `53baca07f` dropped (the 3 s stall not queued, a switch offset per round in PR 590's driver,
  an advocate per option, the lab host serving the page) and adds the page's build named, which is SPLIT-RUN-PROTOCOL-FIX-2-REVIEW's m1
  (its status file, state done). Dropped from T8: "the fix of §7's protocol and its review", both done. M1 and m1 closed.
* **`69c3fa164` (B1)**: three one-line pointer edits. `3687932f5` exists, holds `lab/switch-client/`, and is PR 585's head
  (`claude/native-migration-cli`, open). The quote in `migration-mechanics.md` §5 is verbatim against `docs/adr/stream-shape.md`
  line 6; only the link target changed, to `../../adr/stream-shape.md#asks-first-2026-12-02`, which resolves (heading at line 28). B1 closed.
* **`45954012a`**: `docs/lines/release.md` only, the PR 592 entry; 12 280 bytes, within 12 288.
* **`scripts/check_links.py`**: here, 3 unresolved on both `45954012a` and the release's `aa8e4958e`, the same three (archive pages
  this partial clone lacks): no worse. In CI on `45954012a`: 0 unresolved.
* **CI**: run 50926717318 (gate, `claude/release-migration-docs-review` at `45954012a`): gate and deploy success; `GATE OK in 943 s`,
  the one skip the workflow allows (the viewer's cross-codec arm and Firefox). Read from the job log, not the badge.
* **Commits**: author and committer dary-dc on all three; no trailer or session line.

## Findings

No blocker, no major, no minor.

* **n1**: `45954012a` drops "the native switch client (PR 585), which two paths name" from release.md's owed list. The two paths
  now name PR 585's commit and `docs/lines/native.md` still owes the client, so nothing is lost; the release itself still lacks `lab/switch-client/`.
* **n2**: release.md is 8 bytes under the line-doc limit; its next edit must shorten something.
* **n3**: release.md says "owed: their review"; true until this result lands. Not edited here: the branch is the review's, and
  an edit would move the commit CI read. The coordinator updates the line at the merge.
* Carried, unchanged: the first review's m2 (a study's content, with PR 589 or OLD-BASE-AUDIT), n1, n2.

## Verdict

Ready to merge: `claude/migration-docs-review` `45954012a` into `claude/release-v0`, at the owner's word (§Merges).

For the owner: the first review's three fixes do what it said, and nothing else. The missing study fix is merged unchanged, the four
dropped to-do items are back, and three broken pointers now resolve without changing a study's words. CI's full check is green on
that exact commit. It can go into the release when you say so.
