# 2026-12-18: fixes from the first deploy

Opened 2026-12-18 by the deploy session, at the owner's word. The standing rules of
[`queue-2026-11-30.md`](queue-2026-11-30.md), its amendments and the worker's procedure it cites
([`queue-2026-11-24.md`](queue-2026-11-24.md)) hold here unchanged, the review fix loop included.

Closes 2026-12-23 23:59 UTC. Nothing here holds the lab host, and no row deploys or reaches a deployed host.

**How these rows land**: as [`queue-release-fixes-2026-12-18.md`](queue-release-fixes-2026-12-18.md) §How these rows land.
Both files merge into `claude/release-v0`, one merge at a time: a review that finds the tip moved merges the new tip into the
branch first and reruns what the overlap touches. Nothing here touches `main`: the owner says the word.

## Rows

| row | not before | needs | output | latest |
| --- | --- | --- | --- | --- |
| DROPPED-PORT-REVIEW | 12-18 13:00 | ON-DEMAND-LIMITS-REVIEW done | a merging review of `claude/deploy-dropped-port`, as above; findings in its status file | 12-19 20:00 |
| DEPLOY-OWN-SCRIPT | 12-18 13:00 | DROPPED-PORT-REVIEW done | `claude/deploy-own-script`: `deploy/deploy.sh` judges a commit by that commit's own checks, and the README's clone is lighter; its status file; draft PR | 12-20 12:00 |
| DEPLOY-OWN-SCRIPT-REVIEW | 12-18 13:00 | DEPLOY-OWN-SCRIPT done | a merging review, as above | 12-20 20:00 |
| REPORTS-BY-CHOICE | 12-18 13:00 | USAGE-ON-LIST-REVIEW done | `claude/reports-by-choice`: a user who turns telemetry on has their report kept, and a host that keeps none shows no telemetry option; its status file; draft PR | 12-20 12:00 |
| REPORTS-BY-CHOICE-REVIEW | 12-18 13:00 | REPORTS-BY-CHOICE done | a merging review, as above | 12-20 20:00 |

## Briefs

Each opens with its plan: what is decided, the options, what rules each out, how it is checked. Every result names its
fixtures and their limits.

### DROPPED-PORT-REVIEW

`claude/deploy-dropped-port` has no PR: open the draft into `claude/release-v0` first. *The defect:* `deploy/deploy.sh`'s check
that the page has no plain-HTTP copy on 8765 took curl's 7, 52 and 56, and not 28, the timeout a provider's network rules give
by dropping the port, so a good deploy there was judged failed and would be rolled back. The branch takes 28 too.
*Read for:* whether 28 can hide a plain-HTTP page that is served; whether the test fails with 28 taken out and with any code
accepted; whether the README's way to run a commit's own script works from a clone at an older commit. *Known conflicts* with
`claude/on-demand-limits` (a test merge, 12-18): the session limits in `docs/transport/design.md` (keep the release's text) and
`docs/lines/release.md` (keep both sides); neither is a blocker.

### DEPLOY-OWN-SCRIPT

*The defect:* the `deploy.sh` that runs is the host's clone's, from the deploy before, so a commit that corrects a check is
judged by the uncorrected one and rolled back; today the README asks the operator to fetch the new script by hand.
*Wanted:* `deploy/deploy.sh <commit>` does it itself, and that README paragraph goes. *Options:* (a) once `on_branch` has
accepted the commit, hand over to `git show <commit>:deploy/deploy.sh`; (b) the same only for a commit that is not an ancestor
of the clone's, since a deploy back to an older commit would otherwise bring the older, wrong check back; (c) leave the README's
command. *Predicted:* (b), as (a) breaks exactly the roll back to the release before the 8765 fix. *Rules out:* running any
script from a commit before `on_branch` has accepted it; a hand-over that can repeat itself; a roll back that loses `:previous`
or the clone's commit before. `deploy/agent.py` already runs the requested commit's script: say what it does under the choice,
for an older commit too, and keep one rule for both.
*Also:* the README's `git clone` fetches the whole history's files. Time and size it beside `--filter=blob:none`, interleaved,
and check that `deploy.sh`, `host-setup.sh` and the agent run from such a clone, whose missing files are fetched when asked.
Change the README only if it is clearly lighter and nothing breaks. *Check:* `deploy/deploy_test.sh` with a real git clone for
the hand-over (a newer commit, an older one, one on no release branch), each claim mutated; `deploy/agent_test.py`; the gate
with `--brief`. *Limits to state:* not run on a real host.

### REPORTS-BY-CHOICE

*Decided (the owner, 12-18):* a user's yes is the only switch the client's telemetry has. Whoever turns it on has their report
kept, with no second setting to know about. A deployment or a release that does not want reports shows no option for them.
*The defect:* a host keeps reports only with `VISIT_REPORTS=1`, off by default. Without it the viewer hides its question and
its box, but the series list still shows *telemetry: live numbers, sent to this server*: ticked, each report is sent, answered
404 and lost, and the page does not say so.
*What to build:* (1) `deploy/` keeps reports unless `VISIT_REPORTS=0`. (2) The list offers telemetry only where the host keeps
reports, asked as the viewer asks (`offered` in `client/viewer/telemetry.js`), without delaying the list. (3) `?telemetry=1` typed
by hand where none are kept still shows the live panel, and the page does not claim to send. The sending on a hide before the
host's answer stays (`docs/adr/telemetry-in-production.md` §8 says why).
(4) Nothing here removes a report (amended 12-18, before any start: the first text had the log trimmed daily). Users' reports are
to be kept, and where they are copied to is being designed apart from this row: build no trim, no rotation and no copy. The
README's crontab line, which keeps only the newest 10 000 lines, goes; the README says instead that the log grows until the
operator moves it, with the worst case a day it already derives.
*Easy to miss:* `VISIT_REPORTS` set empty; lab runs, where the question appearing after the first picture would change what is
timed or drawn, so each lab host's and check's setting is written out, off where it was off; `server/dev-server.py`, off
without its flag, so its list shows no telemetry; `lab/visit-report/check.mjs` and `deploy/check_equivalence.sh`, which expect off.
*Rules out:* any change to what a report holds (SCROLL-REPORT's row), to the question's words, to the receiver's rate limits or
size, or to the server's own telemetry, which stays each deployment's and build's choice. SCROLL-REPORT edits the same nginx
template and ADR section: whichever lands second takes in the other.
*Check:* in headless Chromium against the web image: the list's box ticked, a series opened, the tab hidden, and the visit's id
read back from `visits.log`; the same through the viewer's *Send*; with `VISIT_REPORTS=0` no telemetry option on the list or in
the viewer and no line kept; the lines kept survive the web container made anew. Each test mutated.
`deploy/README.md`, the ADR's §7 and §8, `docs/defaults.md`, `client/README.md` and the line docs in step. The gate with `--brief`.
