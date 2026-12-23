state: done
started: 2026-12-23 17:19 UTC
heartbeat: 2026-12-23 17:25 UTC
by: rKgdvFnU
outputs: findings docs/queue/WIFI-SWITCH-DURING-DIAL-FIX-REVIEW/findings.md; ready to merge claude/wifi-switch-during-dial-fix 40a9057be (PR 766); fix row WIFI-SWITCH-DURING-DIAL-FIX-2 appended

## Plan

Decides: whether PR 766 (`claude/wifi-switch-during-dial-fix` 40a9057be) is ready to merge or needs fix rows.
(1) Rerun the claims: `downloader.test.mjs` and the sibling suites green at 40a9057be; the during-dial cases fail on the parent.
(2) Redo the mutant (the line back in `adopt`) and try others: the line removed from `resume`; the line in both.
(3) Read the moved line against every path into `resume()` and `adopt()` (first dial, re-dial, recycle, idle dial): any path where a switch is now kept that should not be, or still erased.
(4) Check the derived recycle cost; the docs changed match the code; nothing outside the brief changed (the workflow edit).
(5) CI: read fallback-check 51385834037's two arms. Simpler form looked for. End "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-23 17:24 UTC: findings pushed (docs/queue/WIFI-SWITCH-DURING-DIAL-FIX-REVIEW/findings.md): no blocker, M1 test gap. Next: append WIFI-SWITCH-DURING-DIAL-FIX-2 and its review to docs/queue-measure-2026-12-22.md, then ledger done.
2026-12-23 17:19 UTC: claimed. Next: the brief.

## Result

Done. Ready to merge: `claude/wifi-switch-during-dial-fix`, `40a9057be` (PR 766). No blocker. Findings: `docs/queue/WIFI-SWITCH-DURING-DIAL-FIX-REVIEW/findings.md`.
Rerun (*measured*, node 22.24.0, `downloader.test.mjs`'s fakes only; behaviour, no time, no browser or phone): downloader, consumer, cache suites green; the new test fails on the parent (2: `quic,tcp`); the brief's mutant (line back in `adopt`) and the line in both fail 2; never cleared fails 4.
CI run 51385834037 (`wifi-loss-fallback-check`) green on both arms at `dcf45e0b4`; the tip adds only a line-doc change. Scratch merge onto `claude/release-v0`: no conflict, line docs within size, no new unresolved link; comment budget ok. `gate.sh` not run (cloud container lacks its prerequisites).
M1 (minor): the re-dial half is untested: a mutant clearing the record after `resume`'s `connect` passes the suite. The code is right: `redial-probe.mjs` gives `quic,quic,quic,tcp` on the fix, `quic,quic,tcp` on the parent and the mutant.
m1 (minor, doc): a dial after a closure (`live`) also carries an earlier switch into the next session, same bound as the recycle's (one extra stall wait, *derived*); the docs name only the recycle.
Both go to WIFI-SWITCH-DURING-DIAL-FIX-2 and its review, appended; they do not hold the merge. No line doc changed: a review has no output branch.
In plain words: the fix works. A Wi-Fi change while the viewer is connecting no longer pushes it onto the slower fallback. The test checks this only for the first connection; reconnects work too (checked by hand here), and one small follow-up adds that test.
