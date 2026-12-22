state: done
started: 2026-12-22 00:17 UTC
heartbeat: 2026-12-22 00:22 UTC
by: imCYtsTH
outputs: claude/product-lab-boundary b32a2cc05, PR 598

## Plan
Brief: close PRODUCT-LAB-BOUNDARY-REVIEW's M1, M2, m1-m4 (and n1-n3, cheap) in `docs/paths-inventory.md` §Product and lab
on `claude/product-lab-boundary` (PR 598); mark B1 decided (the owner, 12-22: telemetry is product code, TELEMETRY-INTO-PRODUCT).
1. Unshallow the clone; re-verify each finding in git before writing it (M1's commit, m1's two commits, m2's patch count,
   m3's quotes, n1-n3's counts). A finding that does not reproduce is left out and said so.
2. M2: write the proposed grep (literal `lab/` and `"lab"` as a path component), run it on this tree, show it hits
   `deploy/agent.py:14`; state what it still cannot catch (a name built from a variable). The check is proposed, not added
   to `check_lab_absent.sh` (structural: the owner decides).
3. Edit the section in place (corrections, not appends); B1's proposal marked decided with the date and whose.
4. check_links / gate --quick on the docs; line doc `docs/lines/release.md`; push; draft PR exists (598) so update it.
Rules out: changing code or the gate; merging.

## Resume

2026-12-22 00:20 UTC: corrections pushed b32a2cc05 on claude/product-lab-boundary (PR 598); check_links 0 unresolved; next: scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/PRODUCT-LAB-BOUNDARY-FIX/gate.log, then done
2026-12-22 00:19 UTC: findings re-verified in full history (M1, m1, m2, n1-n3 reproduce; m3's first quote is in the ADR at line 899, not §13); grep evidence pushed; next: edit docs/paths-inventory.md §Product and lab on claude/product-lab-boundary
2026-12-22 00:17 UTC: claimed. Next: the brief.

## Result

Done. PRODUCT-LAB-BOUNDARY-REVIEW's M1, M2, m1-m4 and n1-n3 are closed in `docs/paths-inventory.md` §Product and lab on `claude/product-lab-boundary` `b32a2cc05` (PR 598, body updated). Each finding was re-verified in the full history (8 851 commits) before it was written. Every one reproduced except half of m3: "the port is a proposal" is in the ADR, but under *Next round for the readers*, item 4, not §13. Both locations are now quoted.
M1: B1 cites `d8c177f07`, a lab-host change that is in both parents of `a7a6e2d02`. Both sides were lab instruments. B1 is marked decided (the owner, 12-22).
M2 (measured, at e4c90544a): the third search, `(^|[^A-Za-z0-9_.-])lab/|["']lab["']` outside lab/ docs/ gate CI *.md with comment lines dropped, catches B13's `deploy/agent.py:14`. It hits 41 files in all, so its allow-list is tens of files. It cannot catch a path built from a variable, the environment, a joined string or a `..` walk, and the section says so. Hits: `docs/queue/PRODUCT-LAB-BOUNDARY-FIX/grep.txt`.
Checks: check_links 0 unresolved. `gate.sh --quick` stops at its prerequisites here (the WASM transport pkg is not built). No CI workflow runs on this branch. Documents only. Line doc `docs/lines/release.md` updated.
Fixtures: none. One tree, text search and git history. Nothing timed.
In plain words: the inventory's two errors are fixed. Today's clash came from two lab measurement changes, not a product rewrite. The proposed gate search now catches the deploy agent's import, but it needs a long exception list and cannot see paths a program assembles at run time.
Owner decision: none new; PRODUCT-LAB-BOUNDARY-FIX-REVIEW is next.
