state: done
started: 2026-12-28 01:36 UTC
heartbeat: 2026-12-28 02:52 UTC
by: aQPzQua4
outputs: claude/route-a-phone-kit-2-fix, f84cdae05, PR 1086

## Resume

2026-12-28 02:34 UTC: fbf3f0ac0 pushed; dry run 52206690095 still running (the sitting). Then its section in links-on-a-phone.md and finish.
2026-12-28 02:14 UTC: fbf3f0ac0 pushed; waiting on dry run 52206690095 (gh api repos/dary-dc/wt-pacs/actions/runs/52206690095). Then its section in links-on-a-phone.md and finish.
2026-12-28 02:04 UTC: Dry run 52203878176 on 954d33765 failed: cdp.py's version check raised on a browser not yet listening (cost visit). Fixed in the new head (30 s wait, tested, mutated); kit socket alone seen on the emulator, wrong package refused (exit 3). Next: read the new run on this branch, add its section to links-on-a-phone.md, finish.
2026-12-28 01:43 UTC: 954d33765 pushed (code ea2ec7ca8 + protocol amendment); draft PR 1086 into claude/route-a-phone-kit-2. Local gate full: refused at prerequisites (no built WASM client; building it downloads tools); lab part running. Next: read dry run 52203878176 (gh api actions/runs/52203878176), add its section to links-on-a-phone.md §The dry run, finish.
2026-12-28 01:40 UTC: ea2ec7ca8 on claude/route-a-phone-kit-2-fix: B1, B2 (code), M1, M2 fixed with tests, each failing on a3b295fe9; the workflow runs on this branch. Next: protocol amendment for B2 in docs/app/evidence/links-on-a-phone.md, read the dry run (gh api actions runs on the branch), draft PR into claude/route-a-phone-kit-2.
2026-12-28 01:36 UTC: claimed. Next: the brief.

## Result

B1, B2, M1, M2 closed on `claude/route-a-phone-kit-2-fix` at `f84cdae05`, draft PR 1086 into `claude/route-a-phone-kit-2`; not merged.
B1: the browser gets `--remote-debugging-socket-name=wtpacs_kit_devtools_remote` and `socket_of browser` uses it. `cdp.py` reads `/json/version` before every call, waiting up to 30 s for an answer, and refuses with exit 3 unless the arm's package answers. `read.py`'s browser proof is false when no package answered.
B2: the fill's δ in s a GiB (the burn thread's ticks ÷ the cost visit's GiB, paired by round), and a line saying whether it is under the 2.8 s a GiB port − journal gap. The protocol's first outcome row now needs that, else "not resolved at this size", nothing proposed. Amended in place, dated 12-28, before any counted run, old words quoted.
M1: δ's pairs keyed by round. M2: a renderer counts only if its `:<pid>_<n>` is the app's pid in the same sample.
Tests: 4 new in read_test.py and 4 in the new cdp_test.py. Each fails on a3b295fe9's code. Mutants of each fix fail.
Dry run 52206690095 (API 36 emulator, one round, 256 MiB): 12 of 12 and 4 of 4 exact and proved. The only DevTools socket is the kit's. A wrong package (`com.android.chrome`, named only as the package to refuse) gets exit 3. The fill's δ is 1.28. Recomputed from the committed rows, it was 0.68 and 3.16 in the two earlier runs, so on the emulator one round decides nothing.
The first attempt (52203878176) stopped because the check ran before the browser listened; fixed by the 30 s wait.
Local gate: the full gate refused at prerequisites (no built WASM client, and building it downloads tools). The lab part is green, log in this row's folder.
In plain words: the test can no longer touch your everyday Chrome. It now checks whether it is precise enough to tell the two links apart before it may say the simpler one is enough.
