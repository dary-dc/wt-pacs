state: done
started: 2026-12-24 03:27 UTC
heartbeat: 2026-12-24 03:47 UTC
by: 6RW5Kvxq
outputs: claude/work-ledger f49cf1221: docs/queue/NEARBY-SMALL-WINDOW-REVIEW/findings.md; NEARBY-SMALL-WINDOW-FIX appended; PR 802 not merged

## Plan

Blind review (§Reviews) of claude/nearby-small-window 2ef69c294, PR 802; not merged. Decides: ready to merge, or fix rows.
1. Measurement: protocol 7539788a2 pushed before the first counted row (git order of rows file vs protocol); rows are what the page says (fields, 40 runs, 20 arms x2, seeded order); recompute every number in the result from rows with an independent script; claims inside the fixture (one cine, headless Chromium, loopback + 4 Mbit/s); any arm below its best (e.g. a too-easy gesture set, a check that cannot fail).
2. Code: diff read in full; ?held=N refused outside lab/; window.test.mjs task-ordering claim rerun; both mutants redone (old harness, mutant downloader) and one of my own on levers.js; nothing outside the brief changed; simpler forms looked for.
3. Read the brief's step 3 items against the code (trim vs decodes in hand, hold after a turn, exact frames in the budget, window < two groups) for anything the runs could not reach.
4. Result: findings file, "ready to merge: branch, commit" or fix rows appended to the queue file.

## Resume

2026-12-24 03:35 UTC: 2026-12-24 03:35 UTC: plan pushed; protocol-before-rows checked (7539788a2 02:31:57, first row 02:32:29); table recomputed from rows, matches; mutant 'old in-place harness' re-run: the new burst test PASSES on it (claim refuted, rerunning to confirm; one run hung); next: downloader mutant, findings file in docs/queue/NEARBY-SMALL-WINDOW-REVIEW/findings.md
2026-12-24 03:27 UTC: claimed. Next: the brief.

## Result

Not ready to merge: one blocker, one major; NEARBY-SMALL-WINDOW-FIX and its review appended. Findings: `docs/queue/NEARBY-SMALL-WINDOW-REVIEW/findings.md`.
Held: the protocol (7539788a2, 02:31:57) precedes the first row (02:32:29) and the harness did not change after it; 472 rows, 40 runs, 20 arms twice; every cell of the table recomputed from the rows by an independent script; ?held=N's refusals and plumbing right, no simpler form; the downloader mutant (a run ended at every want) killed by the new test.
B1 (measured here, Node v22, one container): the new burst test passes on the old in-place harness, 5 of 5, and in every faster burst tried, so its "fails on the old harness" is refuted; the release's own test already kills the mutant. The re-ask the row saw is dismissed as "which a browser cannot do", but (theory, the code read) the downloader handles a want after `await live()` and an ack at once, so in a browser an ack overtakes a want whenever the session is resuming or re-dialling: a phone's case.
M1: the 4 Mbit/s arm repeats loopback (7.3 kB frames cross in about 15 ms, derived); the exact series, whose frames land slower than a 150 ms scroll, never went over the slow link.
m1 the play has no held check; m2 the verdict's "nothing sent twice" is the view session's; m3 the held check replays the same controller, so it shows the build follows its rule, not that the rule is right.
Not rerun: the Chromium runs and crafted.mjs (no build tools here).
In plain words: the measurement was done honestly and its numbers add up, but the test meant to prove the row's one fix does not fail without the fix, and the reason given for setting aside a duplicate fetch the row did see does not hold while a phone's connection is being re-made. The fix row checks exactly that case.
