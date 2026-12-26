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

## Results

(none yet)
