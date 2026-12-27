# The page kept whole, built once on iOS: does Android's Rust library serve it as it is?

*Protocol pushed 2026-12-26 by one session before any counted run; the results below it are added as they land.
Labels as in `CLAUDE.md`: **source**, **theory**, **derived**, **measured** (a simulator or a runner shows behaviour and
order; no time from one is a phone's, and times are quoted only between arms interleaved on one machine).*

## The decision

[`page-kept-whole.md`](page-kept-whole.md) §6 step 6 is iOS's shell: the scheme serving the page, the relay through C,
the path monitor. §4 estimates its Swift at about 70 lines and its C entry at about 20, beside one Rust library shared
with Android. [`page-whole-android.md`](page-whole-android.md) built that library and Android's shell.

| outcome | leads to |
| --- | --- |
| one Rust library serves both systems and Swift stays near 70 lines | the count is a fact; a device is all that is owed |
| it does not | what iOS needs of its own, counted |

**The library is used as it is.** A change it needs is made for both systems and named here. *Made:* one line,
`mod ios;` under `#[cfg(target_os = "ios")]`, beside `mod android;`; the C entry `lab/loopback-relay/src/ios.rs`
is the same three calls as `android.rs` (start, network changed, stop), and `lab/page-whole/ios/relay.h` declares them.

**What is iOS's own** (*theory*, from the code):

* The page is served in the app's process by `WKURLSchemeHandler` (`page-kept-whole.md` §1), so there is no page
  server, no fixed port and no cookie: the page's door is not a socket. Only the relay listens, on port 0, and its
  door is the per-launch key in the upgrade's query, as on Android.
* iOS gives a network no handle like Android's `Network.getNetworkHandle()`. The shell names one by the interface the
  path leaves by and its gateways (`App.swift` `networkName`), and starts the relay on the monitor's first path, so no
  session opens before the network is named.
* The page on the app's scheme is never cross-origin isolated (`viewer-in-app-shell.md`), so it decodes on one thread;
  the product starts without isolation (`client/transport/consumer.test.mjs` `aPageNotIsolatedStarts`).

**Predictions**, each with what refutes it:

* The library builds for `aarch64-apple-ios-sim` as a static library with no change but the module line. *Refuted* by
  any other edit the build asks for.
* Every frame exact in a fill and on demand, through the relay in the app. *Refuted* by a frame that differs or never
  comes.
* The relay's door refuses an upgrade from another process on the loopback without the launch's key, or with a wrong
  one (403, 403), while the page in the app fills. *Refuted* by a 101. Its mutant (the key left out of the page's
  `ws_url`) draws nothing and leaves 403s in the relay's log.
* With the server's UDP dropped (`pf` on the runner, the simulator sharing its loopback), the relay gives up QUIC at
  1 s and the same frames come over the server's WebSocket. *Refuted* if the first frame waits near 30 s or a frame
  differs.
* The app sent away for 60 s and brought back shows the page as it was and answers the next ask. *Refuted* if not.
* Counts: Swift near 70 for the shell, the C entry near 20, the shared Rust as Android's plus the module line.
  *Refuted* past about 1.25 × either estimate.

**What the simulator cannot show, owed to an iPhone and never inferred here:** a real change of network (the
simulator's path is the Mac's; the path monitor's call is built and its first path seen, nothing more); suspension as
a phone does it (a simulator's background app is not frozen as a phone's; Apple's advice to close a listening socket
in the background, TN2277, quoted in `page-kept-whole.md` §1, is not exercised); memory and its limits; any time.

## Protocol

*Fixtures.* `scripts/demo-series.sh`'s first set, `dbts_a1`, built on an `ubuntu-24.04` runner (the job of
`page-whole-android.yml`), served by `series-server --raw-quic --websocket` on GitHub's `macos-15` runner (arm64),
`lab/safari-session/macos_build.py` letting the server build there. One iPhone 16 simulator of runtime iOS 26.2. The
app is `lab/page-whole/ios`: `App.swift` (the shell, counted), `Lab.swift` (the lab's visits, not counted), linked with
the relay's static library. The page is the product's viewer from the branch's tree, its `ws` client as shipped.

*Visits* (`lab/page-whole/ios/run.sh`; the app installed fresh before each, so no cache carries over): `fill` and
`on-demand` (the viewer's own check, `?check=1`, every frame's bytes against its hash); `first` (the first picture's
time from the page's load, `drive.js`); `on-demand` and `first` again with the server's UDP port dropped; `return`
(the first picture, a jump and five scrolls, the doors knocked on from the host with `curl`, the app sent away to
Settings for 60 s, brought back, a slice asked). Three rounds, each round's six visits in an order seeded before the
run (`20261226 + round`). *Mutant:* the key left out of `ws_url`, one `fill`.

*Read from each row:* the check's verdict and frame count; the first picture's time; the relay's log (which upstream,
its 403s); the doors' answers. *Counts* by `page-kept-whole.md` §4's rule, Swift by the Kotlin rule.

## Results

*Measured*, counted run 51917097087 at `611e3e8e1` (the protocol at `1cd548f7f`), rows in
[`lab/page-whole/rows/ios-51917097087`](../../../lab/page-whole/rows/ios-51917097087); the setup run 51914819378 at
`53bf637f0` (one round, not counted) in `rows/ios-setup-51914819378`. Xcode 16.4, SDK iOS 18.5, the app run on the
iOS 26.2 simulator (23C54), iPhone 16, `macos-15` arm64. The counted run's first attempt lost its series job to the
runner's clone of dav1d (HTTP 403); its failed jobs were re-run, nothing changed. A run started by the rows' own commit (51920930021) was cancelled, not counted.

**The library as it is.** It built for `aarch64-apple-ios-sim` as a static library and linked into the Swift shell with
no edit but `mod ios;` and no extra framework or link flag. *Prediction holds.*

| visit | round 1 | round 2 | round 3 |
| --- | --- | --- | --- |
| fill, every frame against its hash | 56 / 56 exact | 56 / 56 exact | 56 / 56 exact |
| on demand (3 asks, two raced) | 3 / 3 exact | 3 / 3 exact | 3 / 3 exact |
| on demand, UDP dropped | 3 / 3 exact, over the WebSocket | 3 / 3 exact, over the WebSocket | 3 / 3 exact, over the WebSocket |
| first picture, ms | 2844 | 1909 | 2175 |
| first picture, UDP dropped, ms | 2593 | 2422 | 3004 |
| doors, no key / wrong key | 403 / 403 | 403 / 403 | 403 / 403 |
| return: the ask after 60 s away, ms | 691 | 467 | 520 |

* **Exact.** Every fill and every ask exact, the page's `ws` client as shipped, through the relay in the app's
  process. The page not isolated (`crossOriginIsolated` false), as predicted.
* **The door.** While the page filled, `curl` from the Mac (the simulator's loopback is the Mac's) got 403 with no key
  and with a wrong one, and the relay's log shows the two refusals. The mutant (the key left out of `ws_url`) drew
  nothing: the page reported "the downloader failed to start: the WebSocket dial failed (code 1006)" and the relay's
  log six 403s. *Prediction holds.*
* **UDP dropped** (`pf` on the runner): each of the six sessions logged "no QUIC answer in 1s … goes over TCP", then
  "over the server's WebSocket", and painted. First picture, interleaved on one machine, median 2593 ms against
  2175 with UDP passing (on demand: 2330 against 1951); a simulator's times, not a phone's. *Prediction holds.*
* **Return.** The page as it was and the ask painted, 3 of 3. But in each round the relay's QUIC had ended while the
  app was away ("connection lost: timed out", read only at the first ask after the return) and the page re-dialled
  (105–180 ms between the loss and the new session), so that ask painted at 467–691 ms against 100–410 ms for the
  scrolls before. The 15 s ping did not hold it, so the app's process did not run while away (*derived*): the simulator
  does suspend it. This is Android's finding (`page-whole-android.md`, the background row), in the same library:
  Android's change to `over_quic` serves both systems: §The return's fix, measured here.
* **The path monitor.** On every visit the lab's own monitor saw the first path 7–143 ms after launch (`en0`, no
  gateway listed), and the page loaded, so the shell's monitor had fired and started the relay. No change of network
  was made: owed.

### Count, estimate beside built

`page-kept-whole.md` §4's rule at `611e3e8e1`; Swift by its Kotlin rule.

| part | estimated | built | where it grew |
| --- | --- | --- | --- |
| Rust, shared | Android's 368 | 370 | `mod ios;` and its `cfg` |
| Rust, iOS's own (`ios.rs`) | ~20 | 39 (+ `relay.h` 4) | as `android.rs` (54): the C strings read, the error printed, one relay a process |
| Swift (`App.swift`) | ~70 | 88 (1.26 ×) | the scheme serving the page 33 (est. ~50); the monitor and the C calls 19 (est. ~20); the key and the transport file 17 (not estimated); the app's entry and imports 19 (not estimated) |
| the page | 0 | 0 | — |
| the lab's (`Lab.swift`, `run.sh`) | — | 77, 121 lines | not the app's |

## The return's fix (pre-registered 2026-12-26, before its counted run)

*The decision.* Whether Android's fix in the shared relay (`over_quic` waits on `connection.closed()` beside the
page's messages, `page-whole-android.md` §The return's fix, merged here unchanged at `80a7ca331`) is iOS's fix too, so
nothing of iOS changes. Read here as: the return's first ask is never sent into the dead session. If it is in any
round, the next form is iOS's own return telling the relay (`didBecomeActive`, one C call), named and counted.

*Predictions (theory).* The simulator suspends the app's process while away (§Results, the return), so quinn's idle
timer cannot fire then; at the thaw it is 30 s past due and fires on the runtime's first wake. That wake is the thaw
itself, while the ask still has to cross the lab's file, the web view, the worker and the socket. So, with the fix:
(F1) the relay's log has `ended: connection lost: timed out` for the page's first session **before** the return's
`from the page: {"op":"request_frame",...}`, and that ask goes on a new session alone, 3 of 3; with the parent, the ask
on the old session first, as in §Results. (F2) The fix's ask is not slower than its round's parent's: Android's run
says the wait is the new connection's (dial and first frame), which both arms pay, so no gain is predicted beyond the
parent's failed ask. *Refuted:* F1 if, in any fix round, the ask precedes the loss; F2 if the fix's median is above the
parent's by more than the parent's own spread.

*Protocol.* The workflow's `[return]` run: the `return` visit only, two relays built at one commit for the simulator,
the fix and the parent (the fix with its `connection.closed()` arm taken out by `sed`, the same edit as Android's
parent: it is the mutant), three rounds, the two arms in an order seeded per round (`20261227 + round`), the app built
and a simulator made per visit. Read: the `after` ask's `ms` and the relay's log order. Behaviour on the simulator; an
iPhone's time is owed.

### Results (measured, run 51925707577 at `918cf6a20`, 2026-12-26)

Fixtures as §Results: `dbts_a1`, one iPhone 16 simulator of iOS 26.2, Xcode 16.4, SDK iOS 18.5, one `macos-15` arm64
runner; the `return` visit only, 60 s in Settings, then slice 28 asked; a fresh simulator and app per visit. Arms in the
order run: fix, parent; parent, fix; parent, fix. Raw rows:
[`lab/page-whole/rows/ios-return-51925707577`](../../../lab/page-whole/rows/ios-return-51925707577). Behaviour and an
order between arms on that runner; no time is an iPhone's. The rows' own commit started a full run (51930331526),
cancelled, not counted; so was the merge's (51925595033).

| arm | round 1 | round 2 | round 3 | the relay's log at the return |
| --- | --- | --- | --- | --- |
| fix | 515 ms | 520 ms | 630 ms | `session 1 ended: connection lost: timed out` before the ask 3 of 3: in round 1 30.7 s into the background, in rounds 2 and 3 at the thaw (0.78 and 0.35 s before the app's `active`); the ask then on a new session alone, 2.6 to 3.4 s after the loss |
| parent | 633 ms | 789 ms | 436 ms | rounds 1 and 2: the ask on the old session, the loss read 8 and 13 ms after it, a new session 0.19 and 0.22 s later, the ask again on it. Round 3: no loss; the old connection answered the ask, 79 s after the page's last one |

**F1 holds, 3 of 3.** With the fix the loss is read before the return's ask and the ask goes once, on a new session. In
two rounds it was read at the thaw, as predicted; in round 1 the process was awake 30.7 s into the background
(*derived* from the log's time), so the simulator does not always suspend at once. The parent's round 3 shows the
same: the connection lived through the 60 s away, so the process ran and its pings were answered (*derived*); with
the parent nothing failed that round. Why the simulator suspends in some visits and not others is not read here.

**F2 holds (not refuted).** The fix's median is 520 ms against the parent's 633 (its spread 436 to 789); against the
parent's two rounds with a loss, 633 and 789, the fix saves about the failed ask and its re-dial. The ask still waits
on a dial and a first frame on a fresh connection, 515 to 630 ms against 102 to 467 for the scrolls before; Android's
dial at `visible` was measured and withdrawn (`page-whole-android.md` §The return's dial): it made no ask faster.

*Verdict, with its scope.* On one simulator: Android's change to the shared relay is iOS's fix as well; nothing of iOS
changes, and the second form (`didBecomeActive` telling the relay) is not needed. An iPhone's time is owed.

## Two heights: the cause (pre-registered 2026-12-27, before its counted run)

*Found* (*measured*, elsewhere): the viewer's read-backs on the iOS 18.6 simulator, iPhone 16, are 1179×2277 on some
opens and 1179×1998 on others, exact at each, in this shell and in the React Native one alike
([`shell-react-native.md`](shell-react-native.md), run 52015336373: 3 of 12 plain visits taller, 5 of 12 React Native);
this page's own setup run 51914819378 had 1 of 3 `fill` visits taller, its counted run 51917097087 none of 9. A
read-back's size is the size the page last gave its view (`lab/viewer/check-view.js`, `controller.size`). *Derived:*
393×852 pt at 3× is 2556 px; 2277 = 2556 − 279 and 1998 = 2556 − 2 × 279, 279 px being the two safe-area insets,
59 + 34 pt; so the two opens differ by the insets taken once more, and neither is the full screen.

*The decision.* Which height a reader on an iPhone gets on a given open, and the fix that makes it the one the viewer
means: the screen less the insets once, as `client/viewer/index.html` lays it out under `viewport-fit=cover` (its
`--top`, `--bottom` from `env(safe-area-inset-*)`).

*Predictions (theory, unconfirmed).* (H1) Each visit's read-back is the size the page sent its view last, and the
page sends it at the view's start and again only on a window `resize` or a bar's change (`viewer.js` `size()`,
`makeRoom`). (H2) The taller visits sized with the insets resolving to 0 + 0 and never sized again; the shorter ones
sized with 59 + 34. (H3) `innerHeight` is 759 pt (852 − 93), not 852: the web view's scroll view takes the insets out
of the page's viewport (`contentInsetAdjustmentBehavior` left at `.automatic`) and the CSS takes them again, so the
shorter visits are the ones that take them twice. *Refuted:* H2 if a taller visit sized with non-zero insets, or a
shorter one with 0 + 0, or a taller one sized again; H3 if `innerHeight` is 852 pt in any visit.

*What each leads to.* H2 holds: the page's cause, fixed in the page by its canvas's own box deciding the size (a
`ResizeObserver` on the canvas in place of the window's `resize` and `makeRoom`'s call), which re-sizes on a late
inset as on any other change. H3 holds: the shell's cause, fixed in the shell by making the web view with
`contentInsetAdjustmentBehavior = .never`, so under `viewport-fit=cover` the page alone takes the insets. Both: both
fixes, each with its mutant. Neither: the cause is not ours and nothing is changed; what was seen is written here.

*Protocol.* The workflow `ios-page-heights.yml` on `claude/ios-page-heights`: this shell (`lab/page-whole/ios`) alone,
the `fill` visit 12 times, the app built once and installed afresh per visit on one simulator, iOS 18.6, iPhone 16,
Xcode 16.4 (the finding's). A lab-only user script (`lab/page-whole/ios/heights.js`, injected at document start) notes
`innerHeight`, the insets as the page's CSS resolves them (a probe padded by `env(safe-area-inset-*)`) and the
canvas's box at each size the page sends its view, each window `resize`, each change of the canvas's box and the
first paint; the shell notes the web view's `safeAreaInsets` and its scroll view's `adjustedContentInset` at load and
at the result. Read per visit: the read-back's size against the sizes sent, and H1 to H3. A fix's run: the fixed
shell or page and its parent (the fix removed, its mutant) interleaved in an order seeded per round, 12 visits each;
it holds if the fix's 12 are all at one height, 2277, and the parent shows the other in any visit. Behaviour on one
simulator; no time is quoted.

### The cause's results (measured, run 52038135017 at `f00b4c807`, the protocol at `fe9b87de3`, 2026-12-27)

Raw rows: [`lab/page-whole/rows/ios-heights-52038135017`](../../../lab/page-whole/rows/ios-heights-52038135017). Xcode
16.4, iOS 18.6 (22G86), iPhone 16, 12 `fill` visits, 56 of 56 exact in each. A run started by the rows' own commit
(52040319628) was cancelled, not counted.

| per visit | 10 visits | 2 visits (6th, 9th) |
| --- | --- | --- |
| read-back | 1179×1998 | 1179×2277 |
| `innerHeight` at every note | 759 pt | 759 pt |
| insets as the CSS resolves them, at load | 0 + 0 | 0 + 0 |
| the view's first size | 393×759 (9; the 1st visit: 393×666, the insets came 34 ms before it) | 393×759 |
| the window's `resize`, insets now 59 + 34, the canvas 393×666 | 63 to 702 ms after the page's `DOMContentLoaded` note, 340 to 787 ms after its time origin | the same |
| a size sent after it | 393×666, at once | **none** |

The shell's web view had safe area 59 + 34 pt and its scroll view's adjusted inset 59 + 34 pt at load (0 + 0 at the
result, after the page's layout), in all 12. **H1 holds**: each read-back is the last size sent, 12 of 12. **H3
holds**: `innerHeight` is 759 pt in 12 of 12, so every visit takes the insets twice, once in the web view and once in
the CSS. **H2 holds as to the taller visits** (sized at 0 + 0, never sized again); 9 of the 10 shorter ones too sized first
at 0 + 0 (11 of all 12), and were sized again by the window's `resize`. *Derived* (the rows do not note when the
listener was added; it follows from the code read and the absent size): the two taller visits are those where that
`resize` came before the page listened: `viewer.js` added its listener after `await connectView()` and the pair's
check (*read*, at `956fa267d`), so a viewport change during the connection was lost. Both causes are ours: the page's
(any browser, any change of the viewport while it connects, *theory* past this simulator) and the shell's.

*The fixes' run (pre-registered 2026-12-27, after the cause's run above and before its own).* Three arms, each
visit a fresh build and simulator, 12 rounds, the arms in an order seeded per round (`20261228 + round`): **fix**
(both fixes); **page parent** (the shell's fix, the page as at `956fa267d`: its mutant); **shell parent** (the page's
fix, the web view's adjustment left `.automatic`: its mutant). *Predicted (theory):* fix 12 of 12 at 1179×2277 with
`innerHeight` 852; shell parent 12 of 12 at 1179×1998 (the insets taken twice, now always re-sized); page parent at
least one visit not at 2277, if the insets still come late under `.never` (the cause's run: late in 12 of 12, missed
in 2). *Refuted:* any fix visit not at 2277; a mutant arm equal to the fix in all 12, which would say that fix is not
what decides it.

### The fixes' results (measured, run 52040445224 at `83f93b4a3`, the protocol at `bca89c382`, 2026-12-27)

Raw rows: [`lab/page-whole/rows/ios-heights-fix-52040445224`](../../../lab/page-whole/rows/ios-heights-fix-52040445224),
one folder per arm and round. The same simulator, Xcode and series as the cause's run; 56 of 56 exact in each of the
36 visits.

| arm | read-backs | `innerHeight` | the insets at load |
| --- | --- | --- | --- |
| fix | **1179×2277 in 12 of 12** | 852 pt | 0 + 0, then 59 + 34 |
| page parent | 1179×2277 in 9, **1179×2556 in 3** (rounds 2, 4, 11) | 852 pt | 0 + 0 |
| shell parent | 1179×1998 in 12 of 12 | 759 pt | 0 + 0 |

Every prediction held. With the shell's fix alone, a visit whose insets came after the page listened for them got the
full screen, the picture under the cut-out and the home bar (3 of 12); with the page's alone, the insets were always
followed and always taken twice. In the fix's arm the view was sized at 852 pt and again at 759 pt in 3 visits, the
canvas's observer following the late insets.

### The page's fix without the loop error (pre-registered 2026-12-27, before its counted run)

*Found* (*measured*, the cause's review): at `83f93b4a3` the viewer's page check (`client/viewer/check.mjs`, headless
Chromium) stops on `uncaught: ResizeObserver loop completed with undelivered notifications.`. *Theory* (the depth rule
unconfirmed by a trace): `makeRoom` set `--bar` or `--counts` inside their own observer's callback, which changes the
canvas, now observed at the same depth, so its notification cannot be delivered in that loop. *The change:* `makeRoom`'s
write goes to the next animation frame, all else of `83f93b4a3` kept. The canvas laid out by CSS flow (no `--bar`, no
`--counts`) is the simpler end state but replaces the absolute layout that `--base` and `--edge` place seven elements
by: not taken here.

*The decision.* Whether this form keeps the iOS fix. *Run:* `ios-page-heights.yml` as written: the three arms (fix:
this branch; page parent: `viewer.js` at `956fa267d`; shell parent), 12 rounds, the same seeds. *Predicted (theory):*
fix 12 of 12 at 1179×2277 with `innerHeight` 852; shell parent 12 of 12 at 1179×1998; page parent at least one visit
not at 2277. *Refuted:* any fix visit not at 2277 or stopped by an error. Run 52068137771, started by the fix's own
commit before this section, was cancelled and is not counted.

### The page's fix without the loop error: results (measured, run 52070117254 at `136a80a61`, the protocol at `366c0838e`, 2026-12-27)

Raw rows: [`lab/page-whole/rows/ios-heights-loop-fix-52070117254`](../../../lab/page-whole/rows/ios-heights-loop-fix-52070117254).
The same simulator, Xcode 16.4 and series; 56 of 56 exact and no error in each of the 36 visits. Run 52085355091, started
by the rows' own commit, was cancelled, not counted.

| arm | read-backs | `innerHeight` |
| --- | --- | --- |
| fix | **1179×2277 in 12 of 12** | 852 pt |
| page parent | 1179×2277 in 8, **1179×2556 in 4** (rounds 2, 3, 4, 12) | 852 pt |
| shell parent | 1179×1998 in 12 of 12 | 759 pt |

Every prediction held. In the fix's arm the canvas's observer followed the late insets in 5 visits (852 then 759 pt);
in the other 7 the view started at 759 and the observer's first call sent that size again (also at `83f93b4a3`: one
repaint with nothing new, kept). The page check in headless Chromium, the fix and `83f93b4a3` interleaved over 2 rounds
on the 12 steps of `client/viewer/run_check.sh` this container runs (the ts client; the wasm client's 2 need wasm-pack,
absent): fix 24 of 24 pass; `83f93b4a3` fails 14 of 24, on `uncaught: ResizeObserver loop completed with undelivered
notifications.` in 7 steps each round (`--leave` and the four other scripts pass)
([`page-check-loop-error.rows`](../../../lab/page-whole/rows/page-check-loop-error.rows)). A CSS-only change of the
canvas's room 300 ms after the view's start (`late.mjs`, 390×760 CSS px): the fix's last size sent is the canvas's box,
390×613, 3 of 3; `viewer.js` at `956fa267d` stays at 390×706, 3 of 3 (both read their 3 frames back before the change).
Behaviour only.

## Verdict, with its scope

**One Rust library serves both systems: yes**, as built, with one line of `cfg` and a C entry like Android's JNI. **Swift
near 70: 88, just past the 1.25 × the protocol set**, the excess being the per-launch key and transport file and the
app's entry, which the estimate left out; the scheme itself came in under its estimate. What iOS needs of its own:
the scheme in place of a page server (no cookie, no fixed port), a network named by the shell, and the relay started
on the monitor's first path. Scope: one iOS 26.2 simulator on one runner, the lab's series, behaviour only.

**Two heights: both causes ours, both fixed** (2026-12-27). The shell's web view took the safe area out of the page's
viewport as well as the page's CSS (the web view now leaves it to the page, one line); the page sized its view from a
window `resize` it listened for only after connecting (the canvas's own box now decides, in place of that listener and
`makeRoom`'s call; the bar's height is written in the next frame, so the viewer's page check passes in Chromium). Together: 12 of 12 visits at the screen less the insets once. Scope: one iOS 18.6 simulator, an
iPhone 16, the `fill` visit, behaviour only; the React Native shell's web view was not changed here.

## Fixtures and limits

The lab's `dbts_a1` (56 frames), one simulator runtime, the server and the app on one Mac over loopback; UDP dropped by
`pf`, not by a network. Owed to an iPhone, never inferred: a real change of network (the monitor's call is built, only
its first path seen), a phone's suspension and its limits on a listening socket, memory, any time. A real certificate
was not used (the lab's, pinned by hash). Step 1 (a series named on raw QUIC) is not built, as on Android.

## In plain words, for the owner

The iPhone app is the same small Rust part Android uses, untouched but for one line, and a Swift file of 88 lines that
serves our page from inside the app and hands its connection to that Rust part. On the simulator every image arrived
exact, another program on the device was turned away without the app's secret, and with UDP blocked the images came
over the fallback after the one-second wait. Coming back after a minute away, the app used to send its first request
into a connection that had died while it was away, then retry; Android's fix, in the shared Rust part, now ends that
connection the moment it dies, so the first request goes once, on a new connection (3 of 3, with nothing of iOS
changed). That first image still waits for the new connection, about half a second on the simulator. The picture's height also
changed from one open to the next: the app took the screen's notch and home bar away twice, and the page sometimes
missed being told about them; both are fixed, and every open now has the same height. The page's first fix tripped our own browser check (a warning that a layout
change came too late in a frame, which the check stops on); the bar's height is now set one frame later, the check
passes, and the iPhone run again gave every open the same height. What only a real iPhone
can show: a change of Wi-Fi to mobile, how the phone freezes the app, memory, and real times.
