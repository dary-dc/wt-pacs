# DEPLOY-BROWSERS: the candidate in a reader's browsers

The candidate: `1a5f523243b4f87f1013ac2853f1e0a3dcb445a9` (`claude/release-next`, DEPLOY-CANDIDATE-AGAIN's Result); it
holds `f85ee6319` and `50aacdd88` (`git merge-base --is-ancestor`, checked 2026-12-26 20:10 UTC). Beside it, the deployed
`f893d7743`, so that an old fault is not called new. Behaviour only: CI runners, simulators and an emulator; **no time
here is a phone's or a reader's**.

## Decision

Whether a reader's browser shows the candidate as it should (DEPLOY-READY reads this page).

| Outcome | Leads to |
|---|---|
| Every step passes in every engine driven, or fails the same way on `f893d7743` | no new fault: ready on this count |
| A step fails on the candidate and passes on `f893d7743` | a new fault: its fix row, its review, both named in DEPLOY-READY's needs |
| An engine could not be driven | that engine *not seen*, named; never counted as a pass |

## Protocol (pre-registered 2026-12-26, this row, before the first counted run)

Engines: Chrome, Firefox and Safari on the macOS 26 runner (WebDriver: chromedriver, geckodriver, safaridriver);
Safari on the iOS simulator at the two latest iOS runtimes the macOS 26 runner holds (its Web Inspector through
`ios_webkit_debug_proxy`); Chrome on the Android 16 emulator (API 36, DevTools over adb). The page served by each
commit's own `server/dev-server.py` over `scripts/series-root.sh` (several series, the list at `/`), the series by each
commit's own `series-server` with `--websocket --reports`; the Linux deployment path (nginx, compose) by each
commit's own `release-browsers.yml` jobs, run as written.

Fixture: one exact HTJ2K series (`exact`, 40 frames of `client/contract/frames/grey-16`, 160×160, xxh3 digests) and its
AV1 view (`view`, `lab/redial-after-drop/pair.py`, Q 24, G 1, 10-bit cut), so that *Lossless* has something to ask.
The view's pictures are not of the exact series' source: only the exact frames' digests are checked.

Each arm (commit × engine) is one visit, arms in a seeded order (seed 20261226), 2 rounds. A visit's steps, each a
pass or a fail by name:

1. **check** — `?check=1&series=exact`: every frame received and exact by its digest, the zoom-1 readbacks equal to
   the CPU's where the engine lets the canvas be read (else *unchecked*, named).
2. **open** — `?series=view`: frame `1 / 40` shown within 45 s; the status line names the client; the notice present
   in Safari and Firefox and absent in Chrome (candidate only: `f893d7743` has no notice).
3. **report offered** — the ask (`#ask`) shown, and no report kept by the server (candidate only).
4. **scroll** — three wheel events on the picture, then the slider moved as a finger moves it: the number follows.
5. **jump** — `End`: `40 / 40` shown.
6. **lossless** — `#lossless` pressed: `✓ Lossless` within 45 s.
7. **hidden and shown** — the page hidden 10 s (another tab; on iOS, another app) and shown: a step after it shown;
   still no report kept before a yes (candidate only).
8. **list and back** — the list link opens the list (both series listed), history back: a frame shown again.
9. **network dropped and back** — the server's address removed for 10 s and restored: a step after it shown within 45 s.
10. **report sent after a yes** — `#ask-send` pressed, the page hidden: one report kept within 20 s (candidate only).
11. **WebSocket** — `?series=exact` from a series root whose WebTransport port answers nothing: every frame received
    over the WebSocket (`client ws` on the status line), frame shown, `End` shown.

Predictions (*theory*, from the code and the evidence cited): Chrome passes every step on both commits. Firefox: the
same, its WebTransport the client. Safari on macOS runners: the steps after the first paint wait about 16 s and the
WebGL2 context is lost (`docs/client/evidence/where-safari-holds-the-asks.md` §6): steps 4 to 9 pass late or fail on
**both** commits; a reader on these machines meets a frozen picture for about 16 s after the first step, then the page
recovers. Safari before 26.4 has no WebTransport: the page uses the WebSocket there. iOS simulator Safari: as macOS
Safari, plus the iOS notice. Android Chrome: every step on both commits.

Refuted by: a candidate-only failure in any step (a new fault), or a step that passes in Chrome on `f893d7743` and
fails in Chrome on the candidate.

Limits named before the run: runners have no real GPU (software or virtual renderers); the simulator and the emulator
show order and behaviour, never a phone's times; a finger's drag and pinch are not driven (wheel and slider only); the
page is served by the dev host, not nginx, except in the Linux deployment jobs; the network drop is the server's address
removed on the host (macOS, iOS) or the emulator's Wi-Fi turned off (Android), not a radio's loss.

## Results (measured, 2026-12-26)

**Counted run:** `deploy-browsers` run 52015475687 at `claude/deploy-browsers` `aa961ecde` (its page and server checked
identical to `1a5f52324` in `client/ server/ scripts/ deploy/`). Android and Linux also at run 52010402991 (`9ec918197`,
the same reader for them), with the same outcome. Rows: [`rows/`](rows/). The steps above were run as written; the
reader's own faults found in the runs before were fixed in the reader only (below), never in a step's claim.

| Engine (fixture) | Candidate | `f893d7743` |
|---|---|---|
| Chrome 159, macOS 26.7 (WebDriver) | 2/2 visits, every step | 2/2, every step |
| Firefox 162, macOS (WebDriver) | 2/2, every step; over the WebSocket, its WebTransport refusing the runner's local root | 2/2, every step |
| Safari 27.2, macOS (WebDriver) | every reader step 2/2; the page's own check loses the WebGL2 context 2/2 | the same |
| Safari 26.4 and 26.5, iOS simulator, iPhone 17 (inspector) | 4/4, every step, over WebTransport | 3/4; one visit lost the inspector at the hide (the reader's link, not the page) |
| Chrome 133, Android 16 emulator, deployment (DevTools) | 4 visits: 3 pass, 1 fails after a switch of commit | 4 visits: 2 pass, 2 fail after a switch of commit |
| Linux deployment checks (`release-browsers.yml`'s) | fallback check 18/18 ok; Chromium, Firefox, Chromium without WebTransport pass; WebKit: no WebGL2 on the runner | the same, but Chromium without WebTransport says `client ts` (that check expects the candidate's naming) |

* **No step fails on the candidate that passes on `f893d7743`.** Every exact frame matched its digest in every engine
  reached; the readbacks equalled the CPU's in Chrome, Firefox and iOS Safari (macOS Safari's are not read: context lost).
* **The notice** is where it belongs: none in Chrome (macOS, Android); "Made for Chrome, Edge…" in Firefox and macOS
  Safari; "On an iPhone or iPad…" in iOS Safari. `f893d7743` shows none (it has none).
* **The visit report:** offered (the ask shown) and nothing sent before a yes, in every engine; after a yes and a hide,
  kept by the server on iOS (2 each) and Android (2 each); under WebDriver the page's beacons left (1–2 each) and the
  server kept none, as it must for an automated visit (`server/src/transport/reports.rs`, `wanted`).
* **Safari on macOS runners** shows what `where-safari-holds-the-asks.md` §6 found: its own check loses WebGL2; a reader
  meets the steps late but met every one within 45 s here, on both commits. No new study.
* **Old, met at this very update: mixed builds from the HTTP cache (Android).** Each visit right after a switch of commit on
  the same origin failed in 3 of 4 switches (both runs, same seeded order; 0 of 4 in run 52007357246): `DownloaderClient.join is
  not a function` (the candidate's `view-worker.js` calls it; `f893d7743`'s `consumer.js` has none), *Lossless check failed*, and, on
  the candidate after `f893d7743`, no ask. *Derived:* both commits send modules without `Cache-Control`
  ([`stale-client-code.md`](../../../docs/client/evidence/stale-client-code.md), on the release branches), so a returning reader's
  browser can run the old modules beside the new page after the update, until a tenth of the old build's age passes. Not
  new (both commits' nginx templates); the owner's decision of 2026-12-18 (no `no-cache`) stands until they change it.
  On that last visit the reader counted a "beacon" before a yes: the old code's GET of `/visit-report` read from resource
  timing; the server kept nothing.

Fixes made to the reader during the runs, none to the product: the origin's stores wiped before each visit and before the
WebSocket step (a reused profile read frames and a kept choice); the viewer's own reload after a return from the
back-forward cache awaited; under WebDriver the beacon counted in the page (and from resource timing, which Firefox's
scripts reach); the simulator's inspector socket, its inner answers and its tab found by address; the emulator's DevTools
forwarded again before each visit.

Limits: CI runners and simulators, no real GPU (macOS Safari "Apple GPU" is the VM's), no phone, no time read; the iOS
runtimes on the runner both have WebTransport, so Safari before 26.4 is seen only as Linux WebKit, which has no WebGL2
there; Android Chrome is the system image's 133 and its trust is by the SPKI flag (the page's own leaf: the WebSocket, as
`release-on-an-android-emulator.md` found; the server's hash-pinned certificate: WebTransport); a finger's drag is not
driven; the drop is pf on loopback (macOS, iOS) or the emulator's Wi-Fi and data turned off (Android), not a radio's loss.

## Verdict, with its scope

On these engines and fixtures the candidate shows every step a reader takes as `f893d7743` does or better: no new fault,
so no fix row. Not covered: a real iPhone, Safari before 26.4 with a GPU, a phone on a mobile network.

For the owner, in plain words: the new version behaves the same as the deployed one, or better, in Chrome, Firefox and
Safari on a Mac, in Safari on two simulated iPhones and in Chrome on a simulated Android phone. Pictures are exact,
the notice for other browsers shows where it should, and the visit report is only sent after the reader says yes. One
known risk shows up at this very update: someone who used the old version recently may get a broken page for a while,
because their browser keeps old code; the cure is a one-line cache setting you decided against on 12-18.
