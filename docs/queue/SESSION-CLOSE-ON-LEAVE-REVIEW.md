state: done
started: 2026-12-23 00:19 UTC
heartbeat: 2026-12-23 00:35 UTC
by: iMxPnuvU
outputs: docs/queue/SESSION-CLOSE-ON-LEAVE-REVIEW/ on claude/work-ledger; reviewed claude/session-close-on-leave 979ffb86f, PR 690

## Plan

Blind review of `claude/session-close-on-leave` 979ffb86f (PR 690) by §Reviews and SESSION-CLOSE-ON-LEAVE's brief.
1. Read the diff against the brief: option (a), the check first, the back-forward cache source, nothing outside the brief.
2. Rerun the claims here: release `series-server`, `check.mjs --leave` under playwright 1.56.1's Chromium 141, at
   `524e57ed0` (red expected) and at the tip (green expected), interleaved; and under the preinstalled Chromium.
3. Mutants: the tip without the `pagehide` line; without the page's own `close` to each downloader (the worker says red under 141).
4. Look for the simpler form (double close, the `pageshow` reload, the check's own close) and read the downloader's `close`.
5. Gate on the tip as far as this container runs it; CI's run read. Findings in `docs/queue/SESSION-CLOSE-ON-LEAVE-REVIEW/findings.md`.
Ends "ready to merge: branch, commit" or appends fix rows and their review.

## Resume

2026-12-23 00:33 UTC: Rows pushed (leave-rows.txt): under 141 base, no-pagehide and no-direct-close red 3/3 each, tip green 3/3; under 159 all 12 green. Next: tip's other viewer arms under 141 (TS), gate --quick --no-browser, findings.
2026-12-23 00:25 UTC: Built series-server and the grey series in /tmp/claude-0; playwright 1.56.1 Chromium 141 in the scratchpad; tip green once under 141. Next: /tmp/claude-0/run.sh, base, tip and two mutants interleaved under 141 and 159, 3 each; then the findings.
2026-12-23 00:19 UTC: claimed. Next: the brief.

## Result

Done: blind review of `claude/session-close-on-leave` `524e57ed0..979ffb86f` (PR 690) by §Reviews; no blocker.
Rerun (measured, 24 runs interleaved, seed 20261223): `check.mjs --leave` under playwright 1.56.1's Chromium 141.0.7390.37: base red 3/3, tip green 3/3; under Chrome for Testing 159: all green.
Mutants redone: tip without the `pagehide` line, and without the page's own `close` to each downloader: each red 3/3 under 141 (green under 159, where the browser closes it itself).
Tip's other viewer arms under 141 (TS: cine, fill 0, strip x3, phones, cine+tabs) green; comment budget ok; view unit tests pass.
Back-forward cache quotes checked verbatim in Chromium's back_forward_cache_features_browsertest.cc (main, 2026-12-23).
Nothing outside client/ and docs/ changed; no simpler form found (a second close is harmless).
Minor m1 (check.mjs:67 pointer stale), m2 ("eligible" for the cache is derived): `docs/queue/SESSION-CLOSE-ON-LEAVE-REVIEW/findings.md`; no fix row, neither costs a reader anything.
Not run: gate stops at its WASM-client prerequisite here (gate.log); WASM and Firefox arms; CI's gate does not trigger on this branch and is owed by the merge into `claude/release-v0`.
Fixtures and limits: 4-core cloud container, loopback, 3-frame grey-16, TS client, Chromium only; times not quoted.
Line doc on the reviewed branch left alone so the cleared commit stays put.
ready to merge: claude/session-close-on-leave, 979ffb86f (not merged).
For the owner: the fix does what it says. On the older Chrome the continuous-integration machines use, a page the reader left kept holding its place on the server, and the next page was turned away; with the fix it is let in, and taking either half of the fix away brings the fault back. Newer Chrome never had the problem. Nothing found that needs another change.
