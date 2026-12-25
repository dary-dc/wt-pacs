state: done
started: 2026-12-25 02:30 UTC
heartbeat: 2026-12-25 02:34 UTC
by: cT4VwnW4
outputs: claude/app-features-by-route, 0849b70b5, PR 838

## Resume

2026-12-25 02:33 UTC: 02:55 corrections pushed b581286e1 (probe.md first iOS results, verdict 2, m1-m3; features-by-route.md §7); next: line doc docs/lines/app.md, append the untrusted-CA hashes row, gate's doc steps, done
2026-12-25 02:30 UTC: 02:40 plan step 1 applies: APP-FEATURES-PROBE-2's 1ac5d469f logs Finished and close, runs 51702958574/51706396155 show 18 of 18 Finished then close 0x100, no request; next: correct probe.md first iOS Results/verdict/owner, §7, m1-m3 in place on claude/app-features-by-route
2026-12-25 02:30 UTC: claimed. Next: the brief.

## Result

Plan step 1 applied: APP-FEATURES-PROBE-2 had already made `wt_server.py` log the ALPN choice, the client's Finished and the close (1ac5d469f, the review's patch form, nothing else in that handler changed) and rerun iOS 26.5. Checked against its rows (measured): runs 51702958574 and 51706396155, `aioquic` arm, 18 of 18 "alpn chosen", 18 "handshake completed", 18 "closed, code 0x100", 0 requests. So iOS 26.5 refuses the stand-in after TLS, not its certificate.
Corrected in place, dated, old words struck (b581286e1): `probe.md` first iOS results (the n12 cell, "18 completed handshakes" now 18 ALPN choices) and the theory line since measured; `features-by-route.md` §7 (the full old sentence struck).
Minors: m1, "by hashes" on iOS is not answered (the run's CA was trusted in every arm), scoped in §Results 2 and 3, Verdict 2 and §7; m2, the isolation rows reconciled with `app-shell-emulator.md` I4; m3, a dated amendment for 51687240464's iOS setup rows and 5b981bd10's reporting and retries.
Appended: WKWEBVIEW-HASHES-UNTRUSTED and its review (the hashes arm with no CA trusted), queue 87cb67f5a.
Fixtures: the runs' committed logs (macos-26 runner, iOS 26.5 simulator, aioquic 1.2.0); behaviour only; no new run.
Gate: stops at its prerequisites here (no WASM build, not installed by the procedure); line-doc size within 12 288 on a merge onto claude/app-options; check_links 3 unresolved, the same 3 before this change; CI did not run.
For the owner: the review was right that one sentence went past its evidence, but the later run had already logged the handshake's real end, and it shows the iPhone did finish the secure handshake and then hung up on our test server. The sentence is now corrected with the old words visible. One thing stays open: every iPhone test trusted our test certificate, so whether an iPhone app accepts our server by its pinned fingerprint alone is not yet known; a row to test it is queued.
