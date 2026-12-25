state: done
started: 2026-12-25 01:15 UTC
heartbeat: 2026-12-25 01:27 UTC
by: v1ufexeT
outputs: docs/queue/APP-FEATURES-PROBE-REVIEW/findings.md (766ae4bec); claude/app-features-by-route dbf024445 (line doc); PR 838 not merged; fix row APP-FEATURES-PROBE-FIX

## Plan

Decides: whether APP-FEATURES-PROBE's work (PR 838, `claude/app-features-by-route` 8886a7380) stands as written or needs fix rows. Not merged (the row's table line).
Checks, §Reviews for a measurement, in order: (1) the protocol (ef73e4623) pushed before the first counted run, by commit times against the runs' start times read with `gh api`; every amendment before the run it governs. (2) The raw rows of 51687240464 and 51690580765 are what the page says, cell by cell against each protocol line; the verdict recomputed from the rows (3 of 3 rounds). (3) Every claim stays inside its fixtures (emulator, simulator, behaviour only; no time or memory concluded). (4) Any arm below its best: the iOS WebTransport refusal by the aioquic stand-in, a probe that tests a name in place of a use, a driver fault read as a feature's absence. (5) For the code (lab/devices/features-probe/, the workflow): nothing outside the brief changed, CI-machine rules (push-only trigger on the row's branch, contents: read, pinned actions, no secret), the simpler form, one mutant of the verdict script.
Ends "ready to merge: branch, commit" or fix rows appended with their reviews; findings in docs/queue/APP-FEATURES-PROBE-REVIEW/findings.md on the ledger.

## Resume

2026-12-25 01:21 UTC: 01:50 checks 1-3 pass (rows = artifacts, verdicts reproduce, protocol before counted runs); found: hashes arm not isolated (--ignore-certificate-errors on Android/desktop, CA trusted on iOS). Running the desktop control locally, base and a wt_server mutant (scratch, not committed). Next: findings.md, fix row
2026-12-25 01:17 UTC: 01:35 rows of 51687240464 and 51690580765 equal to the runs' artifacts; verdict.py reproduces each verdict.md; protocol ef73e4623 pushed 23:18:52 before setup run 23:18:57, amendment before counted run 23:34:54. Next: 5b981bd10's change, Android isolation, --ignore-certificate-errors vs hashes, wt.log
2026-12-25 01:15 UTC: claimed. Next: the brief.

## Result

Done: blind review of APP-FEATURES-PROBE, `claude/app-features-by-route` 8886a7380, PR 838 (draft, not merged); findings in docs/queue/APP-FEATURES-PROBE-REVIEW/findings.md, this review's runs in its runs/.
Holds (checked): protocol ef73e4623 pushed before the setup run and its amendment before the counted run 51687240464 (run times by gh api); the committed rows and the iOS wt.log byte-equal to the four workflow artifacts; verdict.py recomputes every committed verdict.md; each cell against its protocol line; workflow push-only on the row's branch, contents: read, pinned actions; merge onto claude/app-options clean, line docs within size.
Measured here (desktop Chrome for Testing 159 headless, aioquic 1.2.0, loopback, 1 round each; behaviour only): the exactness check catches a wrong pattern (mutant: inexact); a wrong hash is refused with --ignore-certificate-errors on, so "ready with hashes" on Chromium is a real hash test.
B1 (blocker on a claim): iOS 26.5's "QUIC and TLS complete ... refused before its CONNECT" rests on aioquic's ProtocolNegotiated, logged before the client checks the certificate; a client refusing the certificate leaves the same log (measured), and logging HandshakeCompleted and ConnectionTerminated tells them apart (measured: "certificate unknown"). The iOS refusal may be the certificate.
Actions: fix row APP-FEATURES-PROBE-FIX and its review appended (after APP-FEATURES-PROBE-2); a note added to APP-FEATURES-PROBE-2's brief, which is running, to tell the certificate apart first. Minors m1 (iOS hashes arm not separable while the CA is trusted), m2 (isolation already reconciled by app-shell-emulator.md I4), m3 (5b981bd10 not written as an amendment) go with the fix.
Line doc: docs/lines/app.md on claude/app-features-by-route, dbf024445. No gate run: no code changed by this row.
For the owner: the feature test was run honestly and its results recompute from GitHub's own records. One sentence went too far: that the iPhone finished the secure handshake with our test server, then gave up. The server's log cannot tell that from the iPhone rejecting the server's certificate; I showed it by making Chrome reject one on purpose and getting the same log. Why the iPhone refused is still open; the fix logs the handshake's real end and reruns it.
