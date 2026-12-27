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

## 2026-12-26 06:50 UTC

**Ended since 03:45** (44 rows; the lab's links and machines, no phone):

The controller:
* CONTROLLER-RELEASE-DEFAULT, two fixes, reviews: PR 959 makes `cubic-restart` the default, CI green. What gets worse: behind an 800 ms queue a jump 2.6 to 3.7× `bbr`'s and the fill after it 1.5 to 1.7× (derived from relay rows).
* CONTROLLER-DECISION-FIX, review: that cost and `bbr`'s lead in 8 of 12 random-loss readings are now on the decision's page; the recommendation stands.
* CONTROLLER-TESTS, fix, reviews: on recorded links behind 100 ms queues Cubic's jump is 1.00 to 1.13× `bbr`'s and `bbr` sends 1.07 to 1.73× its bytes; behind 725 ms the jump is 1.69 to 2.24×; at 1 % random loss `bbr` fills at least 7.6× faster (measured; the machine stops near 41 Mbit/s).
* CONTROLLER-CANDIDATE-IN-LAB, fix, reviews: the candidate fills 2.0× faster than `cubic-restart` at 0.1 % loss, 1.14× at 1 %; its one prediction registered before the run, for 1 %, is refuted (measured, one 20 Mbit/s relay).
* REORDERING-ON-QUINN, fix, reviews: leave the thresholds; at ±10 ms of jitter `bbr` fills 2.67× slower, and no source shows readers' links do that (measured, relay).
* LINKS-FROM-RECORDINGS, fix, reviews: LTE recordings replay exactly, 5G ones do not on this machine; a 5G/LTE change makes a sharp fall about 2.5× likelier (measured, 16 driving logs).
* RECEIVER-OVERRUN-SENDS: to Chrome on a fast loopback `bbr` sends 1.95× the need, `bbr-bound` 1.04×, Cubic 1.00× (measured, one runner); its review is ready.
* PHONE-SITTING-C-RESTATED, fix, reviews: about an hour, 1.4 GB, Cubic alone (nothing run). SITTING-C-TOOLS, review: one blocker, bytes in flight counted low; its fix runs.

The app and the native transport:
* ASKED-FRAME-STEPS, fix, reviews: the 30 ms steps come from the server's `bbr` overrunning the Rust client; under `bbr-bound` 38 to 44 ms fall to 14 (measured, emulator).
* RUST-CLIENT-DRAIN: the Rust client loses 4.4× Chromium's packets and neither client change mends it (measured, emulator, loopback); its review is ready.
* RING-FEWER-NOTICES-FIX, review: the lost wake is mended (contract tests, no time).
* IPHONE-MEMORY-DOORS-FIX, review: the data channel passed a held main thread 10 of 10 (measured, iOS 26 simulators); iOS 27 gives nothing, cause unknown.
* PAGE-WHOLE-IN-BACKGROUND: on Android the local socket outlives 600 s away, the server's connection does not outlive 60 s (measured, emulator); on iOS the app must reopen its socket (sources only).
* UNDER-PAGE-PHONE-KIT: the kit is built, never run on arm64; its review is ready.
* RAW-QUIC-NAMES-SERIES, review: an app can name its series over WebTransport with no server change (read, theory); one blocker, a dead link; its fix is ready.

**Appended:** CONTROLLER-CANDIDATE-TESTS and review: the decision's K3 was skipped while the candidate was under review, and nothing asked it again. CONTROLLER-STUDIES-GATHER and review: the study branches conflict in the transport line doc, and their minors had no row.
**New needs and notes:** APP-PAGE-AFTER-THE-NIGHT waits for RAW-QUIC-NAMES-SERIES-FIX-REVIEW. RELEASE-GATHER-11 also takes PR 946, the port race that turned the gate red on 963 and 965.
**Order:** as the file says; UNDER-PAGE-WHOLE-FIX-3 moved up to the fixes, three reviews up to the reviews. No newly blocked row. By heartbeat 7 rows run; about 34 are ready or due within 30 minutes. RemoteTrigger is not in this session; no row started by hand.
**Left for a later run:** the minors of PRs 940 and 954. If PR 959 is merged, the Rust client's steps are unmeasured under `cubic-restart`: one run would tell.

**Waits for the owner:** (1) merge PR 959, or keep `bbr`; `bbr-bound` is the other cure for the overrun. (2) How to replay 5G at its rate: a stronger machine, a batching relay, or slowed copies labelled so. (3) Loosen the candidate's 2 % bound or not; wait for CONTROLLER-CANDIDATE-TESTS. (4) An app over WebTransport as it is: wait for RAW-QUIC-NAMES-SERIES-FIX-REVIEW. (5) The phone runs: sitting C once its tools pass, the under-page kit once reviewed. (6) From before: may the server pause a frame it has begun?

**Ready to merge, by their reviews (none merged), beside the last entry's list:**
* into the release: `claude/controller-release-default` 50aacdd88 (959), `claude/server-test-port-pair` 4ced36228 (946); `claude/reordering-on-quinn` 7b68ddb2f (960), `claude/links-from-recordings` 0c12a0c78 (962), `claude/controller-tests` 624044379 (964), `claude/controller-candidate` 75e913092 (963, its product gate red on the port race), which CONTROLLER-STUDIES-GATHER takes.
* into `claude/controllers-by-spec`: `claude/controller-decision` b7ebe7a2f (955, moved).
* into `claude/app-docs-gather`: `claude/ring-fewer-notices` 483587898 (940), `claude/iphone-memory-doors` 07dbe8d9d (954).

## 2026-12-26 09:41 UTC

**Ended since 06:50** (30 rows, one blocked; emulators, simulators, runners and containers, no phone):

The controller and the release:
* RELEASE-GATHER-11, review: eleven reviewed PRs stand together on PR 972, CI green. CONTROLLER-STUDIES-GATHER, review: ten more on PR 975, after 972, CI green; no default changed.
* CONTROLLER-CANDIDATE-TESTS, review: K3 is missed. At 1 % random loss the candidate fills in 3.3× the lossless time (limit 1.5); on a 50 Mbit/s policer it loses 4.04 % (limit 3), Cubic 4.10 % (measured; the machine stops near 41 Mbit/s). It is no candidate for the phone sitting.
* SITTING-C-TOOLS-FIX, review: bytes in flight are counted right; the test image is rebuilt (unit tests, nothing on a phone).
* RUST-CLIENT-DRAIN-REVIEW: no blocker; neither client change is kept.

The app and the native transport:
* RECONNECT-MOVE-BY-CASE, review: moving the connection beats a reconnect by 0.20 s only when Wi-Fi returns in a fill, and loses 0.42 s after both networks drop; that loss has no known cause (measured, emulator). Reconnect first.
* QUIET-WIFI-NATIVE-KEEPS-ASKS, review: the native client no longer gives up its frames after six dials (loopback tests). The page's and the switch client's fixes run.
* LINKS-PHONE-KIT, review, fix: the S23 kit's bar blamed the local socket for the server's overrun; it now runs on `bbr-bound`, where the socket is on the bar (measured, emulator); its review is ready.
* PAGE-WHOLE-IN-BACKGROUND-REVIEW: no blocker. PAGE-WHOLE-RETURN-FIX and -READY, reviews: a lost connection is now seen at once; dialling at the return made nothing faster and was withdrawn; Android cuts a background app's network after seconds (source, and 12 of 12 on an emulator).
* PAGE-WHOLE-IPHONE-TRIAL, review: one Rust library serves both systems, 56 of 56 frames exact (behaviour, iOS 26.2 simulator).
* PAGE-WHOLE-ANDROID-TRIAL-REVIEW, **blocked**: the relay's new key locks out the older iOS shell. Its fix runs; no other row is needed.
* RAW-QUIC-NAMES-SERIES-FIX, review: the app can name its series with no server change (read; the time tie per frame is theory).

Computers and the disk:
* COMPUTER-RECEIVE-COST-FIX: on macOS Chrome receives 99 MB/s and quinn 143 to 152; the server binds there, so these are lower bounds for quinn (measured, runners, loopback).
* WIRELESS-COMPUTER-QUIC-FIX, COMPUTER-NATIVE-REASONS-FIX: sources and scope corrected (reading). The browser on computers costs nothing more only while the phones keep the page.
* DISK-READERS-ADMISSION-FIX: at 256 sessions the ring takes 3.7 to 4.8 % less CPU a frame on x64, a tie on arm64; the wait is not judged, 16 sessions and up being saturated (measured, runners).

**Appended:** RUST-CLIENT-UNDER-CUBIC and review: PR 959 proposes `cubic-restart`, and the Rust client's 30 ms steps were never measured under it. APP-STUDIES-GATHER and review: the app studies sit on stacked branches, and their minors had no row; it waits for the reviews it reads.
**Order:** as the file says; three fixes first, SWITCH-CLIENT-KEEP-ON-LOST-FIX moved up among them, then the reviews. By heartbeat 8 rows run; 31 are ready or due within 30 minutes. RemoteTrigger is not in this session (ToolSearch: "No matching deferred tools found"); no row started by hand.
**Left for a later run:** the wording minors of PRs 973, 968, 978 and 975.

**Waits for the owner:** (1) merge PR 972, then PR 975, and close the ten PRs that 975 replaces. (2) PR 959, or keep `bbr`, or `bbr-bound`; RUST-CLIENT-UNDER-CUBIC adds the app's side. (3) Confirm that the first version reconnects and the move waits. (4) An app over WebTransport as it is, PR 969: reviewed, no server change. (5) The candidate's 2 % bound: a new design, or drop the candidate. (6) The phone runs: sitting C, its tools reviewed; the S23 link kit once its fix is reviewed. (7) From before: how to replay 5G at its rate; may the server pause a frame it has begun?

**Ready to merge, by their reviews (none merged), beside the earlier lists:**
* into the release: `claude/release-gather-11` 26597eb66 (972), then `claude/controller-studies-gather` 68364e04b (975); `claude/controller-candidate-tests` e526f0f5a (973), `claude/raw-quic-series` a2919e4d5 (969).
* into `claude/page-kept-whole`: `claude/page-whole-background` b8c21e354 (970). Not `claude/page-whole-android` (966) yet: two reviews passed its return work at 0a1630271, but the trial's blocker is open; `claude/page-whole-iphone` 0609db250 (974) goes into it and has moved since with its running fix.
* into `claude/ring-fewer-notices`: `claude/rust-client-drain` 5e5813c64 (967).
* into `claude/reconnect-keeps-dead-wifi`: `claude/reconnect-move-by-case` e7ea56ac5 (968), then `claude/quiet-wifi-native-keeps-asks` 22b319786 (978).

## 2026-12-26 12:41 UTC

**Ended since 09:41** (about 70 rows, one blocked; emulators, simulators, runners and containers, no phone):

The controller, the list and the server:
* RUST-CLIENT-UNDER-CUBIC, review: under `cubic-restart` a lone frame reaches the Rust client in 13.4 ms, against 16.5 under `bbr-bound` and 40.4 under `bbr`, decode off; decode on, 39.2 against `bbr-bound`'s 33.6 (measured, emulator, loopback). The app needs no controller of its own.
* LIST-BOUNDED-TRIAL, review, fix, review: by its rule today's messages stay. The list wins a burst's slowest step (0.38× and 0.68× today's best) and ties the rest; the "sooner first picture" was the rig's and is withdrawn (measured, container, 20 Mbit/s relay). LIST-GESTURES-TRIAL runs.
* CONTROLLER-AND-LIST-PAGE, review, fix, review: the owner's page is ready, `docs/queue/CONTROLLER-AND-LIST-PAGE/page.md`.
* QUIET-CLIENT-AT-RESTART: a restart whose close is lost held the view about 30 s in 2 of 2 such rounds; a 1 s keep-alive ended 6 of 6 within 0.5 s of the new server (measured, emulator, few rounds). Its review runs.
* SERVER-CPUS-BY-LOAD: keep two cores (theory on measured costs). RECEIVER-OVERRUN-SENDS, fix, reviews: `bbr` sends Chrome 1.95× on a fast loopback, the bound 1.04× (measured, one runner).
* DISK-READERS on runners, fixes, reviews: the ring never passes 4 threads, the pool reaches 270 (measured, two runners); wording corrected.

The app and the page:
* QUIET-WIFI-PAGE-KEEPS-ASKS, review: at a silent Wi-Fi the page lost 0 of 25 tries, the release 16 of 26 (measured, emulator). The switch client: 0 of 43.
* PAGE-WHOLE-ANDROID-TRIAL-FIX, review: the relay's key reaches the iOS shell, 56 of 56 exact; the last run's blocker is closed. PAGE-WHOLE-IPHONE-RETURN-FIX, review: Android's fix cures the iPhone's return, 3 of 3 (behaviour, simulators).
* APP-CLIENT-WITHOUT-WEBTRANSPORT, review: the page takes the app's link by itself. IOS-SHELL-SERVER-LOST runs on the lost frames.
* UNDER-PAGE-PHONE-KIT-FIX, LINKS-PHONE-KIT-FIX, FINGER-SCROLL-CELL-FIX-2, reviews: three phone kits have no blocker left.
* APP-PAGE-AFTER-THE-NIGHT, review; APP-STUDIES-GATHER: nine app studies stand on PR 990; its review runs. PRs 966 and 974 are out: two QUIC endpoints for one relay.
* FRAME-BUFFER-REUSE-THEORY: no change proposed (theory).

**Blocked:** CLEAN-UPS-OF-THREE, only at its pull request, refused to that session. Two of three items are done and pushed; no row appended to open it.

**Appended, each with its review:** RELEASE-GATHER-12: a dozen reviewed PRs are in neither 972 nor 975, and most conflict with them. UNDER-PAGE-WHOLE-TOGETHER: PRs 953, 981 and 956 fix one view, conflict, and were never measured together. APP-RELAY-ONE-ENDPOINT: which endpoint the one relay keeps, with the run that choice needs.
**Changed:** CLEAN-UPS-OF-THREE-REVIEW reads the pushed branch and no longer waits for `done`. SWITCH-CLIENT-KEEP-ON-LOST-FIX-REVIEW has nothing to review and is told so. NATIVE-IDLE-PHONE-TOOLS takes the keep-alive's interval as an argument.
**Order:** reviews, then the rest; no fix is ready. By heartbeat 8 rows run; 13 are ready or due within 30 minutes. RemoteTrigger is not in this session (ToolSearch: "No matching deferred tools found"); no row started by hand.
**Left for a later run:** on `claude/list-bounded` the gate's lab part stops at the disk-access arms' patch check, before and after the fix; it matters only if that branch is gathered.

**Waits for the owner:** (1) Merge PR 972, then 975. (2) PR 959: the app's side is now measured and speaks for it. (3) Open the draft PR of `claude/clean-ups-of-three` into the release, so CI runs; and the range pass: keep it, drop that test arm, or wrap it. (4) The native client's keep-alive: PR 932 says 15 s, PR 956 says 1 s (73 B each time; the radio's cost is theory). (5) The list: today's messages by the rule, or the list for its bursts; LIST-GESTURES-TRIAL adds to it. (6) If the iPhone refutes our page: our buttons over native drawing, or native screens, first. (7) Page: keep dialling when Wi-Fi returns, or only at a loss; a phone decides. (8) A command's failed dial could wait as fills now do, which removes the `lost` flag: proposed, not built. (9) The server's hard CPU cap, or a weight. (10) Phone runs: the S23 link kit (`CONGESTION=bbr-bound`), the under-page kit, the finger test, sitting C. (11) From before: the first version reconnects and the move waits; PR 969; the candidate's 2 % bound; 5G at its rate; pausing a begun frame.

**Ready to merge, by their reviews (none merged), beside the earlier lists:**
* into the release, all in RELEASE-GATHER-12's brief: 921 8698bdb58, 930 bc1984871 (after 903), 979 c63ecd139, 932 c5908dd32, 917 bbac7615d, 890 527deebdb, 927 2ea0c3438 (its CI red on an outside download), 958 775e1cb93, 922 6faa7cbba, 898 e7e06bffe.
* into `claude/page-kept-whole`: 966 40e64284f; into it, 974 956fa267d and 977 c97fdedb3. APP-RELAY-ONE-ENDPOINT joins them to PR 990.
* into `claude/app-docs-gather`: 938 f09fd54b0; 926, 944, 971 and 982 are in PR 990.
* into `claude/disk-readers`: 980 b3e2e8ab0, which holds 942. Into `claude/reconnect-move-by-case`: 976 f43824f9d, beside 978 (they conflict in the line doc only).
* 961 abc82e0b8 into `claude/paint-under-page-android`; 934 963d6ff31 into `claude/native-change-on-apple`; 888 bb8af91f6 into `claude/app-features-by-route`; 891 c140423ad (`claude/list-bounded`, a lab trial). PR 956 has moved since its review at b572631a6.

## 2026-12-26 15:46 UTC

**Ended since 12:41** (50 rows, none blocked; the next run reads from 15:44; emulators, simulators, runners and containers, no phone):

The list and the server:
* LIST-GESTURES-TRIAL, review: the whole list shows the image a fast gesture stops on in 1.4–2.0 s, against 3.6–6.1 s today; slow scrolling ties (measured, container, 20 Mbit/s relay, 4 visits a cell). Its one loss, the turn back, came from the test: each arm turned at its own time. Fix ready; LIST-PROPOSAL waits on it.
* SERVER-REFILL-WHEN-BUSY, review, fix, review: under the small bound the link idles no more than under today's 10 MB, within 0.6 %, on 2–40 ms links below the host's edge (measured, one runner). Nothing to build. The 1 ms link is untested.
* SERVER-RESTART-RESET-ON-RELEASE, review, fix, review: after a restart a click takes 0.42–0.53 s, against 3.5 s (measured, one container, loopback, 3 visits an arm). PR 991.
* SERVER-CPUS-BY-LOAD, review: two cores stay the default (theory on measured costs).

The app, the page and changes of network:
* MOVE-AFTER-BOTH-DOWN-CAUSE, review: the half second a moved connection lost after both networks dropped is a stale 5 s round-trip sample kept when the address stays the same; with a new address the two tie (measured, emulator 6 rounds, namespaces 8). The review's blocker: older one-address results are not marked. Its fix is ready; STALE-ACK-RTT-FIX runs.
* QUIET-CLIENT-AT-RESTART, review: stands. UNDER-PAGE-WHOLE-TOGETHER, review: the view's three fixes hold together (behaviour, emulator, 3 rounds). UNDER-PAGE-WHOLE-ACCEPT-CLOSE-FIX, review: 10 dials in 10 s at a server that hangs up, against about 2 000.
* QUIET-WIFI-PAGE-KEEPS-ASKS-FIX, review: PR 979's tests state the new rule, 287 of 287; CI green.
* APP-PAGE-BY-THEORY, review: "our page kept costs twice the memory" is withdrawn: that arm had no QUIC client on the phone. The cost is unknown; PAGE-WHOLE-PHONE-KIT, running, builds the test.
* IOS-SHELL-SERVER-LOST, review: the server never died; the test relay left UDP after one slow second. 12 of 12 visits exact after the fix (simulators).
* APP-STUDIES-GATHER, review, fix, review: PR 990 is ready. NATIVE-IDLE-PHONE-TOOLS, review: the kit is ready.
* CACHE-COPY-OFF-WAIT, review: the cache copies after the picture; about 0.48 ms a frame off the wait (derived). FRAME-BUFFER-REUSE-THEORY, fix, reviews: no change proposed (theory).

Gathers, clean-ups and tools: RELEASE-GATHER-12 and review: 14 changes in PR 994, CI green. CLEAN-UPS-OF-THREE-REVIEW: no blocker, CI owed. HOST-SERVES-THE-PROBE-PAGE, fix, reviews: two holes closed. No blocker: the reviews of NATIVE-LIBS-16K-BRANCHES, UNDER-PAGE-WHOLE-DIAL-ASIDE-FIX-2, UNDER-PAGE-WHOLE-FIX-3, CALLBACK-APP-START-LINE, FALLBACK-SWITCH-WITHOUT-TYPE-FIX, COPIES-SOCKET-TO-SCREEN-FIX. SILENT-SESSION-AT-A-MOVE, review: PR 921 is already the fix. SWITCH-CLIENT-KEEP-ON-LOST-FIX-REVIEW: nothing to review.

**Appended, each with its review:** RELEASE-GATHER-13: six reviewed PRs are not in 994, two conflict with it in code. UNDER-PAGE-WHOLE-TOGETHER-2: PR 995 conflicts with the joined view. VIEW-DIALS-WHILE-HIDDEN: Android cuts a hidden app's network after about 5 s, and nobody has read whether the view goes on dialling. MOVE-AT-WIFI-BACK-NEW-ADDRESS: the move's one gain, 0.20 s, was measured with one address.
**Changed:** a dated correction in RELAY-MISS-REMEMBERED's brief.
**Order:** the list's fix, the move's fix, then the gathers. By heartbeat 3 rows run; 4 are ready or due within 30 minutes. RemoteTrigger is not in this session (ToolSearch: "No matching deferred tools found"); no row started by hand.

**Waits for the owner:** (1) Merge PR 972, then 975, then 994. (2) PR 959, the default controller. (3) The native keep-alive: 1 s (956, 996) or 15 s (932); and the phone cell, 10 s in its page or 15 s in its kit, one line before the first counted run. (4) Open the draft PR of `claude/clean-ups-of-three` into the release, so CI runs; and the range pass: keep it, drop that test arm, or wrap it. (5) Close PR 949: its copy of the fix was not kept. PRs 953, 981 and 956 are replaced by 996. (6) PR 990's body: delete its "Generated by" footer by hand. (7) Phone runs: the idle kit (917) is new. (8) From before: the list or today's messages, after LIST-PROPOSAL; reconnect first and the move waits; the iPhone's fallback design; dialling when Wi-Fi returns; a command's failed dial; the server's CPU cap; PR 969; the candidate's 2 % bound; 5G at its rate; pausing a begun frame; the S23 link kit, the under-page kit, the finger test, sitting C.

**Ready to merge, by their reviews (none merged), beside the earlier lists:**
* into the release: 994 e26bc7383 (after 972 and 975); all in RELEASE-GATHER-13's brief: 979 10d57a15f, 992 db9ba4fe2, 991 89ff64769, 986 1a96ec486, 987 1e09c1d15 (its CI red on an outside download), 917 dc9d70a05. 924, 985 and 988 are in 994.
* into `claude/under-page-whole-fix-2`: 996 ab233ea20. 995 bc057cb25 goes in by UNDER-PAGE-WHOLE-TOGETHER-2.
* into `claude/app-docs-gather`: 990 789a547ae, then 997 df27685b6 into it; 931 14e7adf2e.
* into `claude/list-bounded`: 993 b5d20c0e9. Into `claude/app-client-without-webtransport`: 989 377cef9ac.
* 983 `claude/link-ring-lean-16k` 05a0a0f5c and 984 `claude/rust-app-trial-16k` d889fa5e5, each into its base.
* Not 968 (its fix is ready), nor 951.

## 2026-12-26 23:50 UTC

**Ended since 15:46** (114 rows; the next run reads from 23:40; containers, runners, emulators, simulators; no phone, no lab host). Two ended blocked: DEPLOY-CANDIDATE, a test since fixed, and DEPLOY-LAB-HOST.

The deploy:
* DEPLOY-CANDIDATE-AGAIN, review: the candidate is `1a5f52324`, CI green, both images published; `--congestion bbr` takes the controller back without a build (measured, amd64 image, loopback).
* DEPLOY-LAB-HOST: **blocked**. The page needs root and a reboot, which the lab host's jobs do not have. Nothing was run there. DEPLOY-READY, the verdict, waits on it.
* DEPLOY-BY-HAND-PROOF: the page holds on ten kinds of host after two repairs; an update's gap is 4.1–4.3 s (measured, GitHub runners, no reboot, no firewall). It is on PR 1028, not in the candidate.
* DEPLOY-BROWSERS: no new fault in Chrome, Firefox or Safari. An old one is met at an update: a visit right after it failed 3 of 4 times on Android, the browser mixing two builds' files (behaviour, emulator).
* DEFECT-HUNT-SERVER-2 and -PAGE-2, reviews: 13 defects. The worst: one session could make the server hold exact frames without limit; a network change could leave a second session open; a bad exact frame could stop exact frames for good. Eight fix PRs, seven passed their reviews; 1029 lacks one test. None is in the candidate.

The list (container, 20 Mbit/s relay):
* LIST-PROPOSAL, review, fix, review: not proven by its own rule. Its losses have causes now: openings that dialled twice, 0 of 159 against 19 of 79 (measured, r40 and r150); a jump on small frames at r150, 0.78 of its wait, then 0.33 with a second repair (measured, 12 and 8 rounds).
* LIST-IN-THE-PRODUCT-BRANCH, review: built, off by default; two blockers, the fix runs. LIST-UNDER-CUBIC runs on the unfixed tip; the fix's review says what must be rerun.

The release, the server, changes of network:
* RELEASE-GATHER-13, review, fix, review: PR 999 is ready, CI green.
* STALE-ACK-RTT-FIX, review: after both networks dropped, a moved connection is 0.43 s sooner, level with a new one (measured, emulator, 6 rounds). MOVE-AT-WIFI-BACK-NEW-ADDRESS, review: with a new address the move gains 0.11–0.16 s, not decided at 8 rounds. Reconnect first stands.
* CUBIC-ON-A-DEEP-QUEUE: one candidate, a cap on what is in flight; a jump 914 to 215 ms at the cellular median (derived, nothing run).

The app and Safari:
* SAFARI-HOLD-WITHOUT-OUR-CODE, review, fix: a page with none of our code freezes Safari 27.2 too (measured, virtual Macs). Whether a real Mac does is not known. SAFARI-PAINT-DOCUMENTED-WAYS, review: a WebKit change after 27.2 may cure it (theory); its fix is ready.
* The app's routes (behaviour, emulators and simulators; the rest theory): Flutter, React Native and Capacitor each carry our page whole; WebF does not. A published WebTransport library opens our server on both phones; plain QUIC works on Android and gets no frame on the iPhone. Keeping our page whole is the one route where the viewer is written once (derived).
* RELAY-FORWARD-AS-READ: the relay's hand-over fell from 25–46 to 4–13 ms (measured, emulator). VIEW-DIALS-WHILE-HIDDEN: a view owing frames dials every 31 s while hidden; its fix waits on the review. PAGE-WHOLE-PHONE-KIT, -PREBUILT, reviews: the phone kit is ready, built by CI.

**Appended, each with its review:** DEPLOY-REHEARSAL-IN-A-VM: a virtual machine on a runner has the root and the reboot the lab host refuses; it stands in only if the owner says so. RELEASE-GATHER-14: the hunts' fixes and PR 998 sit on seven branches; the code joins cleanly in a scratch merge, one test file and two line docs conflict.
**Changed:** DEPLOY-CANDIDATE-DOCS also needs DEPLOY-READY. PEER-ACK-COUNT-WORDING started before its 00:15 and moved `claude/release-next` to `d377e5bb0` (documents and a test's comment); the candidate stays `1a5f52324`, by commit.
**Order:** the deploy, the release and the app's routes in turn, then fixes, then reviews. 5 rows run; 21 are ready or due within 30 minutes. No row started by this run: RemoteTrigger is not in the session (ToolSearch: "No matching deferred tools found").

**Waits for the owner:** (1) **The deploy's rehearsal, which holds the verdict:** give the lab host's job a narrow root and a reboot; or type the page there; or let the runners' proof and the virtual machine stand in. (2) Whether the deploy waits for the exact-frame fix, PR 1026: its hunt's review says a server strangers can reach should. (3) One line, `no-cache` on the page's modules, before the update, or keep the choice of 12-18. (4) Merge 999, which holds 972, 975 and 994; then the default controller, 959 (1021 joins both). (5) Safari: try 27.2 on a real Mac before filing the report; PR 796 or the documented way, after the fix's review. (6) The list: a begun image is not paused (the proposal's no), and the small jump if it stays slower. (7) React Native or Capacitor only if screens beside the page are wanted; `--raw-quic` as a shipped path or not. (8) 1026's side effect: a refused exact ask ends a running fill. (9) From before: the keep-alive, 1 s or 15 s; PR 990's footer; the clean-ups' CI; phone runs, now with the prebuilt kit; the server's CPU cap; pausing a begun frame; PR 969.

**Ready to merge, by their reviews (none merged), beside the earlier lists:**
* into the release: 999 f85ee6319; 998 453d084cb.
* into `claude/release-gather-13`, all in RELEASE-GATHER-14's brief: 1026 881427310, 1030 ae7a0090e, 1034 48fbc4c1e, 1032 3b1d81a37, 1037 cd98efd2e, 1035 b200641de, 1036 4abf36d05. Tests only: 1020 ec0c3786c, 1025 98d3f47c7.
* into `claude/list-bounded`: 951 aedff3378, 1027 336701659, 1031 49b87d215, 1038 e427eb683.
* into `claude/app-docs-gather`: 1005 0daf67277 (two file mentions need their commit first), 1007 f3249bc90, 1008 b9daee6d2, 1010 37119c864, 1011 001db8eed. 1006 15e792c82 waits on the trial's review.
* into `claude/app-studies-gather`: 1001 7268ee38d, before 1003.
* 996 d42b8d2a0 into `claude/under-page-whole-fix-2`, with 995 in it. 1000 eebbe38fc into `claude/page-whole-android`; into it, 1002 471d87fbf and 1012 f5e9c9d84. 968 046bc96df into `claude/reconnect-keeps-dead-wifi`.
* Not 1003, 1013, 1015, 1016, 1023, 1029, 1039: a fix or its review is owed.

## 2026-12-27 02:50 UTC

**Ended since 23:40** (65 rows; the next run reads from 02:48; containers, runners, emulators, simulators; no phone, no lab host). None ended blocked.

The deploy:
* DEPLOY-REHEARSAL-IN-A-VM, review: update, way back and forward again hold on a virtual server rebooted twice; ten fills exact, the swap 4.2–4.3 s, each reboot 12 s away (measured, one run, one machine, loopback, Chromium). DEPLOY-READY still waits on DEPLOY-LAB-HOST, blocked.

The release:
* RELEASE-GATHER-14, review: the hunts' fixes and 998 stand together, PR 1044, CI green.
* RELEASE-NEXT-WHOLE, review: gather 13 shows no loss against today's release but one undecided Wi-Fi cell; a server restart in a fill ends 1.6 s sooner on cellular. PR 959 keeps the scroll in time (44 to 63 of 63 steps) and its first picture is later in 25 of 25 cellular pairs, 71–222 ms (measured, container, relay). A reader refused by a full server never recovers, 29 of 29, in every version: FULL-SERVER-FIRST-DIAL-WAITS runs.
* FIRST-PICTURE-UNDER-CUBIC-RESTART, review: a first flight of 240 000 B in place of 12 000 shows the first picture 202 ms sooner on cellular, 58 ms ahead of `bbr`, with the jump and scroll kept (measured, same rig; no pause, no short queue).
* TEST-GAPS-2, review: 52 breaks on purpose, 42 caught; seven tests added; the page's leave and restore run as VIEWER-PAGE-CACHE-TEST.
* CHANGE-DURING-RESUME-DIAL, OVERTAKEN-DIAL-NO-EFFECTS, OVERTAKEN-FALLBACK-NO-EFFECTS, reviews: a network change during a re-dial dials the new network at once, and an overtaken dial changes nothing (order only, stand-in transports).
* ADMISSION-CROWDED-BY-SESSIONS-FIX, PEER-ACK-COUNT-WORDING, reviews: closed. OPEN-PRS-AFTER-GATHER-13, review, fix, review: of 406 PRs, 157 close now, 45 with 999. STUDY-PAGES-GATHER, review: three pages carried, twelve left out for links that do not resolve or a rule since changed.

The list and the controller:
* LIST-IN-THE-PRODUCT-BRANCH-FIX, review: both blockers closed, off by default. LIST-UNDER-CUBIC, review, fix, review: on the unfixed code the jump took 581 ms against 576, so it failed its own rule; today's requests bring 1.075 bytes per byte needed, the list 1.000 (measured, r150, 12 visits). The rerun on the fixed code runs.
* CUBIC-ON-A-DEEP-QUEUE, review, fix, review: the cap's safety rule corrected; 914 to 215 ms for a jump (derived, a model). Protocol and build done; the trial runs.

The app and Safari:
* React Native runs our planner unchanged and paints 56 of 56 exact, a new app sharing the planner, not our page whole. Its Rust sent a series 3.00 times over after idle pauses, 1.00 with the fix (measured, loopback). Its shell's Android paint is one level off, as the plain shell's is: the cause row is ready.
* CHOSEN-QUIC-RAW-TRIAL-FIX, review: the iPhone's newer QUIC API (iOS 26) carries 56 of 56 with the server unchanged; the earlier "no frame" was the older API's (measured, one simulator). CHOSEN-QUIC-WEBTRANSPORT-TRIAL, CAPACITOR-SHELL, IPHONE-PAINT-CORRECTED: reviews passed. WebF: the reading stands, its trial is ready. VALDI-TRIAL: works on both, an hour's build (behaviour).
* RELAY-FORWARD-AS-READ-REVIEW found a jump waiting behind a fill; its fix passed. RELAY-MISS-REMEMBERED-FIX, VIEW-DIALS-WHILE-HIDDEN: reviews passed. HOW-THE-APP-IS-STACKED-FIX: done, its review is ready.
* SAFARI-HOLD-WITHOUT-OUR-CODE-FIX, review: not our code, but the test machines also refuse today's Safari graphics memory, so the preview's clean runs prove no fix. SAFARI-PAINT-DOCUMENTED-WAYS, four fixes, three reviews: only the count of WebKit's copies moved; the documented way stays recommended (theory).

**Appended, each with its review:** FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE: the two cells missing before a word on the first flight. RELEASE-GATHER-15: the reviewed fixes and tests no gather names. ACCEPT-LIST-TEST-UNDER-LOAD: a test failing 2 of 5 under load that no row took.
**Changed:** DEPLOY-WITH-LIST also needs LIST-UNDER-CUBIC-ON-FIXED-TIP-REVIEW, since the verdict it reads was taken on unfixed code. A dated line in VIEW-NO-DIAL-HIDDEN: count dial starts.
**Found:** 880, 882, 967 and 982, which the PR table says no gather names, are already in `claude/app-studies-gather`. 897, 900 and 925 conflict with the release in Cargo files and probe scripts; no row.
**Order:** the release and the app's routes in turn, then fixes, then reviews; no deploy row can start. 6 rows run; 10 are ready or due within 30 minutes. No row started by this run: RemoteTrigger is not in the session (ToolSearch: "No matching deferred tools found").

**Waits for the owner:** (1) **The deploy:** let the virtual machine and the runners' proof stand in for the lab host, or give its job a narrow root and a reboot, or type the page there. Nothing else holds DEPLOY-READY. (2) Whether the deploy waits for the exact-frame fix, now inside 1044. (3) Merge 999 with a merge commit, then 1044; then 959. (4) The first flight, 240 000, 38 400 or 12 000: better after its row. (5) Close the 157 PRs of the table's *Close now*; archive 405, 408, 409, 436, 526, and 857 if 0-RTT is out. (6) `--raw-quic` as a shipped path, iOS 26 its floor. (7) Whether the twelve left-out study pages are worth rows, the phone decode pages first. (8) From before: `no-cache` on the page's modules; Safari 27.2 on a real Mac; PR 796 or the documented way; the list; screens beside the page; 1026's side effect; the keep-alive; PR 990's footer; phone runs; the server's CPU cap; PR 969.

**Ready to merge, by their reviews (none merged), beside the earlier lists:**
* into the release: 999 f85ee6319, then 1044 c955fdc5c (replaces the hunts' PRs and 998), 1047 e1958e29d. 1046 41966600f, 1051 e7741e8b7 (holds 1043, 1048) and 1019 a5ae4a590 go by RELEASE-GATHER-15.
* into `claude/release-next`: 1039 13df05f20 (switch off), with 1041 25ae007c3 into it; 1050 401ba7709 (lab). No PR: `claude/release-next-whole` cd94d98ec, `claude/deploy-rehearsal-vm` 724874c50.
* into `claude/app-docs-gather`: 1013 8e0572fef, 1014 083ece80a, 1018 0743bcf1b, 1022 4604f057e, 1024 49077f100. Into `claude/app-studies-gather`: 1003 5392578a8, after 1001.
* 1015 703988b51 into `claude/safari-bitmap-handoff`; 1004 21e1e2193 into `claude/under-page-whole-together`; 1017 6d57653c3 into `claude/relay-first-picture`.
* Not 1006, 1011, 1016, 1023, 1040, 1042: a fix or its review is owed.
