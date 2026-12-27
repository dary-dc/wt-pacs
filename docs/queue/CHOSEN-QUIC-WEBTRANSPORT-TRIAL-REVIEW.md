state: done
started: 2026-12-27 00:31 UTC
heartbeat: 2026-12-27 00:39 UTC
by: MdxyNuzQ
outputs: docs/queue/CHOSEN-QUIC-WEBTRANSPORT-TRIAL-REVIEW/findings.md at f043b602a; reviewed claude/chosen-quic-webtransport 083ece80a, PR 1014

## Resume

2026-12-27 00:34 UTC: 2026-12-27 00:34 UTC: rows recomputed from run 51989315224's artifacts (demo-series sbnd): 13 visits 56/56 exact, 6 wrong-pin refused UnknownIssuer, AAR and Swift tarball hashes rechecked; build files read, no Rust of ours. Next: lab gate on the review tree, findings in docs/queue/CHOSEN-QUIC-WEBTRANSPORT-TRIAL-REVIEW/findings.md, ledger done.
2026-12-27 00:31 UTC: claimed. Next: the brief.

## Result

Done. Blind review of `claude/chosen-quic-webtransport` at `083ece80a` (PR 1014): no blocker; findings `docs/queue/CHOSEN-QUIC-WEBTRANSPORT-TRIAL-REVIEW/findings.md`.
Protocol `cfed45664` pushed before the apps and run 51989315224; run as written.
Rows recomputed by this review's own parser from the run's `demo-series` artifact (`dbts_a1.sbnd`, 56 frames, 67 812 443 bytes): 13 visits (Android 7, iOS 6) hold all 56 frames, length and SHA-256 equal to the bundle's; committed rows equal the artifacts' (server logs: colour codes only).
Wrong pin read failing: 6 of 6 "invalid peer certificate: UnknownIssuer", matched by the server's 3+3 aborted handshakes; right-pin sessions open.
No Rust of ours: build files read; the Swift tarball (264b6a41…) and the Android AAR (07cd44d3…) re-downloaded and rehashed; the APK's library is the AAR's x86_64 one by size.
Merge onto `claude/app-docs-gather` clean, line docs within 12 288 bytes, links as the base; lab gate OK (gate.log); CI's gate did not run.
Minors m1–m5 for the gathering row: iOS `carry` lacks the 120 s limit; `verdict.py` does not require the certificate's reason; the AAR's artifact name; the network change came with no stream in flight; the arm64 slice's size.
ready to merge: claude/chosen-quic-webtransport, 083ece80a
