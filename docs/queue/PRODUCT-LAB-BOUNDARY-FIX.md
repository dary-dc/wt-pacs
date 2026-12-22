state: started
started: 2026-12-22 00:17 UTC
heartbeat: 2026-12-22 00:20 UTC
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
