state: done
started: 2026-12-25 14:49 UTC
heartbeat: 2026-12-25 16:23 UTC
by: XnFJN1bM
outputs: claude/native-gain-android 1f6ab321c, draft PR 890

## Plan

Decides (the brief): what our own transport still gains on Android at a network change over the page as shipped since PR 873.
Arms, one Android 36 emulator, one runner, one server (release tip's series-server, `--raw-quic` beside WebTransport, so `bbr-min-rtt-from-start` in no arm), one 60-frame series:
P the shipped page (`built`, release tip `851d5130c`'s client) in the app shell probe's web view (the web view cell's tools at `claude/webview-fetch-fill-cell` `87936ec45`, checked out pinned, not copied);
N `switch-client --mode native --trigger os` (client/native's plain reconnect on the system's word); M `--mode reconnect` (the new connection made before the old breaks); V `--mode migrate`: the switch client at `claude/native-keep-alive-late-route` `2448c66c7`, built for x86_64-linux-android, run over adb.
Cycles: `read` (one frame a second, one ahead; Wi-Fi lost at 8 s; a jump 9->40 once frame 9 is whole, just after the loss; Wi-Fi back at 20 s) and `fill` (the series as one ask, Wi-Fi lost inside it, back 12 s later).
Built here (the joining only): page.js `jump=F:J`; `lab/native-gain/` driver (seeded interleaved order, each try's rows) and reader (each moment's wait and late frames, both arms by one rule, tested and mutated); the workflow on this branch.
Measures: per moment the wait it adds (handover.py's `extra`: longest arrival gap over the moment less the usual gap before), the jump's wait, frames late at the pace.
Simplest first: if the dry run shows the switch client cannot run or bind from adb shell on the emulator, the Rust arms end there and the row says so (blocked only if nothing can be measured).
Checked: page pushed before the first counted run; dry run first; counted run 8 rounds x 4 arms x 2 cycles; verdict with its scope; review recomputes.

## Resume

2026-12-25 16:21 UTC: 16:21 UTC: counted run 51806019245 read and written up (10d75d6af); workflow homes fixed for the personal-path check (f7ecadb3a, its run 51813644922 cancelled: no rows from it). Next: the fix row and its review appended to the queue file, gate's lab part on the scratch merge, done.
2026-12-25 15:54 UTC: 15:54 UTC: counted run 51806019245 (bc98044c4, 8 rounds), its cell step since 15:26, about 50 min. Next: on completion, artifact to docs/app/evidence/native-gain-android/counted-51806019245/ (logcat left out, runner home as ~/), native_gain.py read, results, mechanism, verdict, line doc, done. (Earlier Resume lines' clock times were wrong by about an hour; the heartbeats are right.)
2026-12-25 15:32 UTC: 17:00 UTC: counted run 51806019245 (bc98044c4, 8 rounds) in its cell step. Next: on completion, artifact to docs/app/evidence/native-gain-android/counted-51806019245/ (logcat left out, runner home as ~/), native_gain.py read, results, mechanism, verdict, line doc, done.
2026-12-25 15:19 UTC: 16:35 UTC: dry run 51803807421 read (rows dry-1/, 702b8c90f); tools fixed at bc98044c4; counted run (ROUNDS 8, page and predictions at 0af154c22) started on native-gain-android.yml. Next: when it ends, download its artifact into docs/app/evidence/native-gain-android/counted-<run>/, native_gain.py read, results, mechanism, verdict.
2026-12-25 15:08 UTC: 16:00 UTC: draft PR 890 into claude/release-v0; dry run 51803807421 (ROUNDS 1) running at 0af154c22 (its gate-only rerun cancelled). Next: when it ends, gh api runs/51803807421/artifacts, read out/tries.jsonl and read.jsonl, fix, set ROUNDS 8.
2026-12-25 15:01 UTC: 15:40 UTC: page pre-registered and the joining pushed at 0af154c22 (claude/native-gain-android); dry run (ROUNDS 1) on native-gain-android.yml running. Next: read the dry run's artifact, fix, then ROUNDS 8 for the counted run.
2026-12-25 14:49 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25: docs/app/evidence/native-gain-android.md (pre-registered at 0af154c22). The counted run was 51806019245 at bc98044c4: 8 rounds x 4 arms x 2 cycles, 64 tries, none void. Rows are in counted-51806019245/.
Fixtures: one ubuntu-24.04 runner and its android-36 x86_64 emulator, WebView 162 (snapshot 1779747) in the app shell probe. The release tip's server ran with --raw-quic and no bbr-min-rtt-from-start. The series was 60 frames of 593 KiB. The switch client 2448c66c7 ran from adb shell on rtnetlink. Behaviour only; no phone's time.
Measured, Wi-Fi lost while reading: page 30-981 ms, native 150-203, reconnect 126-245, migrate 136-183. Not decided under the 100 ms rule. Loss plus jump (derived): the Rust arms were shorter in 6/6/7 of 8.
Wi-Fi lost in a fill: page 216-3084, Rust 108-260. Reconnect and migrate were shorter (6 and 7 of 8); native not decided. The jump and the late frames tie.
At Wi-Fi's return the page was shorter than reconnect, because the emulator keeps cellular up and the page never re-dialled.
Mechanism: in 3 of 16 losses the web view kept the dead session. The page saw cellular at 310-358 ms but waited 1.06-3.1 s for the close. Otherwise the kernel's word came about 35 ms before the web view's change, and the Rust handshake took 2 ms against 13-28.
Not explained: a new Wi-Fi connection's first frame took 105-256 ms in 12 of 16 Rust tries.
Prediction (a tie at every moment) refuted at the fill's loss and at the return.
Action: PAGE-DIALS-AT-CHANGE and its review appended (ledger 0be7ccef4).
Gate: --quick --no-browser stops at the WASM prerequisite here. The lab part was run by hand: GATE OK (log in the status dir). The comment budget, personal paths and links pass (3 pre-existing). native.md is 12 249 B. CI's gate did not run on PR 890.
Outputs: claude/native-gain-android 1f6ab321c, draft PR 890 into claude/release-v0.
For the owner: on Android our own transport is about a tenth of a second faster at a Wi-Fi loss, except when the web view keeps a dead connection (3 of 16). In those cases the page waited 1-3 s, which is the page's fault and is being fixed. After that fix, an Android app would be built for the iPhone's sake and for choosing the network, not for Android's wait.
