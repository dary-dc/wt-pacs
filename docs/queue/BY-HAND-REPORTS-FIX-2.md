state: done
started: 2026-12-23 18:49 UTC
heartbeat: 2026-12-23 18:57 UTC
by: L7haXYbo
outputs: claude/host-by-hand 200ed05dc, PR 758; mutant claude/host-by-hand-fix-2-mutant-folder 1469752a9

## Resume

2026-12-23 18:54 UTC: fix b7ce8da66 green on 4 runners (run 51411305241); mutant red at count (run 51411339463); docs 200ed05dc pushed. Next: gate log, read run at 200ed05dc, done.
2026-12-23 18:50 UTC: fix b7ce8da66 pushed on claude/host-by-hand; folder mutant 1469752a9 on claude/host-by-hand-fix-2-mutant-folder pushed. Next: read both by-hand runs (gh api repos/dary-dc/wt-pacs/actions/runs?head_sha=...), correct server-alone.md l.188 sentence, line doc, done.
2026-12-23 18:49 UTC: claimed. Next: the brief.

## Result

M1 closed on `claude/host-by-hand` (PR 758, draft, into `claude/deploy-from-zero`): `b7ce8da66` puts the reopen's two line counts in `by-hand.yml` on two lines, so each one stops the `set -e` script. The `&&` is gone and nothing is added. `200ed05dc` corrects `server-alone.md` in place (the earlier folder mutant was red at the `[emerg]` check, not at the count) and adds this rerun. The line doc says "fixed 4 times".
*Measured*: `by-hand.yml` passed on all four runners at `b7ce8da66` (run 51411305241) and at `200ed05dc` (run 51412086949). Each job with reports on shows `[ 1 = 1 ]` and then `[ 2 = 2 ]` after the reopen, with the folder owned by www-data or nginx at 700.
The folder mutant: the fix with the folder root's again, one x86-64 1.24.0 runner, on `claude/host-by-hand-fix-2-mutant-folder` at `1469752a9`, run 51411339463. It is red at `[ 0 = 1 ]`, the new file's count, before `stat` and the `[emerg]` grep.
Fixtures: GitHub's runners only, with one rotation done by hand. No host and no phone.
Not run here: `scripts/gate.sh` stopped at its prerequisites because this container has no built WASM client (gate.log). The change is to the workflow and the docs only. A scratch merge onto `claude/deploy-from-zero` was clean, the line docs are within 12 288 bytes and the comment budget passed.
Left as found: the `mv … && nginx -s reopen && sleep 2` line is also an `&&` list. A failure there is now caught by the counts that follow it, which stop the script.
For the owner: the test that renames the reports file and asks nginx to start a new one now really fails if a report does not reach the new file. Before, that check could fail without stopping the test.
