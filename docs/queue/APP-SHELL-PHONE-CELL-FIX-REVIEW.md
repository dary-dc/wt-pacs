state: done
started: 2026-12-25 02:41 UTC
heartbeat: 2026-12-25 02:47 UTC
by: HCpgKPoQ
outputs: findings docs/queue/APP-SHELL-PHONE-CELL-FIX-REVIEW/findings.md on claude/work-ledger; reviewed claude/app-shell-phone-cell f76be0311, PR 844; APP-SHELL-PHONE-CELL-FIX-2 appended

## Resume

2026-12-25 02:43 UTC: 02:58 UTC: reviewing f76be0311 (fix e.g. fa97dcebe..f76be0311); B2 recomputed (1.90x matches), costs_test mutants run (2 non-equivalent survivors noted); next M2, M1, B1 pages, then findings in docs/queue/APP-SHELL-PHONE-CELL-FIX-REVIEW/findings.md
2026-12-25 02:41 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25: reviewed blind `claude/app-shell-phone-cell` `f76be0311` (PR 844), the fix `fa97dcebe..f76be0311`. Not ready to merge: one blocker, one major; APP-SHELL-PHONE-CELL-FIX-2 and its review appended. Findings: `docs/queue/APP-SHELL-PHONE-CELL-FIX-REVIEW/findings.md`.
Closed: B2 (before-launch pids out; kills by package only in the arm's own; the emulator's 1.90 × (1.71–2.05), 1.49 × after, B ÷ K 1.10 × recomputed here from the committed samples, *derived*, as the page says; the dry-run rerun's kept rows reproduced exactly from its artifact's samples less pids 3897, 4023); M2 within the page; M1 (plan §A to the laptop, `638cc5323`); B1 (`udp_dropped.sh` read and its run 51691446433 read: rule in and out, 0 QUIC sessions, 5 of 5 visits 0 frames; no fallback, read in the code).
New B1: the plan's A3 table still says "2.12 × or under … stands" where the page that says it is that table says 2.05 ×: a phone median in (2.05, 2.12] has two outcomes. M1: the mutant that drops the `am_kill` pid match survives `costs_test.py` (10 mutants applied, 7 killed, 2 equivalent).
Minors: a dead clause in `kills`; another app's web view process started mid-visit still counts (*theory*); the rerun's `before.jsonl` not in its artifact; A5's void reads a line logged at session end only; a gate copy branch pushed after the owner's 12-25 rule. Gate: CI's `gate` run 51708207319 green on exactly the merged tree (`dc33d100b`). Nothing run on a phone, the lab host or a browser; no gate run here.
Fixtures: one x86_64 Android 16 emulator, WebView 133, one dry-run round; counted run 51510052099, 7 rounds, `dbts_a1`.
In plain words: the fix does what was asked. The memory test now counts only our app's pieces, and with that our page in an app costs about 1.9 times the all-native app, as the fix says. The "network that blocks UDP" test is built and shows our test app has no backup connection, which a queued row adds. Two things remain before the phone evening: the plan and the test page disagree on the line between "same as the emulator" and "different" (2.12 against 2.05), and one test does not yet guard the rule that catches a crash of our own web page. A small row fixes both.
