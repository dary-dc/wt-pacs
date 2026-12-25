state: done
started: 2026-12-25 04:46 UTC
heartbeat: 2026-12-25 04:49 UTC
by: 7gRSUizD
outputs: claude/app-features-by-route df1666083 (line doc), ledger docs/queue/WKWEBVIEW-HASHES-UNTRUSTED-REVIEW/findings.md, PR 838 ready at fe9e12eaa

## Resume

2026-12-25 04:49 UTC: findings pushed a2c1ed7ed (docs/queue/WKWEBVIEW-HASHES-UNTRUSTED-REVIEW/findings.md): no blocker, m1-m4 wording; next: line doc line on claude/app-features-by-route, then ledger done
2026-12-25 04:46 UTC: claimed; reviewing claude/app-features-by-route fe9e12eaa in /tmp/wt-rev: protocol 890228dbf/b42f8d288 precede run 51720677422 (created 03:57:07); next: keychain, quote at WebKit-7624.2.5.10.5, cells vs rows
2026-12-25 04:46 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: claude/app-features-by-route, fe9e12eaa (PR 838). Not merged, as the row says.
Protocol 5 was pushed at 890228dbf (03:15) and amended at b42f8d288 (03:56), both before run 51720677422, which was created 03:57:07 on 579c26062 (*measured*, git and the Actions API).
The keychain was empty in that run's job log: `bare` showed 0 rows and the CA absent after boot and after the loads, and `ca` showed the CA present both times. The script skips add-root-cert only for `bare`.
The quote is verbatim at WebKit-7624.2.5.10.5 (commit 7ec8e37dc577), lines 101, 119, 127, 128, 185, 229 and 245.
Every cell was recomputed from rows.jsonl and native.jsonl and holds as pre-registered: H1 (I-net named not run), H2 and H3, 3 of 3. The 36 loads follow the seeded order. The server shows 15 alert-46 handshakes and 16 sessions of 32 frames, and the right hash equals the server's cert_sha256.
Four wording minors, gathered by the closing row (findings.md): m1, the n12 line in features-by-route.md also credits I-net with the no-CA result, but I-net was not run untrusted. m2, two header times are later than their pushes. m3, "Corrects Verdict 2 and 3" is derived, not measured. m4, the ledger Result's "iPhone" goes past the simulator.
Fixtures as the work's: the iOS 26.5 simulator, iPhone 16, one macos-26 runner, a 10-day P-256 leaf, three rounds. Behaviour only.
Gate not run here: the review merged nothing, and CI did not run on the branch. Line doc: df1666083, 7952 bytes.
In plain words: the test was honest. The simulator that was meant to trust nothing really trusted nothing. The run matched what was written down before it, and Apple's code says what the work quotes. One sentence elsewhere says a little more than was tested, and it is listed to be fixed.
