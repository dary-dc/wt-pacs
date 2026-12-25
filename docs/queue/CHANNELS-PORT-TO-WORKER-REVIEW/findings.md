# CHANNELS-PORT-TO-WORKER-REVIEW: findings

Blind review, 2026-12-25, of PR 870 (`claude/channels-port-to-worker` at `24426d1ea`, into `claude/page-native-channels`)
against its brief, its plan and §Reviews. The reviewer wrote none of the work.

## What was checked, and how

| check | how | result |
| --- | --- | --- |
| page pushed before the first counted run | `2e6d5cb9e` (protocol) committed 06:15:41; the branch's first run 51738485697 created 06:19:16 at `b819516cc`, a descendant; every counted run later | holds |
| the rows are the runs' | the three committed JSON files byte-compared (`cmp`) with the artifacts of runs 51739045098 (Android) and 51738658861 (iOS) | identical |
| numbers recompute | `read.py` rerun on the committed rows; an independent script (`held_check.py`) recomputes offsets, latencies and means | every p50 / p95 on the page, and its derived spans (+20 to +24, +21 to +28, p95 within 3.1, 35–48 ms), reproduce |
| the hold held | `held_check.py`: in every held block of a main-thread arm, a message delayed 30 ms or more; and every held cell (round × size) holds such a block | Android 80 / 80 blocks, iOS 18.6 40 / 40, iOS 26.2 40 / 40; held means of the main-thread arms 24.5 to 30.5 ms, as a uniform wait in a 50 ms busy loop gives (25, *theory*) |
| the handing-over broken on purpose | mutant `fd00306ba` on `claude/channels-port-to-worker-review`: `page.js` keeps the worker's port on the main thread and passes each message on (`via` still `port-worker`); workflow `port-to-worker-mutant.yml`, Android job only, run 51743640087, the same emulator image and WebView 133.0.6943.137 | the verdict's test fires: `port-worker` held − idle p50 +25.0 ms (11 B) and +26.3 ms (1 210 937 B), past the 10 ms refutation; every message still exact and in order. Rows: `runs/51743640087-mutant/` |
| `read_test.py` | rerun green; 8 mutants of `read.py` (least round trip inverted, midpoint dropped, the arm and length checks dropped, the rank's −1, order forced true, offset dropped, drift) | all 8 killed |
| nothing outside the brief | the diff: the shells' `channels` visit, its page, reader, schedule, workflow, the evidence page, two cells of `routes-without-a-link.md` §7.2, the line doc and the shells' README | holds; no product code |
| the merged tree | `24426d1ea` merged `--no-ff` onto `claude/page-native-channels` in a scratch tree: line docs within 12 288 B; `check_links.py` 3 unresolved, the same 3 as the base; `scripts/gate.sh --quick --parts lab` green (`gate.log`; two lab steps skipped for their tools) | holds; the full gate and CI's were not run here |

## Blocker

**B1. The iOS half answers only one of the ways iOS offers.** The brief: "for whatever iOS offers that reaches a worker,
on the simulators". The run tried one, a `WKURLSchemeHandler` response the worker keeps open; the page names as owed
"a loopback WebSocket or WebTransport from our worker to a native listener (§7.2's row), the one way left that might
pass the main thread there". A `WebSocket` exists in a dedicated worker in WebKit, and a native part can listen on
loopback (Network.framework), so the brief's iOS question is open, and the owner's line ("On iPhone, none of the ways we
tried avoids it") turns on that untried arm. Fix: CHANNELS-PORT-TO-WORKER-FIX. Android is not touched by it: A1 stands.

## Minors

* **m1. A complete iOS run is not reported.** Run 51739045098's iOS job was cancelled (the status file: "by mistake"),
  but its artifact holds a complete iOS 18.6 visit at `2c0394e66`, whose iOS code equals `5d43fe0f8`'s: 1 600 messages,
  every one exact and in order; `scheme-worker` held − idle p50 +17.9 ms (11 B) and +25.2 ms (frame), `eval-main` +27.6
  and +24.7. It agrees with I2, but the page says "one run per system" and §Rules asks misses and runs reported. Rows
  copied to `runs/51739045098-ios/`; the fix commits them under the branch's `runs/` and names them.
* **m2. The iOS stream reader is below its best for the frame size.** `worker.js` joins every chunk with all bytes
  pending (`new Uint8Array(pending.length + value.length)`), so a 1 210 937 B frame is copied once per chunk; the cost
  lands in both loads alike and does not move I2, but `scheme-worker`'s idle frame latency (6.67 and 7.35 ms p50) is
  not the arm's best against `eval-main`. The fix reads into one buffer of the frame's length once the length is read.
* **m3. iOS's why is unsourced.** "the chunks of a dedicated worker's load reach it through the main thread" stays
  *theory*, not read at a WebKit commit; the fix may cite the source for the socket and the load, or leave the label.

## Verdict

Android: A1 holds, on this emulator and WebView, and the mutant shows the measurement would have seen the main thread
had the port not reached the worker. iOS: I2 holds for the scheme response only; one blocker. Not ready to merge:
CHANNELS-PORT-TO-WORKER-FIX and CHANNELS-PORT-TO-WORKER-FIX-REVIEW appended.

## For the owner, in plain words

The Android result is sound. We checked that the protocol was written before the test ran, that the stored numbers are
the ones the test produced, and that the busy main thread really was busy in every busy round. Then we broke the Android
code on purpose, keeping the private pipe on the main thread instead of passing it to the worker, and the same test
caught it at once: messages were held up by about 25 ms, exactly like the slow paths. So "on Android, frames can skip
the busy part of the page" stands, for an emulator. The iPhone half is not finished: only one way was tried, and the
other way iOS offers, a local network socket from the worker to the app, was named but not run. A short follow-up row
runs it, and also reports a third iPhone run that was left out (it agrees with the others).
