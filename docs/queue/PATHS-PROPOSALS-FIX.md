state: done
started: 2026-12-21 23:11 UTC
heartbeat: 2026-12-21 23:14 UTC
by: AQqFjH2i
outputs: claude/paths-inventory, 720399b03, PR 595

## Resume

2026-12-21 23:14 UTC: B1 fe5dc4603, the rest 720399b03 on claude/paths-inventory (PR 595). Next: line doc date, status-file notes, ledger.py done.
2026-12-21 23:12 UTC: B1 closed at fe5dc4603 (release.md 11 921 bytes, line-doc step run). Next: M1-M3, m1-m6, n1-n3 in docs/paths-inventory.md on claude/paths-inventory, one commit.
2026-12-21 23:11 UTC: claimed. Next: the brief.

## Result

Done. `claude/paths-inventory` (PR 595, draft into `claude/release-v0`, not merged): B1 at `fe5dc4603`, the rest at `720399b03`.
B1: `docs/lines/release.md` 12 576 -> 11 921 bytes (PRs 509, 573, 580 and the deploy agent's review out, finished; git keeps them at `aa8e4958e`); the gate's line-doc step run: "line docs within 12 288 bytes".
M1: C14 is "kept by function: one path, a value" (`frame-session.ts:79-92`, default `:106`; the ring sized by the downloader, `downloader.js:816`), in the table and the proposal; out of group 3.
M2: D10 labelled **open** with `deploy/README.md:868`'s words; proposal: keep it beside the deploy until the owner chooses (moving it is choosing `label=disable`); in no group.
M3: C9's and S2's rules, one sentence each, marked proposed, still to be pre-registered by a session that runs nothing (the thresholds are this row's proposal, not sourced).
m1: every proposal now names against, deletes and undo; the 13 kept-by-function rows one line each (C14 joins them).
m2: the shared files named (groups 1/3/5 `consumer.js`, 2/3 `deploy/README.md`, 3/4 `server.rs`, `main.rs`) and the landing order. m3: X1 keeps the headers; the guard scoped to what needs a SharedArrayBuffer, in group 3 (*theory*).
m4: C10 says what both keys were for and that the need is not gone (`merge-readiness.md` H3: open owner trades), so its remove is choosing their default side; the cost is a re-port (80 files from the merge base); `readMin` named as session code. m5: S6 names the quinn-proto patch, `WHAT`, `patched/quinn-proto` lines, and the for. m6: D11's unsourced claim removed, the `CERT_PEM` door named, "keep, weakly".
n1: the deletes added (`image.yml:64,87`, `deploy/README.md:131,450`; `:374,439,441`, `web-files_test.sh:36`). n2: group 1 corrects the lab scripts. n3: C10's counts 3 scripts (2 READMEs) and 3.
Checked: each changed claim re-read at `aa8e4958e` (the release's tip at this run); `scripts/check_links.py` 3 unresolved, as on the release. Not run: the whole gate (documents only). Fixture: none, a reading.
In plain words: the branch passes the line-doc size check again, the two wrong proposals are corrected (C14 was one setting, not two paths; D10 is the owner's open SELinux choice), and the two "measure first" items now say which result keeps which path. One thing for the owner: C10's two keys are trades you left open, so removing them is a choice, not tidying.
