state: done
started: 2026-12-22 18:14 UTC
heartbeat: 2026-12-22 18:16 UTC
by: mv27JTgu
outputs: findings docs/queue/EXACT-DECODER-ON-ASK-REVIEW/findings.md (claude/work-ledger 41b0bf3a0); PR 646 not merged; EXACT-DECODER-ON-ASK-FIX(-REVIEW) appended

## Resume

2026-12-22 18:15 UTC: 18:25: read fe02a92a2..823a5b45f; page pushed 18:07:35 before first row 18:07:52 (GitHub activity); rows recomputed, seed order reproduced; 4 lever mutants killed; minors: inherited names pass the LAB_KEYS refusal, viewer.js spread untested. Next: gate --quick log, findings.md, done
2026-12-22 18:14 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/idle-decoders` `fe02a92a2..823a5b45f` (draft PR 646): **no blocker; not merged** (the branch still waits on IDLE-DECODERS-FIX-2's B1). Findings: `docs/queue/EXACT-DECODER-ON-ASK-REVIEW/findings.md` (claude/work-ledger 41b0bf3a0).
Page before rows: §Option 1 (`172ffda4b`) pushed 18:07:35 UTC by GitHub's branch activity, first counted row 18:07:52; harness unchanged after it.
Rows recomputed (12, no miss, the seed's order exactly): `today` 263.9 (243.4–288.3) ms, `on-ask` 278.2 (204.3–359.8) ms, paired median +6.5 ms, slower 5 of 6, bar 22.5 ms: not beyond noise, as the page says; before the ask 1 decoder/4 325 376 B against 0/0; after, 1/10 354 688 B in both.
Lever: refused outside `LAB_KEYS`; product keys cannot be overridden; four mutants of `levers.js` killed; suites green at `823a5b45f`.
m1: `k in LAB_KEYS` lets `Object.prototype` names (`toString`, `__proto__`) through, here and in `consumer.js`'s older check. m2: no test covers `viewer.js`'s spread. n1: sign test p ≈ 0.11 one-sided; "not beyond noise" is not "no cost".
Action: EXACT-DECODER-ON-ASK-FIX and its review appended (after IDLE-DECODERS-FIX-2, same branch). Client line doc left to the fix row (not this review's branch).
Gate: `--quick` stops at the absent WASM client build, as for the row; log beside the findings.
Fixtures and limits: the measurement's own (one DBT volume, one container, SwiftShader, headless Chromium, loopback); no session rerun here.
In plain words: the experiment was set up and reported honestly, and its numbers check out. Starting the lossless decoder only when the reader first asks for a lossless picture saves 4.3 MB and showed no measurable delay on this test machine, though the test could not rule out a small delay under about 20 ms, and a phone is still to be checked. The new lab switch works; two small tidy-ups (a loophole in the key check, a missing test) are queued, neither blocks the change.
