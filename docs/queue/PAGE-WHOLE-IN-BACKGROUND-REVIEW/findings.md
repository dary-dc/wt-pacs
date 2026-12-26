# PAGE-WHOLE-IN-BACKGROUND-REVIEW: findings

Blind review (this session wrote none of the work) of PR 970, `claude/page-whole-background` at `b8c21e354`, into
`claude/page-kept-whole` (`e97022228`): `docs/app/evidence/page-kept-whole.md` §8, workflow `page-whole-background.yml`,
`lab/viewer-shell/android/run.sh`, raw rows `background-51904392537/`. Read 2026-12-26.

## Checked, and held

* **Pre-registered before the counted run.** §8's protocol at `cdb3a8ef1` (committed 05:27:58 UTC); counted run
  51904392537 at `ff017f008` created 05:41:37 UTC. Between them only `run.sh` (stdin from `/dev/null`, `dumpsys`
  grepped) and the workflow's protocol line changed; fixture, cells, seed and predictions unchanged
  (`git diff cdb3a8ef1 ff017f008`). The setup run 51902498173 (cancelled) and 51903007511 (1 cell) are not counted.
* **Order.** `random.Random(20261226)` over {5, 60, 600} × {home, screen} × 2 recomputed: equals `order.txt`.
* **Rows recomputed** from `rows.jsonl`, `away-*.txt`, `relay-*.log` (*measured*, one API 36 x86_64 emulator,
  WebView 133.0.6943.137, relay on the runner): slice 28 (`frame 28`, relay frame 27, 0-based) painted 12 of 12, ms
  as the table (101 to 719); app uid 10216 TCP line to port B7FC in state `01` at the end of all 12; app process
  adj 700 sent home, 0 screen off, `isFrozen=true` with adj 900/910 only at the end of cells 8 and 11 (home 600 s);
  "ended: connection lost: timed out" and a second "opened" in all 8 cells of 60 s and 600 s, none in the 4 of 5 s.
  P1 refuted as worded, P2–P4 held: as the page says.
* **Quotes at their sources, verbatim** (whitespace and typographic apostrophes aside): A1, A2, A4, A6
  (developer.android.com and source.android.com, fetched 2026-12-26); A3 (`ConnectivityService.java` 2121–2122,
  3580–3592, 3699–3711; `InetDiagMessage.java` 471–475, 410–416 at `2519a7873152`); A5 (`AwContents.java` 3020–3027,
  3742–3750, 3830–3842 at `153.0.8010.0`); I1, I2, I5 (Apple's documentation JSON); I3 (TN2277, every phrase);
  I4 (`ProcessThrottler.cpp:49, 376–377`, `ProcessAssertionCocoa.mm:199–200`, `NetworkProcess.cpp:2785–2806` at
  `WebKit-7625.2.8.18.3`); quinn `endpoint.rs:215–216, 360–361` at `quinn-0.11.11`; quinn-proto
  `config/transport.rs:376` at `quinn-proto-0.11.19`; `main.rs:46, 50, 136–145` and `downloader.js:34` as cited.
* **Counts add up** (*theory*, as labelled): Rust 0 + 2 + 10 = 12 (+2 keep-alive), Kotlin 8, Swift 6 + 3 = 9;
  285 + 12 = 297, 120 + 8 = 128, 70 + 9 = 79.
* **Code and scope.** Only lab files, the page, its raw rows and the line doc changed; nothing removed from the page
  (no in-place correction owed). The workflow: push to its own branch only, `contents: read`, no secret, actions
  pinned by the commits other workflows use. `bash -n run.sh`, the YAML parse and `scripts/comment_budget.sh` green;
  the branch merges cleanly onto `claude/page-kept-whole` and every line doc there is under 12 288 bytes (largest
  12 283). No new test, so no mutant owed. `scripts/gate.sh` not run in this container (as the row's own status says,
  its prerequisites need wasm-pack); CI's gate does not run on a PR into `claude/page-kept-whole`.

## Minors (wording and labels; the decision does not move; for the gathering row)

* **m1, the listener is not measured.** The device-side listener on port B7FC and the server end of the loopback
  connection belong to uid 2000 (adbd, `adb reverse`), not the app: the relay runs on the runner. The cell measured
  the app's own loopback *client* socket surviving a freeze, not the app's listener. The Answer ("the listener and
  the page's WebSocket survive, frozen or not (*measured*, 12 of 12)") and the 60 s Android cell ("listener and WS
  kept (A3 …; *measured*)") should read: the app's end of the loopback WebSocket *measured*; the listener *source*
  (A3: `LISTEN` is never closed).
* **m2, no positive control.** No non-loopback TCP socket of the app existed, so the cell cannot tell "loopback
  exempt" from "nothing destroyed". `handleDestroyFrozenSockets` destroys at once only when
  `!mDelayDestroySockets || !isCellNetworkIdle()` (`ConnectivityService.java:3590`); else it waits. That the
  exemption is why the socket lived rests on A3 (*source*); the page's "exempts loopback ones … (*measured*)"
  should say the survival is measured and the cause is read.
* **m3, TN2277's recipe is three steps together.** "putting your app in the background / ensuring that the app is
  suspended / locking the screen" is one sequence that made iOS 4.0–4.3 reclaim, not "locking the screen" alone. The
  iOS screen-off cell's "so the likeliest reclaim" is *derived* and should be labelled so.
* **m4, the WebView's version.** The emulator's WebView was 133.0.6943.137 (`stock-webview.txt`); §8 names none and
  the Fixtures paragraph's "WebView 162" is another page's. A5 was read at Chromium 153. Name 133 in §8's fixture.

Ready to merge: `claude/page-whole-background`, `b8c21e354` (into `claude/page-kept-whole`; not merged by this row).
