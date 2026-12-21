state: done
started: 2026-12-21 15:52 UTC
heartbeat: 2026-12-21 16:03 UTC
by: 7tWXUzzW
outputs: claude/network-change-split-tools, 496f5881c, PR 583

## Resume

2026-12-21 16:02 UTC: fba58e9cc + ledger 89b73e473: all findings closed, headless round per option re-run, refusal seen. Next: gate --brief --log /tmp/wt-ledger/docs/queue/NETWORK-CHANGE-SPLIT-TOOLS-FIX/gate.log, README result line, docs/lines/transport.md, PR 583 body, done.
2026-12-21 15:56 UTC: fba58e9cc: m2, m3, m5 closed. Next: headless round per option via RUN_ARGS='--change --query change=...' lab/session-survival/cells.sh cut 1 (cargo build running), m2/m3 seen there, gate, README/lines, PR 583.
2026-12-21 15:55 UTC: 76fae0d9a: m1 and m4 closed in phone_net, 6 mutants killed. Next: m2 observe close row, m3 page refusal, m5 pointers, headless, gate.
2026-12-21 15:54 UTC: e6fb847c9: B1 and M1 closed, tests mutated (idle, online, offline killed); recycle guard !resuming dropped as unreachable. Next: m1+m4 phone_net, m2 observe close row, m3 page refusal, m5 pointers, headless, gate.
2026-12-21 15:53 UTC: Read brief and review findings; on claude/network-change-split-tools at cae490725. Next: B1 (resume dials idle on a redial change) + tests (idle, online/offline), m1-m5, headless rounds, gate.
2026-12-21 15:52 UTC: claimed. Next: the brief.

## Result

Done: claude/network-change-split-tools 496f5881c (from cae490725), draft PR 583 updated, not merged.
B1 closed: change=redial dials at once on a change even when nothing is owed; the new session is adopted idle and the next ask rides it (downloader test; 2 mutants killed).
M1 closed: a test that online runs the options and offline only watches (the review's 2 surviving mutants killed).
m1: phone_net_test checks -v epoch, -T 1, -timestamp in the commands run. m2: observe.js posts a `close` row at the downloader's own close(). m3: page.js refuses an unknown change=/follow= by name (seen headless; mutant killed). m4: a missing or hung adb leaves a row and stops nothing (tested, 3 mutants killed). m5: pointers name claude/network-change-theory.
The recycle guard's `!resuming` (equivalent mutant n4) dropped: resume() nulls the session before its first await, so no event sees both.
Checked: one headless round per option, cut cell, this container's Linux host on loopback, headless Chromium (rows in docs/queue/NETWORK-CHANGE-SPLIT-TOOLS-FIX/headless/; they show rows and order, time nothing; the first `off` attempt never reached 12 frames, the retry ran). The idle case is shown by the unit test only (the cut cell owes a fill at the change).
Gate stops at its prerequisites (no WASM client; not installed); every step it reaches run by hand, green (by-hand.log); check_links' 3 unresolved are the base's. Comment budget ok.
Not done: no CI run seen on the branch; nothing on a phone.
For the owner: the "dial at once on a network change" switch now really dials at once, including in the quiet gaps between questions where the phone runs will see most switches, so it can be compared fairly. The smaller gaps the review found (an untested trigger, unchecked adb arguments, a silent typo, a crash when adb is missing) are closed and each has a test that fails when the fix is undone. The fix review is next.
