# Which engine fixes the app needs, and which only a browser reader does

Written 2026-12-25 by ENGINE-FIXES-FOR-THE-APP's session, from the status files, PRs and evidence pages named in each row,
read at `claude/work-ledger` and `claude/release-v0` `851d5130c` that day. *Read* means read there; *measured* is a
named run's; *theory* and *derived* are labelled.

## The decision

The owner, 12-25: work that helps only other browsers can wait, unless the app needs it too, "like for webkit on iOS and
macOS". This page decides, for each open or merged item that exists for an engine other than Chromium, whether it
**goes on** (the app meets it, or it costs nothing to finish), **waits** (only a browser reader meets it: nothing more is
spent on it until the owner says so) or is **dropped**. App routes are not chosen here; the page is given to the
app-routes session.

Who can meet an item: **S** a Safari reader (macOS or iOS); **I** our page in WKWebView in an iOS app; **M** our page in
WKWebView in a macOS app (Tauri on macOS is WKWebView); **A** our page in an Android WebView (Chromium); **F** a Firefox
reader; **N** nobody, when the app paints and carries frames natively.

## The list

| # | item | where it stands | who meets it, by what evidence | verdict |
| --- | --- | --- | --- | --- |
| 1 | The bitmap hand-off in WebKit (PR 796, `claude/safari-bitmap-handoff` `4836f5ec9`, open into `claude/release-v0`) | built, measured, review done; owner's choice form A or B | **S** on macOS: the 13–17 s hold, 28 and 30 of 72 reader points, cured 12 of 12 (*measured*, GitHub macOS runners, `bitmap-hand-off.md`). **I**: no hold on the iOS 26.5 simulator, 24 WKWebView rounds and 12 of its Safari, longest silence 1.87 s (*measured*, `features-by-route/probe.md` Verdict 4). **M**: never tried. **A**, **F**: not met (Chromium; Firefox not run). | **waits** (*decided 2026-12-25 by the run below*): M does not hold on macOS 15 or 26, 24 of 24 rounds, while Safari holds 12 of 12 on the same runners. Its open question moves to the iOS 27 simulator (the hold follows Safari 27.2's WebKit, which an app gets only with the next OS): IOS-27-PAINT-STEPS. That run holds: PR 796 goes on for the app. |
| 2 | Repaint after a restored WebGL context (`client/paint/paint-worker.js:220`, in the release; PRs 726, 731, 742 are its evidence chain, open) | in the release | Found through S's hold, but any engine whose GPU process restarts loses a context (*theory*; not measured outside S). PR 796 §Restore: no round reached it once the hand-off was in. | **goes on as it is**: kept, nothing more built. The open docs PRs 726, 731, 742 merge as reviewed; no further Safari run. |
| 3 | The start of the paint when the context is already lost (PR 797, merged) | in the release | Any engine (an error message, `isContextLost()`). | nothing to do |
| 4 | The session's stall after some frames, T9 (`docs/transport/design.md`; PR 607 merged) and `recycleAtBytes` (in `downloader.js`, off by default) | measured; the owner's question open (macOS 15: recycle under 7 frames, or the WebSocket) | **S** on macOS 15: 7 frames a session whatever their size, 3 of 3 (*measured*, `safari-session.md`); macOS 26: none in 40 frames, once at 23 MiB in 1 of 3. **I**: WKWebView on the iOS 26.5 simulator carried 32 frames of 1 MiB on one session, exact, 3 of 3 (*measured*, probe.md Results 2), so the 16 MB stall that `recycleAtBytes` was built for (WebKit bug 319818, "by report") was not seen there. **M** on macOS 15: not met, its WKWebView (system WebKit `20621.3.11.11.3`) dialled no WebTransport and ran the page's WebSocket client, 12 of 12 (*measured*, run below); on macOS 26 (WebKit `21624.5.1.11.3`) it dials WebTransport, never past 9 frames here. **N** when the network part is native. | **waits.** No recycle by frame count is built. `recycleAtBytes` stays off; the iPhone sitting's session (a whole series on one session) decides whether it is dropped. |
| 5 | A first dial lost before its open is dialled again (PR 736, `claude/start-loss-redial` `3fbc435f5`, ready to merge) | review done, ready to merge; owner's decision on the 4 s | Found in the **app** on the Android emulator (a network change 0.6 s after the first dial); not engine-specific: Chromium's 1006 and refusal look the same (*read*, START-LOSS-REDIAL's Result). | **goes on** (A, I, M and every browser) |
| 6 | The dial deadline (`DialTimeoutError`, WebKit bug 319879) | in the release | Not WebKit's alone: Chromium stays pending too on a CONNECT never answered (*measured*, ARCHITECTURE §A dial that never settles). | nothing to do |
| 7 | Controls registered before the dial settles (PR 862, merged) | in the release | Found in I; a fault of the viewer on every engine. | nothing to do |
| 8 | Safari and a network change, the vendors' words (PR 843, docs, review done) | docs | S, and I or M when the page carries its own transport across a network change (the routes with no link). | **goes on as docs**, merged as reviewed; its owner question (post to WebKit or Apple) is closed by the 12-25 rule "No question is posted to Apple or WebKit". |
| 9 | Where Safari holds the asks, Safari draws the release, Safari's hold in WebKit's source (`where-safari-holds-the-asks.md`, `safari-draws-the-release.md`, workflows `safari-held-asks`, `safari-paint-hold`, `safari-draws-release`) | docs and lab, in the release | S; their question is item 1's. | **waits**: no further run, no WebKit report. The workflows stay (they fire on their own branches only). |
| 10 | The oldest WebView's limits (`probe.md` Item 13, Protocol 6, PR 838): on WebView 120 the slice slider runs bottom to top; insets 0 up to 133 | measured; the owner's choice (accept, or floor 124) | **A** only (*measured*, Android 15 preview image, behaviour only). | **goes on**: it is the app's; the owner's choice stands; nothing is built |
| 11 | The iOS app's page and shared memory (PRs 841, 855; IOS-PAGE-THREADS-FIX queued) | docs, simulator runs | **I** only. | **goes on** |
| 12 | WKWebView's routes: WebTransport by hash, the app origin, Lockdown Mode (PR 838) | measured on the iOS 26.5 simulator | **I**. | **goes on** |
| 13 | iPads and iOS 26 counted right in a visit report (PR 828) | open | S and I (an iPad's and iOS 26's user agents). | **goes on** |
| 14 | The notice to readers on other browsers (PR 887) | built, reviewed | S, F. It is the owner's ask of 12-25 and the companion of this page's "waits". | **goes on** |
| 15 | Firefox: the full-range AV1 colour lost in Firefox 155 (`element-colour-match.md` §5, bug 2057759, fixed for 157); the rigs' Firefox driver step in `scripts/gate.sh` | docs; one gate step | **F** only; no app route uses Gecko (*read*: none of the routes in `features-by-route.md`). | **waits**: no rerun on Firefox 157; the gate step stays until a simplify row weighs it |

Nothing in the queue's pending rows is for Safari or Firefox alone, so no row stops; what stops is the further work each
"waits" names (a recycle by frames, a WebKit report, Firefox reruns, more Safari runs).

## The one gap: WKWebView in a macOS app (item 1)

Pre-registered 2026-12-25, before any counted run, by this row's session.

*Decision*: whether our viewer in **WKWebView in a macOS app** holds about 15 s after a paint, as Safari for macOS does on
the same GitHub runners. It decides item 1: hold, PR 796 goes on for the app; no hold while Safari holds, PR 796 waits.

*The run*: workflow `mac-paint-steps` on `claude/engine-fixes-for-the-app` (from `claude/release-v0` `851d5130c`), the
same `paint-steps.js` and bound as `probe.md` Protocol 4 (§13's arms of `where-safari-holds-the-asks.md`), the product's
viewer from the release with `lab/redial-after-drop/beats.sh` applied. A macOS app of one window and one WKWebView
(`lab/devices/mac-shell-probe/Probe.swift`), its website data removed before each load. Routes: **M-app** (the viewer
from the app's own scheme, `probe://app/…`), **M-net** (from `https://probe-host.test:8443/…`), and **Safari** on the
same page as the control, through `safaridriver` (a fresh automation session each load). Arms `500ms` and
`after-restore`; 3 routes × 2 arms × 3 rounds, each round's six loads in an order seeded 1224 + round; images
`macos-15` and `macos-26`, each its own job. The first run in which every load gives its row is counted; any before
it is setup, reported, not counted.

*Outcomes, per route and image* (Protocol 4's words):

* **Passes**: in every `after-restore` round the 7 steps after the restore (or after the first step's paint, when no loss
  shows within 45 s) are painted and the view worker's longest silence from the first of them is under 2 s; and in every
  `500ms` round its longest silence from the first step is under 2 s.
* **Fails**: a view-worker silence of 10 s or more after a step in any round.
* **Neither**: silences between 2 and 10 s, or rounds of one route that disagree.

*What each leads to*: M-app or M-net **Fails** on an image → item 1 goes on (the hand-off is owed to a Mac app on that
macOS). Both **Pass** on both images while the Safari control **Fails** on the same image → item 1 waits, and the hold is
Safari's for macOS, not WebKit's on a Mac. The Safari control **does not Fail** → the run cannot tell the two apart:
nothing decided, said so.

*Theory*, which predicts **Fails**: WKWebView in an app and Safari use the same system WebKit and the same GPU process,
where the hold sits (`where-safari-holds-the-asks.md` §15: `RemoteImageBufferProxy::flushDrawingContext` unanswered, the
GPU process ended at 15 s). Against it: on the iOS 26.5 simulator neither WKWebView nor that simulator's Safari held,
on a different WebKit (8624.2.5.10.4 against Safari 27.2's 7625.2.8.18). The run records each route's WebKit version
(the app's `WebKit.framework` bundle version, Safari's), so a pass is read against the build it ran.

*Fixtures*: 80 copies of the contract's 16-bit grey frame (`grey-16.j2c`), `series-server` built for macOS with
`--allow-origin probe://app --allow-origin https://probe-host.test:8443`, the transport file with the leaf's hash, the
run's CA trusted by the System keychain and by the app. *Limits*: GitHub's macOS runners are virtual machines with
virtual GPUs; behaviour only, no time quoted as a reader's; one Safari and one WebKit per image; nothing of a real Mac.

## Protocol amended 2026-12-25 16:25 UTC, after setup run 51809960758 and before the next

Run 51809960758 (`eb49102a6`) is **setup, not counted**: not every load gave its row. (1) The first Safari load
(order 0) never started on either image: `safaridriver` was not yet listening (`safari.log`, connection refused).
(2) On `macos-15` every M-app and M-net load voided at "frame 1 not painted in 60 s": the app's WebKit there is the
system's `20621.3.11.11.3`, not Safari 27.2's `20625.2.8.18.4`, the page fell back to its WebSocket client (`client
ws`), and the run served no WebSocket ("the WebSocket dial failed (code 1006)"). *Seen, not counted*: on `macos-26`
the app's WebKit is `21624.5.1.11.3` against Safari's `21625.2.8.18.4`; every M-app and M-net row stayed under 0.6 s
(12 of 12) and every Safari row held 15.0–15.5 s (5 of 5).

Changed before the next run, nothing else: the driver waits for `safaridriver`'s `/status` before the first load; the
server also serves the WebSocket (`--websocket`) and the transport file names `ws_url` on the same host and port, so a
route with no WebTransport runs over the page's WebSocket client (where WebTransport is defined the page dials it, as
before). Bound, arms, order, routes and images unchanged. A route that runs over the WebSocket is named so in its result.

## Results: run 51813380560 (`c6e40c2bc`), 2026-12-25 16:28–16:40 UTC, counted

Every one of the 36 loads gave its row (18 an image); every frame received was exact on every route. Rows:
`lab/devices/features-probe/rows/mac-51813380560/` on `claude/engine-fixes-for-the-app`; the line a round is each
image's `steps.txt`. *Measured*:

| image | the system's WebKit (the app's) / Safari's build | route | transport | rounds | view worker's longest silence | loss shown | outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| macOS 15.8.3 | `20621.3.11.11.3` / `20625.2.8.18.4` | M-app | WebSocket | 6 | 0.12–0.48 s | 0 of 6 | **Passes** |
| | | M-net | WebSocket | 6 | 0.12–0.38 s | 0 of 6 | **Passes** |
| | | Safari | WebTransport | 6 | 15.04–15.40 s | 6 of 6 | **Fails** |
| macOS 26.7.3 | `21624.5.1.11.3` / `21625.2.8.18.4` | M-app | WebTransport | 6 | 0.12–0.74 s | 0 of 6 | **Passes** |
| | | M-net | WebTransport | 6 | 0.12–0.23 s | 0 of 6 | **Passes** |
| | | Safari | WebTransport | 6 | 15.03–15.54 s | 6 of 6 | **Fails** |

Every `after-restore` round of M-app and M-net painted its 7 steps, the last frame within 0.02 s of the last step (no
loss shown, so the 7 steps followed the first step's paint). Two `500ms` rounds of M-app on macOS 26 showed 6 of 7 steps,
a later frame shown in place of one, as on the iOS simulator (probe.md Verdict 4); the `500ms` bound is the silence
alone. Safari painted 2 of 7 steps in every round, its last frame 12.35–16.56 s after the last step.

## Verdict, with its scope

* **WKWebView in a macOS app does not hold, on macOS 15.8.3 or 26.7.3: item 1 waits.** The hold is Safari's on these
  runners, 12 of 12, not our page's in an app's web view, 24 of 24. PR 796 stays as built, unmerged, for a Safari reader.
* **Why they differ.** *Measured* (each load's process list, `rows/mac-51813380560/*/procs/`): Safari's GPU process runs
  from `/System/Volumes/Preboot/Cryptexes/App/System/Library/StagedFrameworks/Safari/WebKit.framework`, the app's from
  `/System/Library/Frameworks/WebKit.framework`, on both images. So Safari 27.2 brings its own WebKit (`7625.2.8.18`,
  read from its GPU process in `where-safari-holds-the-asks.md` §14), and an app's WKWebView gets the system's (`621.3`
  on macOS 15, `624.5` on macOS 26, `versions.txt`). *Derived* from these: every route that held runs WebKit 625; every
  route that did not runs 621 or 624, the iOS 26.5 simulator's `8624.2.5.10.4` included. That fits a hold that came
  with WebKit 625, not one of macOS; it does not separate WebKit 625 from the rest of Safari 27.2. An app gets 625 with the next OS (iOS 27 carries `8625.2.8.10.7`,
  `docs/native/evidence/ios-shell.md`), so the app may meet the hold there (*theory*). Appended: **IOS-27-PAINT-STEPS**
  (Protocol 4 on the iOS 27.2 simulator) and its review. *Corrected in place 2026-12-25*: it ran (run 51822029491, below):
  no route held on iOS 27.2, WebKit 625's own Safari included, so the hold is not WebKit 625's on iOS; item 1 waits on
  iOS 26 and 27.2 and on macOS 15 and 26. Not measured: an app's web view on macOS 27, whose system WebKit is 625.
* **Found**: on macOS 15 an app's web view has no WebTransport at all and the page ran on its WebSocket fallback, exact
  in 12 of 12. A Mac app on macOS 15 that keeps our network in the page rides the WebSocket. That is what the page is
  built to do, so nothing is to fix. It removes item 4's macOS 15 case from the app.
* **Scope**: GitHub's macOS arm64 runners (virtual machines, virtual GPUs), one Safari (27.2) and one system WebKit an
  image, §13's 80-frame grey series on loopback, the transport by hash with the run's CA trusted; behaviour only, no
  time quoted as a reader's; nothing of a real Mac's GPU, nothing of macOS 27.

## For the owner, in plain words

You asked which of our fixes for other browsers can wait and which an app needs. Most of them either already help
every browser (retrying a lost first connection, repainting after the graphics are reset) or matter only to Safari,
Firefox or the Android web view, as the table says. The open question was the big Safari freeze: on GitHub's test Macs,
Safari stops our viewer for about 15 seconds after a picture. We put the same viewer in a small Mac app's built-in web
view, on the same machines, beside Safari. Safari froze every time (12 of 12). The app never did (24 of 24): every step
showed its picture within a fraction of a second. The difference is that Safari 27.2 ships its own newer WebKit, while
an app uses the one built into the system, which is a version older. So the Safari-only fix (PR 796) can wait. One
catch: the next iPhone and Mac systems will give apps that newer WebKit, so we will test the iPhone 27 simulator next.
If the freeze shows there, the fix is needed for the app after all.

## Protocol 4 on the iOS 27.2 simulator: pre-registered 2026-12-25 17:40 UTC, before any run, by IOS-27-PAINT-STEPS's session

*Decision*: whether our viewer in **WKWebView on iOS 27.2** (the simulator's system WebKit `8625.2.8.10.7`, the 625
that Safari 27.2 brings to macOS) holds about 15 s after a paint. It decides whether PR 796's bitmap hand-off is owed to
the app on iOS 27 (item 1).

*The run*: workflow `ios-paint-steps` on `claude/engine-fixes-for-the-app`, `lab/devices/features-probe/ios-paint-steps.sh`
as `docs/app/evidence/features-by-route/probe.md` §Protocol 4 and its 03:20 amendment wrote it (on
`claude/app-features-by-route`): the release's viewer with `lab/redial-after-drop/beats.sh` applied, `paint-steps.js`,
the bound, arms `500ms` and `after-restore`, routes **I-app** (`probe://app/…`), **I-net** (`https://probe-host.test:8443/…`)
and the simulator's **Safari** as the control, 3 rounds, each round's six loads in an order seeded 1224 + round, the app
and Safari terminated and every origin's `WebsiteData` removed before each load. Two jobs of one run, started together:
iOS **27.2** on the `xcode-27` runner, and iOS **26.5** on `macos-26` as the control that repeats Results 5 of probe.md.
The iOS shell probe takes the scene life cycle `claude/ios-page-threads-run` gave it (`c7cf71495`; an app built with the
iOS 27 SDK does not launch without it, TN3187), on both jobs. The server and the packer are built once for macOS on
`macos-26` and given to both jobs. Each runtime's `WebKit.framework/Info.plist` and `MobileSafari.app/Info.plist` bundle
versions are recorded (`versions.txt`). The first run in which every load of both jobs gives its row is counted; any
before it is setup, reported, not counted.

*One change from probe.md's Protocol 4*, the one this page's 16:25 amendment made for the Mac: the server also serves the
WebSocket (`--websocket`) and the transport file names `ws_url` on the same host and port. Where WebTransport is defined
the page dials it, as before; a route that runs over the WebSocket is named so in its result.

*Outcomes, per route and runtime* (Protocol 4's words): **Passes**: in every `after-restore` round the 7 steps after the
restore (or after the first step's paint, when no loss shows within 45 s) are painted and the view worker's longest
silence from the first of them is under 2 s; and in every `500ms` round its longest silence from the first step is under
2 s. **Fails**: a view-worker silence of 10 s or more after a step in any round. **Neither**: silences between 2 and
10 s, or rounds of one route that disagree.

*What each leads to*: I-app or I-net **Fails** on 27.2 → PR 796 goes on for the app (its form A or B for the owner).
Both **Pass** on 27.2 → item 1 waits until every app route is measured. The 27.2 Safari control is reported either way;
the 26.5 job is read only as a control (a 26.5 route that Fails would contradict Results 5, and the run then decides
nothing until that is understood).

*Theory*, two predictions, neither preferred: (a) the hold came with WebKit 625 (this page's Verdict: every route that
held ran 625, every one that did not ran 621 or 624) → I-app, I-net and Safari **Fail** on 27.2; (b) the hold is the
macOS GPU process's or Safari for macOS's alone → every iOS route **Passes** on 27.2, as on 26.5. (b) is refuted by any
iOS 27.2 route that Fails; (a) by all three Passing. A 27.2 Safari that Fails while WKWebView Passes separates Safari from
WebKit 625 on iOS.

*Fixtures*: §13's series (80 copies of the contract's 16-bit grey frame), `series-server` built for macOS with
`--allow-origin probe://app --allow-origin https://probe-host.test:8443 --websocket`, the transport with the leaf's
hash and the run's CA in the simulator's keychain and in the app; one iPhone 16 simulator per runtime; each runtime's app
built with its runner's newest Xcode and SDK. *Limits*: a simulator, not an iPhone: behaviour only, its paint is not an
iPhone's GPU's, no time quoted as a reader's; one runner, one device type per runtime; the two runtimes on different
runners (macOS 26 against macOS 27), so a difference between them is the runtime's or the host's, not told apart here.

## Results: run 51822029491 (`5a19bff71`), 2026-12-25 17:37–18:09 UTC, counted

The protocol above was pushed at work-ledger `a73d68f2e` before the run's code. Every one of the 36 loads gave its row
(18 a job), none void; every frame received was exact on every route (8 or 9 of 8 or 9); every round asked the server
for each of its frames (7 or 8 asks written), with storage cleared before each load (`cleared.log`, 18 lines a job).
Every route ran over **WebTransport**: the server logged a QUIC session for each load (19 on 27.2: one load had two) and
no WebSocket session carried a frame; it did log 4 (27.2) and 9 (26.5) TCP connections to its port that ended at the
TLS handshake ("peer doesn't support any known protocol"), not read further: none was a load's transport. Rows:
`lab/devices/features-probe/rows/ios-51822029491/` on `claude/engine-fixes-for-the-app`; the line a round is each
runtime's `steps.txt`; the screenshots stay in the run's artifact. *Measured*:

| runtime (runner, Xcode) | WebKit / MobileSafari build | route | rounds | view worker's longest silence | loss shown | steps painted | outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| iOS 27.2, 24B8117 (`xcode-27`, macOS 27.0.1, Xcode 27.3) | `8625.2.8.10.7` / `8625.2.8.10.7` | I-app | 6 | 0.13–0.65 s | 0 of 6 | 7/7 in 4, 6/7 in 2 (`500ms`) | **Passes** |
| | | I-net | 6 | 0.11–0.15 s | 0 of 6 | 7/7 in 6 | **Passes** |
| | | Safari | 6 | 0.12–0.14 s | 0 of 6 | 7/7 in 6 | **Passes** |
| iOS 26.5, 23F77 (`macos-26`, macOS 26.7.3, Xcode 26.6) | `8624.2.5.10.4` / `8624.2.5.10.4` | I-app | 6 | 0.12–1.20 s | 0 of 6 | 7/7 in 4, 6/7 in 2 (`500ms`) | **Passes** |
| | | I-net | 6 | 0.11–0.14 s | 0 of 6 | 7/7 in 6 | **Passes** |
| | | Safari | 6 | 0.11–0.30 s | 0 of 6 | 7/7 in 6 | **Passes** |

The last step's frame was shown 0.01–0.17 s after the last step on every route. The four 6-of-7 rounds are I-app's
`500ms` arm: one step's frame not shown, a later one shown in its place, as in probe.md's Results 4 and Verdict 4;
the `500ms` bound is the silence alone. The 26.5 job repeats probe.md's Results 5 (every route Passes there too).

## Verdict on iOS 27.2, with its scope

* **WKWebView on iOS 27.2 does not hold, from the app's scheme or from the network: item 1 waits for the app on iOS 27.**
  0 of 12 WKWebView rounds and 0 of 6 of the simulator's Safari reached 2 s of silence; the longest was 0.65 s.
  PR 796 is not owed to an iPhone app on this evidence; it stays as built, unmerged, for a Safari for macOS reader.
* **The hold is not WebKit 625's on iOS.** *Measured*: iOS 27.2's own Safari, on WebKit `8625.2.8.10.7`, Passes. Theory
  (a) of the protocol is refuted, (b) stands: every route that held so far is Safari for macOS (its staged WebKit 625);
  no iOS route has held, on 624 or 625 (*derived*, from this run and the Mac run above).
* **Left open**: a Mac app's web view on macOS 27, where the system's WebKit is 625 and the hold may follow it there;
  the `xcode-27` runner is macOS 27.0.1 and could run this page's Mac protocol (`mac-paint-steps`) as written. Until
  then item 1's "waits" does not cover a Mac app on macOS 27. Nothing is to fix from this run: no route showed a
  defect or a waste.
* **Scope**: one iPhone 16 simulator per runtime on GitHub's arm64 macOS runners (virtual GPUs); the two runtimes on
  different runners and Xcodes; §13's 80-frame grey series from the runner's own address; WebTransport by hash with the
  run's CA trusted; no Content-Security-Policy and no cross-origin isolation on either route. Behaviour only: no time
  is a reader's and nothing here is an iPhone's GPU (item 11's device check stands).

## For the owner, in plain words (iOS 27)

We feared that the 15-second freeze Safari shows on GitHub's test Macs would reach an iPhone app with iOS 27, because
iOS 27 gives apps the newer WebKit that this Safari carries. We ran the same viewer test on the iOS 27.2 simulator, in
our app's web view (both loading the viewer from inside the app and from the network) and in that simulator's Safari,
beside an iOS 26.5 run as a check. Nothing froze: every step showed its picture, the longest pause was under a second,
on both systems and every route, and every picture arrived exact over WebTransport. So the freeze belongs to Safari on
the Mac, not to the newer WebKit on the iPhone, and the Safari-only fix (PR 796) is still not needed for the iPhone
app. One case is still untested: a Mac app on the coming macOS 27, which gets that newer WebKit; it can be run the same
way on GitHub's macOS 27 machines. A simulator is not an iPhone, so the check on a real phone still stands.
