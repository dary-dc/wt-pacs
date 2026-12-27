state: done
started: 2026-12-26 23:21 UTC
heartbeat: 2026-12-27 00:15 UTC
by: zsKYMsGp
outputs: claude/list-under-cubic ad46ded20, PR 1041 (draft into claude/list-in-the-product)

## Resume

2026-12-27 00:13 UTC: bb1ab7f8a8: set 1 ran (r150 SMALL, 36 visits): L/T 1.010, test 2 fails, trial stopped as pre-registered; B/T 0.847. Next: gate, draft PR into claude/list-in-the-product, cause row + review appended, ledger done
2026-12-26 23:38 UTC: cc1a4388d: protocol pushed before any counted row. Running sets 1-2 (SMALL r150, then the opening) via scratchpad sets12.sh -> lab/want-message/rows/under-cubic-{small,opening}.jsonl; push rows as they land. Next: test 1 and 2, then sets 3-4
2026-12-26 23:32 UTC: 91b6cae4b on claude/list-under-cubic: --bound-asks lever (tested, mutated), rig product arms T/B/L/T-bbr/B-bbr, c725 link; pilot visits work. Next: pre-register docs/design/evidence/list-under-cubic.md, push, then the opening cell (JUMP, 60 rounds) and SMALL
2026-12-26 23:21 UTC: claimed. Next: the brief.

## Result

Done. Stopped by its own rule after set 1. Branch `claude/list-under-cubic` at `ad46ded20`, draft PR 1041 into `claude/list-in-the-product`. Page: `docs/design/evidence/list-under-cubic.md`, whose protocol `cc1a4388d` was pushed before any counted row. SMALL's measure was corrected in place during set 1 and is marked so.
Built: `--bound-asks` (lab-levers), the bound on a page that asks (step 1). Its test fails with the lever not read. The rig got the product arms T, B and L under `cubic-restart` and T-bbr and B-bbr under `bbr`, plus the c725 link and the page's messages up.
Measured: r150, 600 × 50 kB, 12 visits an arm, none VOID. Jump to frame 599: T 576 ms, B 488 (0.847 ×, under T in 12 of 12 rounds), L 581 (1.010 ×, under T in 6 of 12). Every L visit listed; no T or B visit did. No visit re-dialled and none had a frame twice. Not a test: L's whole series was viewable in 13.9 s against T's 26.5.
Test 2 fails for L (a ratio over 1.00 refutes it). So the trial stopped and sets 2–4 were not run: the opening's 60 a link, the gestures and c725 have no counted rows.
Verdict by the tests run: by link only. The switch off showed nothing in 12 visits, which is provisional without test 1. Step 1 passes its one test run. Step 3 fails.
Cause read, not measured: the build review's B1, where the walk ranks a later list's frames under those begun earlier. Its fix row is queued. LIST-IN-THE-PRODUCT-BRANCH's brief is amended so that the fix review must append the rerun. No WebSocket trial was appended, since the list did not pass.
Gate: stops at its prerequisites (no WASM pkg, nothing installed). By hand: lib tests 216 default and 242 with lab-levers, comment budget, line docs at 12 288. CI did not run. Limits: one 4-core container, headless Chromium, relay at 20 Mbit/s, no loss, no phone.
For the owner: under the release's network setting the list did not make the quick jump across small images faster than today (0.58 s both). The rule said it must not be slower, and it was slower by 5 ms, so it stays off. A known ordering flaw is the likely reason, and its fix is queued with this check owed again.
