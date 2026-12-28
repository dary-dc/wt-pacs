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

## Results

*Pending.*
