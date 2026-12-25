state: done
started: 2026-12-25 17:35 UTC
heartbeat: 2026-12-25 17:41 UTC
by: 8Cm1qT6y
outputs: claude/work-ledger f5c66cb5b (findings, recompute.py); reviewed claude/native-gain-android 1f6ab321c, PR 890, not merged

## Resume

2026-12-25 17:36 UTC: claimed; reading claude/native-gain-android 1f6ab321c (PR 890) in worktree /tmp/claude-0/nga. Next: pre-registration timing, page arm vs release tip, recompute differences from raw rows, findings to docs/queue/NATIVE-GAIN-ANDROID-REVIEW/findings.md
2026-12-25 17:35 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25, blind review of claude/native-gain-android 1f6ab321c (draft PR 890), not merged (the row's rule). Findings: docs/queue/NATIVE-GAIN-ANDROID-REVIEW/findings.md.
Held: the page was pre-registered at 0af154c22 (15:01 UTC), and its §1-§5 are unchanged since. The counted run 51806019245 started 15:19 at bc98044c4. It has 64 tries, none void, and the rows are what the page says.
Recomputed: native_gain.py read gives read.jsonl byte for byte. The review's own recompute.py (separate code) gives every paired difference, range and verdict in §Results.
The page's arm was the release's tip, 851d5130c, at the run: no client/ or server/ change, and release-v0 moved only at 17:11 UTC. That move (PR 854) changes the client's telemetry, not when it dials (read from the diff).
B1 (blocker): the residual "about 0.1 s" and its cause are not shown. The Rust client stamps the cut and runs cmd wifi on the device, while the page's driver stamps the page and then runs adb shell from the runner. The page's cut also fell 5-74 ms later after its last ask.
Both offsets favour the Rust arms by tens of ms, the size of the claim, so "the kernel's word ~35 ms first" lies inside them. With the cut's place equalised, the derived loss+jump count goes from 6/6/7 to 4/5/6 of 8. The pre-registered verdicts are unchanged.
Minors: m1, a mutant (longest_gap's window start) survives the tests and turns every "back" verdict (folded into the fix); m2, the return compares a no-op with a move; m3, numbers that disagree within the page.
Action: NATIVE-GAIN-ANDROID-FIX and its review appended (ledger f5c66cb5b). The line doc on claude/native-gain-android is left to that row, whose branch it is.
Fixtures: one GitHub runner's Android 36 emulator, WebView 162, the switch client as the shell user on rtnetlink; behaviour only, no phone's time.
For the owner: every number on the page checks out against its rows, and the 1-3 s wait on a dead connection is real. The remaining tenth of a second is not yet shown: our test cut Wi-Fi for the page in a slightly later, slower way than for our client. The fix row reruns that part, with Wi-Fi cut the same way for every arm.
