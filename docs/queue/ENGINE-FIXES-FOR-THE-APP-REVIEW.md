state: done
started: 2026-12-25 17:25 UTC
heartbeat: 2026-12-25 17:28 UTC
by: YD6qesJc
outputs: review only; findings docs/queue/ENGINE-FIXES-FOR-THE-APP-REVIEW/findings.md at 0b140f5e7; ready to merge claude/engine-fixes-for-the-app 9ae84c806, PR 897

## Plan

Blind review of ENGINE-FIXES-FOR-THE-APP (by BeqaYp8u; this session wrote none of it), as §Reviews for a measurement plus the brief's list.
1. Page pushed before the first counted run: `704f6ae56` and amendment `ab3bdeea4` precede run 51813380560 (commit times vs the run's start, read from GitHub's API).
2. The rows are what the protocol says: arms, rounds, seed order, routes, runners, as committed under the output branch.
3. Recompute every number the page and Result quote (24/24, 0.74 s, 12/12 at 15.03-15.54 s, 2 of 7 steps; WebKit versions) from the raw rows.
4. Claims inside the fixtures (GitHub VMs, virtual GPU, loopback, 80-frame grey series; behaviour only, no time quoted as a reader's).
5. Arms at their best: WKWebView shell and Safari driven the same way; WebSocket fallback on macOS 15 named, not counted as a transport arm.
6. The list: every item the brief names (PR 796, the restore, the stall, the start-loss re-dial, safari-*, where-safari-holds-the-asks, old WebView limits) present with who meets it, evidence and verdict; the verdicts follow from the evidence.
7. Code on PR 897: nothing outside the brief, workflow per §Rules *CI machines* (push-only trigger, contents: read, pinned actions, no secret), gate.
Ends "ready to merge: branch, commit" (not merged: the row says so) or fix rows appended with their reviews.

## Resume

2026-12-25 17:27 UTC: 17:40 order and rows checked: page 704f6ae56 before run 51809960758, amendment ab3bdeea4 before counted 51813380560; steps.txt reproduces from held.jsonl on both images; next: gate on scratch merge of claude/engine-fixes-for-the-app onto release-v0, then findings
2026-12-25 17:25 UTC: claimed. Next: the brief.

## Result

Done, no blocker. ready to merge: claude/engine-fixes-for-the-app, 9ae84c806 (draft PR 897 into claude/release-v0). Not merged here, as the brief says. Findings: docs/queue/ENGINE-FIXES-FOR-THE-APP-REVIEW/findings.md.
Checked: protocol 704f6ae56 (15:49:10) came before setup run 51809960758 (15:51:00), and amendment ab3bdeea4 (16:18:27) before counted run 51813380560 (16:18:39). The seeded order is 1224 + round, 18 rows an image, none void. steps_table.py on the committed rows gives steps.txt byte for byte. Every number on the page is in those lines, and the outcome is the one the page named in advance.
The workflow meets *CI machines*. The list covers every item the brief names, and each verdict follows from its evidence.
Gate on the scratch merge bbf271030: it stops at its prerequisites (no WASM client, no wasm32 target here). By hand: comment budget ok, links show the base's same 3, syntax ok. The line-doc step fails. CI did not run.
Minors for the gathering row: m1 docs/lines/native.md is 12 577 bytes on the merge (the release is at 12 282, the branch adds about 300); trim it at the merge. m2 the amendment and run times on the page are wrong; the commit order holds. m3 the GPU-process paths are derived, not measured. m4 on macOS 15 the app rode the WebSocket, and Safari's WebSocket hold (ws-500ms) should be cited. m5 item 1's "That run holds" means "if". m6 two sources sit on branches, not in the release.
No line doc updated: native.md is already over on the merge (m1).
For the owner, in plain words: the other session's test was planned in advance and run as planned, and its numbers come out the same from the raw data. Safari freezes our viewer on the test Macs; a Mac app's web view does not. So the Safari-only fix can wait for the iPhone 27 simulator test. One small trim is needed when it is merged.
