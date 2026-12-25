# CHANNELS-PORT-TO-WORKER-FIX-REVIEW: findings

Blind review, 2026-12-25, of CHANNELS-PORT-TO-WORKER-FIX: PR 870, `claude/channels-port-to-worker` at `3c600f750`
(into `claude/page-native-channels`), the fix's commits `952865836..3c600f750` over the reviewed `24426d1ea`. Read against
its brief (`queue-measure-2026-12-22.md` §CHANNELS-PORT-TO-WORKER-FIX), the findings it closes
(`CHANNELS-PORT-TO-WORKER-REVIEW/findings.md` B1, m1, m2) and §Reviews. The reviewer wrote none of the work.

## What was checked, and how

| check | how | result |
| --- | --- | --- |
| predictions pushed before the run | GitHub's activity for the branch: `952865836` (page only: I1/I2 widened to the socket, `socket-worker`'s prediction and refutation) pushed 07:14:36; `e8252e59f` (the code) pushed 07:14:50; run 51745743651 created 07:14:52 at `e8252e59f`, its only counted run | holds |
| the rows are the run's | artifact 17833357704 of run 51745743651 byte-compared (`cmp`) with `runs/51745743651/` (both JSON files, toolchain) | identical |
| m1's rows | `runs/51739045098/ios-iOS-18-6.json` and `ios-toolchain.txt` byte-compared with the first review's copies | identical; named on the page as a run of the earlier code, not counted |
| numbers recompute | `read.py` rerun on the committed rows; the first review's `held_check.py` rerun | every p50 / p95 of the page's table and its held − idle column (+18.1 / +24.4 on 18.6, +20.1 / +26.9 on 26.2) reproduce; 2 400 messages a runtime, all exact and in order; `socket: "open"`, no error, `webTransportInWorker: "undefined"` on both |
| the hold held | `held_check.py`: every held block of `eval-main` has a message delayed 30 ms or more, and every held cell (round × size) has such a block | 40 / 40 blocks and every cell, on both runtimes (and again in the mutant's run) |
| `socket-worker` broken on purpose | mutant `192bd81ca` on `claude/channels-port-to-worker-fix-review`: the page's main thread opens the socket and passes each message on to the worker (`via` still `socket-worker`, pongs sent back by the page); workflow `port-to-worker-fix-review-mutant.yml`, iOS job only, run 51748702044, the same runner image, Xcode 16.4, iPhone 16, 18.6 and 26.2 | **it moved**: held − idle p50 +30.7 ms (11 B) and +32.1 ms (frame) on 18.6, +34.6 and +31.8 on 26.2, against +18.1 / +24.4 and +20.1 / +26.9 for the work; within the mutant's own run its held p50 is 6 to 15 ms over both other arms, where the work's was within 3 ms of them; p95 80 to 103 ms against 49 to 67. Every message still exact and in order. Rows: `runs/51748702044-mutant/` |
| a control the brief did not ask for | the same mutant run: our worker's own 5 ms `setInterval`, every lateness of 2 ms or more logged; per block, the worst (`timer_check.py`) | the worker is not slowed by the hold: worst lateness a block p50 6.0 idle / 7.0 held ms on 18.6, 7.0 / 6.0 on 26.2; blocks with 20 ms or more 2 idle / 1 held and 2 / 4 of 120. So the arms' +18 to +27 ms comes from the route, not from a starved worker or runner. The timer reads in whole milliseconds and WebKit fires it near 10 ms, not 5: a coarse check (*measured*, simulators) |
| nothing in the Android half changed | `git diff 24426d1ea 3c600f750` over `lab/viewer-shell/android`, `channels/android.sh`, `runs/51739045098/android.json`: empty; `schedule.py android` gives the same bytes before and after (`cmp`) | holds; only the workflow's Android job is off (`if: false`, its comment names A1's run) |
| m2 | `worker.js`'s `readStream` fills one buffer of the frame's length once the 5-byte head is read | closed |
| the merged tree | `3c600f750` merged `--no-ff` onto `claude/page-native-channels` in a scratch tree: `scripts/gate.sh --quick --parts lab` green (`gate.log`; two lab steps skipped for their tools), `read_test.py` green, `check_links.py` 3 unresolved (the base's 3), every line doc within 12 288 B | holds; the full gate and CI's were not run here |

## Blockers

None.

## Minors

* **m1. The first socket frame block has two arrivals the page does not name.** 18.6, block 2 (round 0, idle, frame):
  638 and 706 ms, the first frame-size socket messages of the visit. They sit in the idle cell, so they widen no held −
  idle figure, and p95 (17.55 ms) is not moved by two of 200; a line naming a first-use cost would keep the rows and the
  page in step.
* **m2. "on average" in the owner's paragraph.** The 18 to 27 ms are differences of medians (held p50 − idle p50), not
  averages; "about 18 to 27 ms typically" says what the table holds.
* **m3. The Android job stays off at the branch's tip** (`if: false`). Right for this rerun, and the comment says so; a
  later row that reruns Android must turn it back on.
* The first review's m3 (iOS's why unsourced) stands as labelled: *theory*, not read at a WebKit commit. The mutant and
  the timer are consistent with it (one pass through the main thread is less than the mutant's two) and do not prove it.

## Verdict

B1, m1 and m2 of the first review are closed. The iOS socket arm ran as its pre-pushed protocol says; the rows are the
run's; the hold held; a socket whose messages pass the main thread on purpose is caught by the same measurement; the
worker itself is not slowed by the hold; the Android half is untouched. I2 stands for both iOS ways tried, on
simulators iOS 18.6 and 26.2, as an order of arms and no phone figure. Minors only, gathered at the end by the queue's
rule. **Ready to merge: `claude/channels-port-to-worker`, `3c600f750`** (into `claude/page-native-channels`).

## For the owner, in plain words

The fix tried the last way an iPhone app might hand data to our page's background worker without the busy main part of
the page in between: a local network socket the app opens and the worker connects to. We checked that the prediction
was published before the test ran, that the stored numbers are exactly what the test produced, and that the main part
of the page really was busy in every busy round. Then we broke it on purpose, routing the socket's data through the
busy main part, and the test saw it: messages waited 5 to 15 ms more than before. We also checked that the busy page
does not simply slow the worker down by itself; it does not. So the result is sound: on the iPhone simulators, every
way we can try today still waits for the page's main thread. These
are simulator results; they rank the ways and do not say how fast a phone is.
