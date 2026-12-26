# Log of the remote coordinator's runs

Newest last. What a run does: `docs/queue/remote-coordinator.md`.

## 2026-12-26 01:30 UTC, by hand (the start: read from here)

Rows for the night appended. Running: 14 rows, most of them started by hand at 01:25 to 01:27.

## 2026-12-26 01:41 UTC, trial

Worked: fetch, checkout and pull of the ledger, `due.py`, this push.
Did not: RemoteTrigger is not available to the run. `ToolSearch select:RemoteTrigger`, tried twice: "No matching deferred tools found"; a keyword search did not list it either.
No row started; ready rows are left to the repository's own starter.

## 2026-12-26 03:45 UTC

**Ended since 01:30: 44 rows, none blocked** (`DONE.log`; the next run reads from 03:42). No time below is a phone's.

Controllers and links:
* CONTROLLER-DECISION, its review: the release should start with `cubic-restart` in place of `bbr`; no other option's advocate beat it (theory and results on file, nothing run). Its cost: about 16 s against 2.7 s for a load at 0.1 % loss, a jump of about 3.1 s at 1 % (derived), and a fill after a jump 1.06 to 1.12× as long on a slow link with a deep buffer (measured earlier). The page's fix runs.
* CONTROLLERS-BY-THEIR-SPEC, two fixes, reviews: a loss-based queue at the cellular median is 500 to 725 ms under CUBIC (derived); BBRv3's cost at 1 % random loss lies between nothing and 40 % or more, not "at most 5 %" (theory).
* CONTROLLERS-BY-THEIR-CODE, fix, reviews: quinn's BBR defects hold at source; behind a policer all three reach 95 to 100 % of the rate, so the cost is about 2× the bytes sent, not speed (others' runs, read).
* LINKS-AND-NEEDS, fix, reviews: a tower handover stops data for about 99 ms on average on one kind of 5G (derived), too short to restart the sender except in a long tail.
* SERVER-QUIC-STACK, fix, reviews: stay on quinn, but the released quinn never takes back a cut for a packet that was only late; one such event made a fill 4.2× as long (measured earlier, lab relay, no radio).

Order of the frames:
* ORDER-CLAIMS-CHECK, fix, reviews: from rest, newest-first makes the wanted frame wait 24 frame-times against 1 (measured in order only, model server, 120 frames).
* LIST-EVERY-GESTURE-THEORY, fix, reviews: the whole list wins; "only what is new" is rejected; the list less what is arriving ties if a begun frame is always finished (model, 46 configurations, no loss).

The app and the native transport:
* RECONNECT-KEEPS-DEAD-WIFI-REVIEW, SWITCH-CLIENT-KEEP-ON-LOST-REVIEW: PR 945 kept, PR 949 superseded; 945 reconnects in 0.143 s (median of 5, measured) and passes the case with no loss word, where 949 timed out at 20 s (loopback).
* UNDER-PAGE-WHOLE-FIX-2-REVIEW: one blocker, a dial site that waits for the next ask (theory); FIX-3 is queued.
* UNDER-PAGE-WHOLE-DIAL-ASIDE-FIX: with the lossless server down, steps settle in 1.0 to 1.2 s, against 27 s in the mutant (measured, emulator, 3 rounds).
* UNDER-PAGE-WHOLE-RESTART-UNHEARD: a restarted server drew new keys and never told the old session; with keys derived from the TLS key, 6 of 6 rounds end within 0.4 s, against about 30 s in 5 of 6 without (measured, one emulator, loopback).
* RING-FEWER-NOTICES-REVIEW: one blocker, a lost wake hangs every later session (shown by a probe); its fix is ready.
* CARRIER-ASK-WAIT-REVIEW: no blocker; a lone frame's delay is in the network code that receives it, not the hand-overs (measured, emulator).
* NATIVE-TRANSPORT-ARMS-FIX, review: every check now fires on every arm it names; the verdict is unchanged (measured, runners).
* IPHONE-MEMORY-DOORS, review: a data channel carried 1 MiB past a held main thread in 18 of 20 (measured, simulators), but two blockers: that arm was not pre-registered, and iOS 27's misses are unexplained. Its fix runs.
* WORKER-PORT-WAIT-IOS, review: the port is slower than a relay through the page in 36 of 36 pairs, by 0.30 to 1.27 ms a turn, with slow episodes in 2 of 9 visits (measured, simulators); nothing to change.
* VIEWER-SCROLL-FRAMES-IOS, review: painting does not slow the frame loop; the rest of the viewer's work in a scroll does (measured, 27 visits, simulators).
* COPIES-SOCKET-TO-SCREEN-REVIEW: the numbers hold; one blocker, the page's second criterion went unanswered. COMPUTER-RECEIVE-COST-REVIEW: one blocker, on macOS our arm ran only at the one-ACK-in-10 setting that stalls on Linux. Both fixes are ready.
* RUST-APP-DRAG-FIX-REVIEW: no blocker; 60 of 60 arms on the slider, 55 pass, fast swipes still short (measured, emulator).

Release: JUMPS-THAT-WAIT-FIX-REVIEW and ADMISSION-PER-ADDRESS-WHEN-CROWDED-FIX-REVIEW passed (CI green).

**Appended:** SERVER-RESTART-RESET-ON-RELEASE and its review: the release's server has the same restart defect, the fix sits on an app branch, and no row asks what a browser's page does.
**New needs:** LINKS-PHONE-KIT waits for RING-FEWER-NOTICES-FIX-REVIEW; APP-PAGE-AFTER-THE-NIGHT for IPHONE-MEMORY-DOORS-FIX-REVIEW. SWITCH-CLIENT-KEEP-ON-LOST-FIX: a dated line, it ends with one line, and it is last in the order.
**Order:** as the file says. By heartbeat 6 rows run; `due.py` lists 38 as ready or due within 30 minutes. RemoteTrigger is not in this session; no row started by hand.
**Left for a later run:** several reviews leave wording minors "for the row that gathers minors", and no such row waits. Append one when CONTROLLER-DECISION-FIX-REVIEW has ended.

**Waits for the owner:** (1) the release's default controller, `cubic-restart` for `bbr`; CONTROLLER-RELEASE-DEFAULT prepares the PR. (2) May the server pause a frame it has begun? The model says finishing it ties or beats pausing. (3) The merges below.

**Ready to merge, by their reviews (none merged):**
* into the release: `claude/controllers-by-spec` ac59e1f0f (941), `claude/controllers-by-code` 212c61e99 (939), `claude/server-quic-stack` 1a1f5c5be (935), `claude/native-transport-arms` 04fd9e7f4 (900); `claude/jumps-that-wait` 3c7ab972d (919) and `claude/admission-when-crowded` 30180ecd3 (918), which RELEASE-GATHER-11 takes.
* then into `claude/controllers-by-spec`: `claude/links-and-needs` 7aa2cd56f (950), `claude/controller-decision` a00a8d076 (955; its fix row may move it).
* order: `claude/order-claims-check` 65e9177d2 (936), `claude/order-claims-write-ahead` f7602318a (937); into `claude/list-bounded`: `claude/list-every-gesture` f3e08467f (951).
* app and lab: `claude/reconnect-keeps-dead-wifi` 099f0482b (945); `claude/rust-app-drag-fix` 0b64eec69 (948); into `claude/viewer-scroll-hold-fix`: `claude/worker-port-wait-ios` 253304e95 (952), `claude/viewer-scroll-frames-ios` 1b8a235f6 (957).
* not `claude/ring-fewer-notices` (940): one review passed it, the other found the blocker above.
