state: done
started: 2026-12-25 20:27 UTC
heartbeat: 2026-12-25 21:39 UTC
by: q6U4jpSk
outputs: claude/iphone-cell-kit 1a3e83584, PR 896

## Resume

2026-12-25 21:21 UTC: 2026-12-25 21:22 UTC: code, page, PR 896 body pushed (dc1377368); container restarted. Next: CI run 51843741653 (iOS 26 job still running), its faults into the page's dry run, done
2026-12-25 20:36 UTC: 2026-12-25 21:10 UTC: lab gate OK (quick, no browser); full gate stops at prerequisites (no WASM build in this container); mutants 25/25 at ee7b3cb45 on the ledger. Next: wait CI run 51843741653 (gh api runs/51843741653), its faults step into the page, PR 896 body, done
2026-12-25 20:31 UTC: 2026-12-25 21:00 UTC: B1–B3 code and page pushed (500455b8e, dc1377368). Next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/IPHONE-CELL-KIT-FIX/gate.log), scratch merge line-doc size, CI run 51843741653 read, PR 896 body, done
2026-12-25 20:29 UTC: 2026-12-25 20:50 UTC: B3 code+tests pushed (500455b8e; 32 tests, 25 of 25 mutants killed; dry-run rows re-read: rows 1,2,4 reached, 5–8 not read). Next: the page (§The way, §By hand, table's last column, theory U line, dry run m1/m3), line doc, gate, PR 896 body
2026-12-25 20:28 UTC: 2026-12-25 20:35 UTC: brief, findings, cell.py read; on claude/iphone-cell-kit at 388078c0f. Next: B3 (kill before hello, tests + mutants), then B1 (device gate, page), B2 (leads-to per decision.md §4)
2026-12-25 20:27 UTC: claimed. Next: the brief.

## Result

Done 12-25 21:45 UTC on `claude/iphone-cell-kit` (draft PR 896 into `claude/app-shell-phone-cell`, body rewritten), commits 500455b8e, dc1377368, 1a3e83584. Not merged.
* B3: `cell.py` reads the shell's kill note before the page's hello (a kill before the hello was voided; now row 1). 13 new tests: kill by a row never sent, kill before hello, the three voids (key not taken, away under 30 s, return error) with a void visit's stall not counted, the return's frame owed, a paint over 20 s, the largest-peak web process, the ratio on `dbts_a1` only, and m2's bounds (2 s, 10 s, 1.05 ×, 1.50 ×, each side). 32 tests pass; 25 of 25 mutants killed (`docs/queue/IPHONE-CELL-KIT-FIX/mutants.txt`).
* B1: on rows whose `device` is not `phone`, the reader reads rows 1–4 only and prints "rows 5–8: not a phone's: not read". The page's §The way and §By hand: GitHub's simulators (rows 1–4, behaviour); the borrowed-iPhone-and-Mac steps removed (in git at 388078c0f); a free cloud trial named (AWS Device Farm, BrowserStack, Sauce Labs trials) for at most rows 1, 2, 4, 5, never 6–8, built only on the owner's word.
* B2: rows 1, 2, 5, 6 now lead where decision.md §4 says (no page, or wait for WebKit); U is a marked *theory* line beside the table for the owner.
* m1, m3: the failed faults jobs said; the tip's CI run 51843741653 (500455b8e, iOS 26.5 simulator, behaviour only) is green: alter row 4, stall row 2, kill row 1; the whole sitting 8 of 8 with every memory read, none of rows 1–4. Its rows committed.
* Seen: Safari's `dbts_b_max` steps tab reloaded during its 40 s away on the simulator (a second hello). It is the yardstick's kill, not the page kept's, and the ratio uses `dbts_a1` only, so no fix is owed.
* Gate: `scripts/gate.sh --quick --no-browser --parts lab` OK; the full gate stops at its prerequisites here (no WASM build in the container); CI's gate did not run (PR into a non-release branch). Scratch merge onto the target: line docs under 12 288 bytes.
* Kept untried: `sign.sh`, `cell.sh`'s `DEVICE=` path and `cell.py --xctrace`, which belong to the removed way.
Owner: a free cloud trial is the only phone in reach and the account would be yours. Say if you want one opened; otherwise rows 5–8 stay open. Also say whether to delete the untried phone path.
