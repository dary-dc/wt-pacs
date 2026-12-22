state: done
started: 2026-12-22 14:52 UTC
heartbeat: 2026-12-22 14:57 UTC
by: 7A1AzNds
outputs: claude/fast-link-design 568ff31cb, PR 625 (updated, not merged)

## Resume

2026-12-22 14:57 UTC: 568ff31cb pushed: code 45dafe2ef and page; all findings addressed; next: gate --quick --no-browser into the ledger log, PR 625 body, done
2026-12-22 14:55 UTC: 45dafe2ef pushed: floors.py and tests (20 mutants killed, list in the page next); next: the page's §2-§6 for B1, M1, M2, m1-m4, from floors.txt
2026-12-22 14:52 UTC: Claimed 14:52; reading the findings and the page on claude/fast-link-design 667a42e17; next: floors.py (WT dial range, WIRE per transport, predict from a measured ms/MB), tests for the 5 survivors, page fixes B1 M1-M3 m1-m4
2026-12-22 14:52 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: every finding of FAST-LINK-DESIGN-REVIEW closed on `claude/fast-link-design` 568ff31cb (code 45dafe2ef), PR 625 updated, not merged. Theory only, nothing on a host.
* B1: P2 and P3 now predicted per arm from the receive cost (IO-thread ms per MB) each arm measures in the cell, through `floors.py WT=<ms> H3=<ms> H2=<ms> WS=<ms>`; refuted outside ×0.85–1.15 of the prediction (assumed band); outcomes keyed to the measured rates (with TCP at 900 Mbit/s the TCP arms lead at both short cells while QUIC is under ~630, at 5 ms alone up to ~830, theory); H3 ÷ WT (×1.04–1.09) reported, not tested.
* M1 machines named per rate, the 816-vs-900 end "not compared on one machine"; M2 exact series' phone decode (~470–660 Mbit/s, unmeasured) in §2, argued no painted 1 Gbit/s visit, §6 to the last byte; M3 seven new tests, 20 mutants listed on the page, all killed (rerun, scratch script).
* m1 WT 2–2.5 round trips to the first byte (ARCHITECTURE.md §The session open); m2 QUIC 1 420 / TCP 1 448 of 1 538 B, the relay check at 1 500-B IP packets (fit now −3 % to +3 %); m3 WT's J labelled a fit; m4 H2 and WS ratios apart.
* Fixtures: the model only (one series, Chromium constants at two tags, receive rates from two machines). Gate (`--quick --no-browser`) stops at the WASM prerequisite, not built in this container, as before: `docs/queue/FAST-LINK-DESIGN-FIX/gate.log`; `floors_test.py` (15 tests) and the comment budget pass.
For the owner: the fast-link proposal no longer bets on a fixed "TCP wins by 5 %" line that its own model could miss. The run now measures how fast the browser reads each kind of connection and checks that each fill time follows from that; which transport wins on a fast short path then comes out of the measured speeds. FAST-LINK-DESIGN-FIX-REVIEW is next.
