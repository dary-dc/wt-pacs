state: done
started: 2026-12-24 21:00 UTC
heartbeat: 2026-12-24 21:05 UTC
by: rKZTPPhq
outputs: claude/work-ledger docs/queue/PHONE-PLAN-NATIVE/page.md at 2341b189f; briefs f369c9848

## Resume

2026-12-24 21:05 UTC: page corrected at 2341b189f; amendment lines on APP-SHELL-PHONE-CELL and NATIVE-FIRST-VERSION-PHONE-ARM pushed; next: self-check, line doc, ledger.py done
2026-12-24 21:03 UTC: read findings, page, decision.md §4/§Owed at 985f1eb9a; B1's figures reproduced from the raw rows; next: correct docs/queue/PHONE-PLAN-NATIVE/page.md in place on the ledger (B1,B2,M1-M5,m1-m4), totals recomputed, then amendment lines for decision items 2 and 5
2026-12-24 21:00 UTC: claimed. Next: the brief.

## Result

Done 2026-12-24: `docs/queue/PHONE-PLAN-NATIVE/page.md` corrected in place on the ledger at 2341b189f, each change marked with its finding; amendment lines on APP-SHELL-PHONE-CELL and NATIVE-FIRST-VERSION-PHONE-ARM at f369c9848. Nothing was run. B1's figures reproduce from cell S's rows (window whole 0.73-0.94 s after the first picture, pairs 1-9; disable returned 0.058-0.104 s after it was issued), measured.
B1: Wi-Fi disabled at the first picture; `view` polled about every 100 ms; the loss is Wi-Fi's address removal, not the command; void when held = window at the last poll before the loss; `2 x r_max x t` removed. M1: the browser's recovery (the first rise of view.bytes after the loss) is the number set against FV's band, and each row gives its margin. m1: the window is 10 frames, 7,378,024 B.
B2: A3 now has a phone decision table. A kill of the page kept refutes and is counted, not voided. Above 2.5x Compose's peak PSS refutes "as the emulator", 2.12x or under stands, anything between replaces the emulator's figure. It runs on dbts_a1 as written, then on the largest demo series.
M2: in the WebView arm, crossOriginIsolated false is a result, not a void. M3: F runs beside D1; no rule is re-registered. M4: the decision page's five items: 1 goes to B1, 2 to B3 (new keep-alive arm), 3 is dropped until an iPhone is at hand, 4 goes to A3, 5 to the new A5 (WebSocket with UDP dropped). M5: V is dropped (phones go to the app; 5.0 GB back). m2-m4 fixed (A 230-270 min, the lab host held for A1/A3/A5, a jump after a switch named as unmeasured).
Correction to the findings: N runs two arms at 2.4 GB, so an arm costs 1.2 GB, not 0.6. Totals, derived: B 245-275 min, 5.5 GB. A-C 9.0 GB, 14.5 GB with a rerun of A and B, 15.0 GB with R, which leaves 9.5 GB of the 24.5 GB.
Fixtures and limits: one S23, home Wi-Fi, one carrier (cell S); the emulator's cost run (unreviewed); the decision page read at 985f1eb9a, before its fix row ran. No line doc touched: the output is ledger-only.
In plain words: the network-change test as planned would have cut Wi-Fi after every picture had arrived, as on 12-22. Now it cuts Wi-Fi when the first picture appears and times from when the phone actually lost it. The app's memory test now has a line drawn before it runs. B is longer and may take two evenings. About 9 GB for A to C.
Owner decisions: R first or last; a standby connection before N; ports 4435 and 4436 for C.
