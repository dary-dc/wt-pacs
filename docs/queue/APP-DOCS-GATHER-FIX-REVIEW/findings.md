# APP-DOCS-GATHER-FIX-REVIEW: findings (2026-12-25, blind)

Reviewed: `claude/app-docs-gather` `aa62b4f8d` (PR 877, draft, into `claude/release-v0`), one commit on `71a22ae33`, against
APP-DOCS-GATHER-FIX's brief and `docs/queue/APP-DOCS-GATHER-REVIEW/findings.md`. Scratch merge onto the release's tip `851d5130c`:
clean, `df512c162` (tree `8c253dcea`), not pushed.

1. **Nothing else changed** (*measured*, `git diff --stat 71a22ae33 aa62b4f8d`): 9 files, the eight probe logs in the six folders B1
   names and `docs/lines/app.md` (one line); nothing outside them.
2. **The logs differ only in the home's spelling** (*measured*): `git diff --word-diff=porcelain` gives 31 removed and 31 added words;
   each removed line with `/Users/runner/` written `~/` equals its added line (31 of 31, 0 mismatches). No `/Users/runner` left under
   `docs/` at `aa62b4f8d`; no page quotes those lines.
3. **B1 closed** (*measured*, `repo-steps.log`): `scripts/check_personal_paths.sh` on the merged tree "no personal path", exit 0;
   on the release merged with `71a22ae33` (before the fix) exit 1 on the same logs; on the release alone exit 0.
4. **m1 closed**: PR 877's body (read by `gh api`) lists 838 under Stay open for `857e5ee20`, `f49d66796`, not under Replaces;
   `docs/lines/app.md` says the same in its 838 entry.
5. **The rest of the gate**: `check_links.py` 3 unresolved on the merged tree, the same 3 as the release alone (`docs/av1/queue.md`,
   `docs/cloud-queue.md`), exit 1 on both; comment budget ok; `docs/lines/app.md` 5 886 bytes. `scripts/gate.sh --quick --brief`
   stops at its prerequisites (no WASM client built in this container; a worker installs nothing): `gate.log`.
   CI did not run on `aa62b4f8d` (0 check runs, 0 workflow runs).

No blocker, no minor.

ready to merge: claude/app-docs-gather, aa62b4f8d
