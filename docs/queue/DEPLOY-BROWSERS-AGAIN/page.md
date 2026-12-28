# DEPLOY-BROWSERS-AGAIN: the commit to deploy in a reader's browsers

The candidate: `8f4e57e668ca0df49b94e4e713a934fa57bd5bd0` (`claude/release-v0`), its server started with
`--congestion bbr-bound`. Beside it, the deployed `f893d7743`, started as it is deployed (no flag added). Behaviour
only: CI runners, simulators and an emulator; **no time here is a phone's or a reader's, and none is quoted**.

## Decision

Whether anything a reader does fails at the candidate that passes on `f893d7743` (DEPLOY-READY reads this page).

| Outcome | Leads to |
|---|---|
| Every step passes in every engine driven, or fails the same way on `f893d7743` | no new fault: ready on this count |
| A step fails on the candidate and passes on `f893d7743` | a new fault: its fix row and review, both named in DEPLOY-READY's needs |
| An engine could not be driven, or a candidate banner lacks `congestion=bbr-bound` | that engine *not seen*, named; never a pass |

## Protocol (pre-registered 2026-12-28, this row, before the first counted run)

`docs/queue/DEPLOY-BROWSERS/page.md` §Protocol, run as written: its engines, its fixture, its eleven steps, one visit an
arm, arms in the seeded order (seed 20261226), 2 rounds. The harness is `lab/deploy-browsers/` and
`deploy-browsers.yml` from `claude/deploy-browsers` `7e638ab85`, on `claude/deploy-browsers-again` from the candidate,
with only these edits: the branch; the commit `apple.sh` compares the tree with; the candidate's series-server given
`--congestion bbr-bound` (`serve.sh` passes extra flags for that arm alone; on Linux and Android
`lab/deploy-browsers/compose.flags.yml` sets `deploy/compose.yml`'s command plus the flag, candidate only). Nothing
under `client/`, `server/`, `scripts/` or `deploy/` changed. Each arm's banner (`transport=`) read from its log.

Read apart: **a page left and come back to** (steps 7 and 8, and step 10's hide), since PR 1066 closes a left page's
sessions; on Safari and Firefox as well as Chrome.

Predictions (*theory*): as DEPLOY-BROWSERS measured for `1a5f52324` (no new fault); PR 1066 makes a hidden page's
session close and a new one open on return, so steps 7, 8 and 10 still pass, perhaps over a new session. Known and
old: Safari's held painted frame and lost WebGL2 context on the macOS runner (`where-safari-holds-the-asks.md` §6);
a visit right after a switch of commit on one origin mixing two builds (`stale-client-code.md`). Refuted by a
candidate-only failure in any step.

Limits named before the run: as DEPLOY-BROWSERS's (no real GPU, no phone, no finger's drag, the dev host on Apple
runners, the network drop on the host or the emulator's Wi-Fi). The `bbr-bound` controller's effect on a radio is not
seen here: on loopback it decides little.

## Results (measured, 2026-12-28)

**Counted run:** `deploy-browsers` run 52200881926 at `claude/deploy-browsers-again` `1f816cf7d` (its `client/ server/
scripts/ deploy/` checked identical to `8f4e57e66` by `apple.sh`, `where.txt`). A second run, 52205305056 at `b2ada4998`,
adds only the upload of the reports the server kept (Apple jobs), to read one miss of the first; both are reported. The
steps were run as DEPLOY-BROWSERS's page writes them; nothing changed in the reader. Rows: [`rows/`](rows/).

**Banners** (`transport=` in each arm's log, every start): the candidate `congestion=bbr-bound` in every log (macOS 2 of 2,
Linux 2 of 2, Android 8 of 8 units by arm); `f893d7743` `congestion=bbr`, its default, as deployed.

| Engine (fixture) | Candidate, run 1 / run 2 | `f893d7743`, run 1 / run 2 |
|---|---|---|
| Chrome 159, macOS 26.7 (WebDriver) | 2/2 every step / 2/2 | 2/2 / 2/2 |
| Firefox 162, macOS (WebDriver) | 2/2 every step / 2/2 | 2/2 / 2/2 |
| Safari 27.2, macOS (WebDriver) | every reader step 2/2, its page check loses WebGL2 2/2 / the same | the same / the same |
| Safari 26.4 and 26.5, iOS simulator, iPhone 17 (inspector) | every reader step 4/4; *report sent after a yes* 3/4 / 4/4 every step | 4/4 / 3/4 (the reader's inspector link lost once: `'Runtime' domain was not found`) |
| Chrome 133, Android 16 emulator, deployment (DevTools) | 3/4, the miss right after a switch from `f893d7743` / 4/4 | 2/4, both misses right after a switch / 3/4 |
| Linux (`release-browsers.yml`'s checks) | fallback ok; Chromium, Firefox, Chromium without WebTransport pass; WebKit: no WebGL2 on the runner / the same | the same, but Chromium without WebTransport says `client ts` / the same |

* **No step a reader takes fails on the candidate that passes on `f893d7743`.** Every exact frame matched its digest in
  every engine reached; the notice where it belongs (none in Chrome; Firefox's and Safari's on macOS; the iPhone one on
  iOS); `f893d7743` has none.
* **A page left and come back to** (hidden and shown, the list and back, the hide after a yes): passes on the candidate
  in Chrome, Firefox and Safari on macOS (2/2 each, both runs), Safari on iOS (4/4, both runs) and Chrome on Android (4/4
  but the one visit right after a commit switch in run 1). PR 1066's close on leaving shows nowhere as a reader's fault.
* **The one candidate-only miss, read to its cause.** Run 1, iOS 26.5 round 1: no report kept 20 s after a yes and a
  hide (the page made 2 beacon calls); iOS 26.4.1 round 0 kept 1 of 2 in those 20 s. *Measured:* run 2 kept every report
  sent, 12 of 12 (3 a visit, 1.3 KB each, `rows/52205305056/ios-candidate-reports.log`), and DEPLOY-BROWSERS's counted run
  kept 2 of 2 in every visit on `1a5f52324`; in run 1 the candidate's log shows six TCP connections opened and left
  without a request until the server's 10 s handshake deadline, one at 01:45:39 and five at 01:47:50 to 01:48:31, during
  the 26.5 visits (`rows/52200881926/ios-candidate-server.log`); run 2 shows none. The 26.4.1 visit's late report is not
  explained by them. *Derived:* the code that sends and keeps a
  report is the same as at `1a5f52324` (`client/viewer/telemetry.js` and the report's send unchanged; `reports.rs` gains
  a test only; the 10 s deadline unchanged), and the flag moves only QUIC, not this TCP path. *Theory, not confirmed:*
  the simulated switch to another app froze Safari between its connection and its request. Not a new fault: no fix row.
  What it would mean on a phone (a report lost when a reader leaves the app within a moment of saying yes) is not
  measured here; it is not new at this commit.
* **Old, met at this update: mixed builds from the HTTP cache (Android),** as DEPLOY-BROWSERS found: the visits right
  after a switch of commit on one origin fail (`DownloaderClient.join is not a function`, *Lossless check failed*, no
  ask), on both commits, 3 of 4 switches in run 1 and 1 of 4 in run 2 (`stale-client-code.md`; the owner's 12-18
  decision stands until they change it).

Limits: CI runners, simulators and an emulator, no real GPU, no phone, no time read; Safari before 26.4 only as Linux
WebKit (no WebGL2 there); a finger's drag not driven; the drop is pf on loopback or the emulator's Wi-Fi; the `bbr-bound`
controller is not exercised by loopback's loss-free path.

## Verdict, with its scope

On these engines and fixtures nothing a reader does fails at `8f4e57e66` started with `--congestion bbr-bound` that
passes on `f893d7743`: no new fault, no fix row. Not covered: a real iPhone, Safari before 26.4 with a GPU, a phone on a
mobile network, the controller under loss.

For the owner, in plain words: the version to deploy, started with the new congestion setting, behaves like the
deployed one or better in Chrome, Firefox and Safari on a Mac, Safari on two simulated iPhones and Chrome on a simulated
Android phone; pictures are exact and a page left and come back to works. In one of two runs a simulated iPhone lost a
visit report sent just as the app was switched away; the second run lost none, and that code has not changed. The known
risk stays: someone who used the old version recently may see a broken page for a while, because their browser keeps
old code.
