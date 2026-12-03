state: done
started: 
heartbeat: 2026-12-03 11:14 UTC
by: rNB15Jrm
outputs: claude/phone-build-m17 c8cd7ba19, draft PR 480 into claude/eval-release; review row PHONE-BUILD-M17-REVIEW appended
## Resume
Done. Nothing left but the review (PHONE-BUILD-M17-REVIEW), whose merge waits for PR 450 (Amendment 8).
## Result
Cell M17 (docs/phone-rows/next-round.md) built into the device kit: lab/devices/make_lossy_bundles.py makes dbts_b1's
middle 16 frames as lossless HTJ2K and as irreversible HTJ2K at delta 16 (34,929,162 B and 4,613,579 B, the cloud
Cell D's bytes exactly); the runner's run lossy-htj2k (button "M17 lossy HTJ2K") times them by D1's rules, each lossy
frame checked against the client's OpenJPH-WASM decode taken in node (native decodes differ). Container, headless
Chromium 158, 4 cores, 10 rounds, all exact: lossy / lossless x1.232 [1.201-1.255] n=10 (measured; predicted
1.19-1.21; a host, not a phone). Four mutants killed; gate OK in 718 s, skips named. Fixtures: one volume, one step,
16 frames, one worker. In plain words: the next phone round can measure with one tap how much slower a lossy HTJ2K
frame decodes than the exact one, on frames 7.6 times smaller; nothing in the product changes. No owner decision.
