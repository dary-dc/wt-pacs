# 2026-12-16: the V0 release's remaining rows

Opened 2026-12-16 03:15 UTC by the local coordinating session, at the owner's word ("let's queue the pending things for
the night ... we want to have them done by tomorrow morning"). The owner's decisions behind every row are
[`lines/coordination.md`](lines/coordination.md) §Resume 2026-12-15; the standing rules of
[`queue-2026-11-30.md`](queue-2026-11-30.md), its amendments and the worker's procedure it cites hold here unchanged,
the review fix loop (amendment 17) included.

Closes 2026-12-21 23:59 UTC. Only LAB-HOST-V0-CHECK holds the lab host (as [`queue-2026-12-09.md`](queue-2026-12-09.md)
§The host is one at a time).

**How these rows land.** Builds run side by side, each on its own branch from `claude/release-v0`'s tip at its start. Merges
into `claude/release-v0` go one at a time: each review merges, `--no-ff`, never forced, only with no blocker, and only
after the review before it in the table is done, so no two sessions merge into the branch at once. A review merges at the
release branch's tip as it then stands: a conflict in a `docs/lines/` file is resolved by keeping both sides in that
file's current order; a conflict in code is a blocker. CI runs the full gate on every push to `claude/release-v0`; the
review reads that run and a red one is a blocker for the fix loop. Nothing here touches `main`, PR 509's merge, or the
demo host.

## Rows

| row | not before | needs | output | latest |
| --- | --- | --- | --- | --- |
| SHELVE-REVIEW | 12-16 03:00 | — | blind review of PR 536 (`claude/element-shelve`); with no blocker, merged into `claude/release-v0`; findings in its status file | 12-16 10:00 |
| PRESET-DOCS-GATHER | 12-16 03:00 | — | `claude/preset-docs-gather` from the tip: `claude/view-dk-design` and `claude/read-ahead-o1` merged `--no-ff`; its status file; draft PR into `claude/release-v0` | 12-16 08:00 |
| PRESET-DOCS-GATHER-REVIEW | 12-16 03:00 | PRESET-DOCS-GATHER done, SHELVE-REVIEW done | the same as a merging review above | 12-16 11:00 |
| TELEMETRY-V0-3 | 12-16 03:00 | — | `claude/telemetry-v0-3` from the tip: `claude/telemetry-one-step-v0-2` merged in; its status file; draft PR into `claude/release-v0` | 12-16 09:00 |
| TELEMETRY-V0-3-REVIEW | 12-16 03:00 | TELEMETRY-V0-3 done, PRESET-DOCS-GATHER-REVIEW done | the same | 12-16 12:00 |
| SERVER-LIMITS | 12-16 03:00 | — | `claude/server-limits` from the tip: admission at a quarter, a CPU limit on the server containers; its status file; draft PR into `claude/release-v0` | 12-16 08:00 |
| SERVER-LIMITS-REVIEW | 12-16 03:00 | SERVER-LIMITS done, TELEMETRY-V0-3-REVIEW done | the same | 12-16 13:00 |
| SERVER-LIMITS-FIX | 12-16 13:00 | — | on `claude/server-limits-fix` from `claude/release-v0`'s tip: the release's red full-screen check found and closed; its status file; draft PR into `claude/release-v0` | 12-16 20:00 |
| SERVER-LIMITS-FIX-REVIEW | 12-16 13:00 | SERVER-LIMITS-FIX done | blind (a session that wrote none of SERVER-LIMITS, its review or the fix): the cause shown, the check green, nothing else changed; with no blocker, merged into `claude/release-v0` `--no-ff` and the push's CI read green | 12-17 02:00 |
| ARM-IMAGE | 12-16 14:15 | — | `claude/arm-image` from `claude/release-v0`'s tip: `image.yml` pushes `linux/arm64` beside `linux/amd64` under the same tags; its status file; draft PR into `claude/release-v0` | 12-16 17:00 |
| ARM-IMAGE-REVIEW | 12-16 14:15 | ARM-IMAGE done | the same as a merging review, out of the table's order (below); done once the push's image run is read green with both platforms | 12-16 18:30 |
| DEPLOY-CMD | 12-16 15:15 | — | `claude/deploy-cmd` from `claude/release-v0`'s tip: `deploy/deploy.sh <commit>` (pull CI's images, start, check from outside, roll back on a failure) and `deploy/host-setup.sh` (once a host); `lab/host/deploy.sh` over it; its status file; draft PR into `claude/release-v0` | 12-16 17:00 |
| DEPLOY-CMD-REVIEW | 12-16 15:15 | DEPLOY-CMD done | the same as a merging review, out of the table's order as ARM-IMAGE-REVIEW is (the day's deploy) | 12-16 18:00 |
| DEPLOY-CMD-FIX | 12-16 16:30 | DEPLOY-CMD-REVIEW done | `claude/deploy-cmd-fix` from `claude/release-v0`'s tip: `image.yml`'s `manifest` needs `server-tests-arm64` (DEPLOY-CMD's item 5); its status file; draft PR into `claude/release-v0` | 12-16 20:00 |
| DEPLOY-CMD-FIX-REVIEW | 12-16 16:30 | DEPLOY-CMD-FIX done | the same as a merging review, out of the table's order as DEPLOY-CMD-REVIEW is | 12-16 22:00 |
| DEPLOY-AGENT | 12-17 03:00 | DEPLOY-CMD-REVIEW done | `claude/deploy-agent` from `claude/release-v0`'s tip: a pull agent that runs `deploy/deploy.sh` for a commit a session asks for; its status file; draft PR into `claude/release-v0` | 12-17 14:00 |
| DEPLOY-AGENT-REVIEW | 12-17 03:00 | DEPLOY-AGENT done | the same as a merging review | 12-17 20:00 |
| DEPLOY-AGENT-FIX | 12-17 04:45 | DEPLOY-AGENT-REVIEW done | `claude/deploy-agent-fix` from `claude/release-v0`'s tip: the release's gate green again at `check_links.py` (DEPLOY-AGENT-REVIEW's blocker); its status file; draft PR into `claude/release-v0` | 12-17 14:00 |
| DEPLOY-AGENT-FIX-REVIEW | 12-17 04:45 | DEPLOY-AGENT-FIX done | the same as a merging review, out of the table's order; done only once the push's CI on `claude/release-v0` is read green | 12-17 20:00 |
| IDLE-WORKER-FIX | 12-16 03:00 | — | `claude/idle-worker-fix` from the tip: a failed dial ends its downloader worker; its status file; draft PR into `claude/release-v0` | 12-16 08:00 |
| IDLE-WORKER-FIX-REVIEW | 12-16 03:00 | IDLE-WORKER-FIX done, SERVER-LIMITS-FIX-REVIEW done | the same | 12-16 14:00 |
| DEMO-LICENCES | 12-16 03:00 | — | `claude/demo-licences` from the tip: licence and credit per demo series; its status file; draft PR into `claude/release-v0` | 12-16 09:00 |
| DEMO-LICENCES-FIX | 12-16 14:45 | DEMO-LICENCES done | on `claude/demo-licences`: the credit reachable from a deploy of `claude/release-v0` and shown on the viewer page; its status file; PR 542 updated, not merged | 12-16 16:30 |
| DEMO-LICENCES-REVIEW | 12-16 03:00 | DEMO-LICENCES-FIX done | the same, out of the table's order as ARM-IMAGE-REVIEW is (the day's deploy) | 12-16 18:00 |
| DEMO-LICENCES-FIX-2 | 12-16 15:15 | DEMO-LICENCES-REVIEW done | on `claude/demo-licences`: `claude/release-v0`'s tip merged in, B1 and m1 closed; its status file; PR 542 updated, not merged | 12-16 17:00 |
| DEMO-LICENCES-FIX-2-REVIEW | 12-16 15:15 | DEMO-LICENCES-FIX-2 done | the same, out of the table's order as ARM-IMAGE-REVIEW is (the day's deploy) | 12-16 18:30 |
| PRESET-NAMES | 12-16 03:00 | PRESET-DOCS-GATHER-REVIEW done | `claude/preset-names` from the tip: the four presets' new names everywhere; its status file; draft PR into `claude/release-v0` | 12-16 12:00 |
| PRESET-NAMES-REVIEW | 12-16 03:00 | PRESET-NAMES done, IDLE-WORKER-FIX-REVIEW done | the same | 12-16 16:00 |
| USAGE-MERGES | 12-16 13:00 | PRESET-NAMES-REVIEW done, GATE-NO-DAEMON-REVIEW done, LINE-DOCS-RELEASE-FIX-REVIEW done, CLIENT-TRIM-REVIEW done | into `claude/release-v0`, one at a time, `--no-ff`: GATE-NO-DAEMON's gate PR, PR 539, CLIENT-TRIM's PR, PR 540, each's push CI read green; its status file | 12-17 08:00 |
| LINE-DOCS-RELEASE-FIX-2 | 12-16 17:00 | — | `claude/line-docs-release` brought to `claude/release-v0`'s tip, PR 539 updated; its status file; not merged | 12-17 06:00 |
| LINE-DOCS-RELEASE-FIX-2-REVIEW | 12-16 17:00 | LINE-DOCS-RELEASE-FIX-2 done | blind review of the update; findings in its status file; not merged | 12-17 08:00 |
| USAGE-MERGES-2 | 12-16 17:00 | LINE-DOCS-RELEASE-FIX-2-REVIEW done | USAGE-MERGES' brief from PR 539 on: PR 539, CLIENT-TRIM's PR 550, PR 540, each's push CI read green; its status file | 12-17 10:00 |
| CLIENT-TRIM-FIX | 12-16 18:00 | — | `claude/client-trim-fix` from `claude/release-v0`'s tip: `docs/lines/client.md` at most 12 288 bytes with the PRESET-NAMES entry folded in CLIENT-TRIM's manner, mapped; draft PR into `claude/release-v0`; its status file; not merged | 12-17 06:00 |
| CLIENT-TRIM-FIX-REVIEW | 12-16 18:00 | CLIENT-TRIM-FIX done | blind review; a merging review: into `claude/release-v0` `--no-ff`, push CI read green | 12-17 08:00 |
| USAGE-MERGES-3 | 12-16 18:00 | CLIENT-TRIM-FIX-REVIEW done | USAGE-MERGES' brief for PR 540 alone, its push CI read green; its status file | 12-17 10:00 |
| MAIN-MERGE | 12-16 14:00 | — | `claude/main-merge` from `claude/release-v0`'s tip: `origin/main` merged in, PR 509's red link check closed; its status file; draft PR into `claude/release-v0` | 12-16 22:00 |
| MAIN-MERGE-REVIEW | 12-16 14:00 | MAIN-MERGE done, USAGE-MERGES-3 done | the same as a merging review; done once the push's CI and PR 509's merge preview are read green | 12-17 10:00 |
| MAIN-MERGE-FIX | 12-16 19:50 | — | `claude/main-merge-fix` from `claude/release-v0`'s tip: the push CI's gate runs the start guard's test instead of skipping it; draft PR into `claude/release-v0`; its status file; not merged | 12-17 06:00 |
| MAIN-MERGE-FIX-REVIEW | 12-16 19:50 | MAIN-MERGE-FIX done | blind review; a merging review: into `claude/release-v0` `--no-ff`; done once the push's CI and PR 509's merge preview are read green | 12-17 10:00 |
| MAIN-MERGE-FIX-2 | 12-16 20:30 | — | `claude/main-merge-fix-2` from `claude/release-v0`'s tip: `docs/lines/release.md` back under 12 288 bytes; draft PR into `claude/release-v0`; its status file; not merged | 12-17 06:00 |
| MAIN-MERGE-FIX-2-REVIEW | 12-16 20:30 | MAIN-MERGE-FIX-2 done | blind review; a merging review: into `claude/release-v0` `--no-ff`; done once the push's CI and PR 509's merge preview are read green | 12-17 10:00 |
| DOCS-PASS | 12-16 03:00 | MAIN-MERGE-FIX-2-REVIEW done | `claude/docs-pass` from the tip: known limits, the warm list's cellular cost, the demo by link; its status file; draft PR into `claude/release-v0` | 12-16 18:00 |
| DOCS-PASS-REVIEW | 12-16 03:00 | DOCS-PASS done | the same | 12-16 20:00 |
| RELEASE-SUMMARY | 12-16 03:00 | DOCS-PASS-REVIEW done | `claude/release-summary` from the tip: `docs/lines/release.md` §V0 and PR 509's body true of the tip; its status file; draft PR into `claude/release-v0` | 12-16 22:00 |
| RELEASE-SUMMARY-REVIEW | 12-16 03:00 | RELEASE-SUMMARY done | the same; with no blocker it also writes PR 509's body | 12-17 02:00 |
| LAB-HOST-V0-CHECK | 12-16 03:00 | MAIN-MERGE-FIX-2-REVIEW done | the tip after the last code merge deployed on the lab host and checked from outside; its status file; nothing merged | 12-17 08:00 |

"The same" for a review: blind, by a session that wrote none of what it reads; findings in its status file; fixes only
through the fix loop; with no blocker and its predecessor in the table done, merged as above.

## Briefs

Each opens with its plan: what is decided, the options, what rules each out, how it is checked. Every result names its
fixtures and their limits.

### SHELVE-REVIEW

*Decided by the owner:* the video element leaves the release; the release ships the four data usage presets. PR 536's
body says what the three commits do. *Check:* the reverts are exact (the two merges' diffs undone, nothing else in code);
nothing in `client/`, `deploy/`, `scripts/`, `server/`, `lab/`, `ingest/` still names the element or `view-element`; the
dev and prod images (IMAGES-DEV-PROD-BUILD) and `client/view/presets.js` unchanged; `us-element-play.md`'s state line and
its links into `ee46397bf` resolve; `image.yml`'s dev build no longer asks for `view-element`. The branch is 7 behind the
tip: merge it at the tip as the rules above say. After the merge, CI's gate and image runs on `claude/release-v0` green.

### PRESET-DOCS-GATHER

*Decided:* both branches are reviewed (VIEW-DK-DESIGN-FIX-REVIEW 12-10, READ-AHEAD-O1-REVIEW 12-11): `ask-model.md`
sections 13 and 14 (the code cites 14; the release's copy ends at 12) and READ-AHEAD-O1's evidence that the default
stays. *Options:* merge each as it is; nothing is rewritten. *Rules out:* any change past conflict resolution.
`docs/lines/client.md` has been reordered since (LINE-DOCS-CLIENT, PR 530): their entries go into its current order.
*Check:* the code's citations of `ask-model.md` resolve; the link check and the comment budget; gate `--brief`.

### TELEMETRY-V0-3

*Decided:* `claude/telemetry-one-step-v0-2` was rebuilt on the release and reviewed with no blocker
(TELEMETRY-ONE-STEP-REBASE-REVIEW); it is 303 commits behind now. Merge it into a branch from the tip (no rebase of the
pushed branch, never forced), keeping every release change where both touched the same lines, as
TELEMETRY-ONE-STEP-REBASE's status file records its choices. *Rules out:* the owner's open M2 (does a kept *Don't send*
win over `?telemetry=1`): left as built, named in the status file. *Check:* the telemetry check 48 of 48, `mut.sh` and
`mut-page.sh` all killed, the client's unit tests; gate `--brief`. Any page on the release still calling the telemetry
message by its old name is renamed in the same branch (the review's note on the API page).

### SERVER-LIMITS

*Decided by the owner:* admission at a quarter: `MAX_SESSIONS` 1024 → 256 and `MAX_SESSIONS_PER_ADDRESS` 64 → 16
(`server/src/transport/admission.rs`); a CPU limit on the server containers in `deploy/compose.yml`, which has none
today. *Options for the limit:* compose `cpus:` on each server service from one deploy variable (`SERVER_CPUS`, default
2, stated in `deploy/README.md` and `docs/defaults.md` as a guess, not measured, set per host by its deploy); read how
the server sizes its threads and endpoints to the cores it sees, and if a quota below the core count makes it run more
threads than it may use, say so in the status file with the one-line change that matches them, not built. *Rules out:*
any other admission change. *Check:* the admission tests read the new numbers (each mutated); `docs/transport/evidence/admission.md`
and `docs/defaults.md` corrected in place; `docker compose config` shows the limit; gate `--brief`.

### SERVER-LIMITS-FIX (appended by the coordinator, 12-16 13:00: CI red on `claude/release-v0`)

*Found:* SERVER-LIMITS-REVIEW's merge `6e07bbd00` was fast-forwarded into `claude/release-v0` by the coordinator at 12:25
UTC; the push's gate is red twice on the same step (runs 49796100320 and its rerun): `client/viewer/run_check.sh`, the
`--phones` part, `fullScreen` at `client/viewer/check.mjs:412` times out waiting for the fill, after the six opens before
it passed. The tip before, `a20cafc55`, was green on that step. *Suspected, not shown:* the per-address bound, 64 → 16
(and Retry from 8): every page of the check dials from one address, and sessions of closed pages may still be counted.
*Plan first:* show the cause (a server log or a count of sessions per address at each open; the check against
`a20cafc55` and against the tip with only the bound back at 64). Then the options: (a) the server releases a closed
page's session sooner, if it holds them; (b) the check's server is started with its own per-address bound, if only the
check exceeds it. *Rules out:* changing the owner's numbers (256, 16) for the product; any other change. If the cause is
the product (a reader opening pages one after another is refused), write it in the status file as an owner decision
and stop there, nothing merged. *Check:* the viewer check with `--phones` green (in CI on the PR, or locally with its
browser); a test or check that fails before the fix, mutated; gate `--brief`. **Review:** SERVER-LIMITS-FIX-REVIEW.

### SERVER-LIMITS-FIX-REVIEW (appended by the coordinator, 12-16 13:00)

The same as a merging review: blind; the cause as SERVER-LIMITS-FIX shows it, its check failing without the fix,
nothing else changed; merges as above; done only once the push's CI on `claude/release-v0` is read green.

### ARM-IMAGE (appended by the coordinator, 12-16 14:15, the owner's yes: the demo host is ARM64)

*Found:* `.github/workflows/image.yml` builds on `ubuntu-24.04` with no platform named, so the `wt-pacs-server` and
`wt-pacs-web` images on ghcr.io are `linux/amd64` only; the demo goes to an ARM64 host today, from `claude/release-v0`.
*Plan first:* the options: (a) a second job on GitHub's hosted ARM64 runner (`ubuntu-24.04-arm`; quote GitHub's own
page on its availability for public repositories), each job pushing a per-platform tag, then one manifest per tag
(`docker buildx imagetools create`) under the names `deploy.sh` pulls today (`<commit>`, `<commit>-dev`, `<commit>-stats`);
(b) one buildx job with QEMU for both platforms. Rules out (b) if the Rust and WASM builds under emulation exceed the
job's timeout. The amd64 tags must stay what they are for the lab host. `deploy/README.md` §ARM64 (`:97`) corrected
in place from *derived* to what is shown. *Check:* the workflow run to its end on the branch (`workflow_dispatch` on
`claude/arm-image`; if the session cannot dispatch, say so in the status file and the coordinator dispatches it);
`docker manifest inspect` (or `imagetools inspect`) shows both platforms for each pushed tag; the image's own
lab-module check passes on both; on the ARM64 runner the server's tests (`cargo test`) run if they fit the job's
time, else the built server starts and answers one series' frame exactly; a failure there is a blocker, never skipped. *Rules out:* any change to the images' content. **Review:** ARM-IMAGE-REVIEW.

### ARM-IMAGE-REVIEW (appended by the coordinator, 12-16 14:15)

The same as a merging review, with one exception to this file's order, for the day's deploy: it merges when done,
without waiting for the row before it in the table; if the push to `claude/release-v0` is rejected because another
review merged first, merge again at the new tip and push again (never force). Done once the push's `image` run is read
green and both platforms are inspected under the commit's tags.

### DEPLOY-CMD (appended by the coordinator, 12-16 15:15, the owner's yes: one command a deploy)

*Found:* `deploy/README.md` §From an empty host to the internet builds both images on the host and leaves the checks
(§The checks from outside) and the rollback to a reader; `lab/host/deploy.sh` pulls the image workflow's images by
commit but carries the lab's modes and variables (`LAB_NAME`, `LAB_SRC`, `stats`, `pair`) and neither checks nor rolls
back. The client's static files are inside the web image. *Decided:* (1) `deploy/deploy.sh <commit>`, run on the host
from its clone: refuse a commit that is not 40 hex or not contained in `origin/claude/release-v0` or `origin/main`; pull
`ghcr.io/dary-dc/wt-pacs-server` and `wt-pacs-web` at that commit (multi-platform after ARM-IMAGE; the host's own
platform is pulled), keep the running ones as `:previous`, check out the deploy files at the commit, `compose up -d --wait
--no-build` with `deploy/.env`, then the outside checks of the README's table that need no browser (page, no plain-HTTP
copy, list, a series' transport, the WebSocket) against `DOMAIN` from `deploy/.env`; on any failure restore `:previous`,
start it, re-run the checks and exit non-zero naming the failed check. One line a step on stdout, no address or name
printed beyond what `deploy/.env` holds. (2) `deploy/host-setup.sh`, once a host, idempotent, as root: docker and
compose present, the series and certificate folders, the host firewall's rules for TCP 443, UDP and TCP 4433 (and 80 for
the certificate's challenge) saved across reboots, whichever of ufw or iptables the host uses (§Why each step), the
renewal hook, a `deploy/.env` written from its arguments; the provider's own network rules and the name stay a reader's
steps, listed in the README. (3) `lab/host/deploy.sh` keeps its interface and calls (1) for the shared part, or says why
not. (4) The README's first section becomes: setup once (2), series once, then (1); building on the host kept as the
fallback for a commit CI has not built. (5) ARM-IMAGE-REVIEW's m1: `image.yml`'s `manifest` job needs
`server-tests-arm64`, so a red ARM64 test publishes no joined tag. *Rules out:* the remote trigger (DEPLOY-AGENT,
tomorrow); any other change to the images or the server. *Check:* shell tests in the style of `deploy/renew_test.sh` with docker and curl stubbed (the
refusals, the rollback on a failed check, the `:previous` kept), each mutated; `shellcheck` if present; the lab host's
deploy unchanged in behaviour (its test or a dry run); gate `--brief` (a step the container cannot run named, never worked
around). Not run on a real host here: the first real run is the day's deploy, by a local session. **Review:**
DEPLOY-CMD-REVIEW.

### DEPLOY-CMD-REVIEW (appended by the coordinator, 12-16 15:15)

The same as a merging review, merging when done without waiting for the row before it in the table; a rejected push is
merged again at the new tip (never forced).

### DEPLOY-CMD-FIX (appended by DEPLOY-CMD-REVIEW, 12-16 16:30, its fix loop)

*Found:* DEPLOY-CMD's brief, item 5 (ARM-IMAGE-REVIEW's m1), is not in PR 556: on `claude/release-v0`,
`.github/workflows/image.yml`'s `manifest` job has `needs: image` only, so a red `server-tests-arm64` still publishes
the joined `<commit>` tags that `deploy/deploy.sh` pulls. *Decided:* `needs: [image, server-tests-arm64]`, nothing else.
*Rules out:* any other change to the workflow or the images. *Check:* the workflow parses (`actionlint` if present, else
a YAML load); the branch's `image` run shows `manifest` waiting on both jobs; gate `--brief` (a step the container cannot
run named). **Review:** DEPLOY-CMD-FIX-REVIEW.

### DEPLOY-CMD-FIX-REVIEW (appended by DEPLOY-CMD-REVIEW, 12-16 16:30)

The same as a merging review, merging when done without waiting for the row before it in the table; a rejected push is
merged again at the new tip (never forced). Done once the merge's `image` run is read green with `manifest` after both.

### DEPLOY-AGENT (appended by the coordinator, 12-16 15:15, the owner's yes; for 12-17)

*Decided:* a session deploys a commit to a deploy host without the host's address or a key: it pushes a request (the
commit and nothing else) to a branch the host watches; the host runs `deploy/deploy.sh <commit>` and pushes back the
result, scrubbed as `docs/design/lab-host.md` §3 scrubs the lab's (no address, name, provider, key). *Plan first:* reuse
the lab host's pull runner (`lab/host/runner.py`, §2 and §4 of that page) narrowed to this one action, or a smaller
program of its own; the trust it gives must be narrower than the lab's: only `deploy/deploy.sh` at the requested commit,
only a commit contained in `claude/release-v0` or `main`, only images the image workflow built, one at a time, a request
answered once; a pushed request is the only trigger (no deploy on every merge). The branch names, the systemd unit and
its user, how the owner pins the agent's own version. *Check:* its tests (refusals, scrubbing, one at a time), mutated;
gate `--brief`; installed and run on a real host only by a local session, not here. **Review:** DEPLOY-AGENT-REVIEW.

### DEPLOY-AGENT-FIX (appended by DEPLOY-AGENT-REVIEW, 12-17 04:45, its fix loop)

*Found:* PR 563's merge into `claude/release-v0` (`3f843dba7`, line doc `233209408`) turned the push's gate red (runs
49976075261 and the PR 509 preview 49976082933) on one step: `python3 scripts/check_links.py` reports
`PATH deploy/README.md:137: \`deploy/.requested-deploy.sh\``, a backticked path to the file the agent writes and removes,
which no commit tracks. The image run is green (49976075429). *Plan first:* (a) name the file so the link check does not
read it as a tracked path (plain text, or the way `scripts/check_links.py` accepts a file a commit does not hold), simplest
first; (b) nothing else. *Rules out:* changing `check_links.py`, `agent.py` or the file's name. *Check:*
`python3 scripts/check_links.py` passes on the branch (it runs in the container); gate `--brief`; the PR's CI gate green.
**Review:** DEPLOY-AGENT-FIX-REVIEW.

### DEPLOY-AGENT-FIX-REVIEW (appended by DEPLOY-AGENT-REVIEW, 12-17 04:45)

The same as a merging review, merging when done without waiting for the row before it in the table; a rejected push is
merged again at the new tip (never forced). Done only once the push's gate on `claude/release-v0` is read green.

### IDLE-WORKER-FIX

*Decided:* V0-TEST-GAPS-CLIENT-2-REVIEW's m2: a dial whose connect fails keeps its downloader worker. One line in
`client/viewer/viewer.js`'s catch ends it. *Check:* `stale-port`'s second case (on `claude/v0-test-gaps-client-2`,
`stale-port.mjs`) brought over with its "stopped" expectation flipped to true; it fails before the line and passes after;
the client's unit tests; gate `--brief`. *Rules out:* the rest of `claude/v0-test-gaps-client-2`.

### DEMO-LICENCES

*Decided:* the demo series are public NCI Imaging Data Commons series (`docs/studies.md`). Some IDC collections may carry
a non-commercial licence (*not verified*). *Check:* for every series `scripts/demo-series.sh` and the deploy serve, its
collection, licence and required credit read with `idc-index` and quoted from IDC's own record; written in
`docs/studies.md`, and the credit wherever the page or the deploy shows the series if the licence requires it. A series
whose licence does not allow a public demo is named for the owner, not removed. Nothing about a private series.

### DEMO-LICENCES-FIX (appended by the coordinator, 12-16 14:45, the owner's word: the demo shows only series with an attribution licence, credited)

*Found* in DEMO-LICENCES' result: all twelve demo sets are CC BY 4.0 (nine IDC, three Zenodo), none non-commercial; the
list page's one credit line links to `docs/studies.md` on `main`, where it is absent until PR 509 merges, and the viewer
page opened directly (`?series=`) shows no credit. The demo deploys from `claude/release-v0` today. *Decided:* (1) the
credit resolves on a deploy of the release branch: served by the deploy itself (a credits page in the web image) or
linked to a place that exists today; pick the smaller change and say why; (2) the viewer page carries the same one
credit line, so a link straight to a series is credited too. *Rules out:* adding any series; any non-commercial or private
series (those wait for per-series access, after the release). *Check:* the link resolves from a page served by
`deploy/compose.yml`'s web image (or its check), on the list page and on the viewer page; the client's unit and page checks;
gate `--brief` (a step the container cannot run named, never worked around). **Review:** DEMO-LICENCES-REVIEW, which reads
the licences too.

### DEMO-LICENCES-FIX-2 (appended by DEMO-LICENCES-REVIEW, 12-16 15:15, its fix loop)

*Found* by DEMO-LICENCES-REVIEW (`docs/queue/DEMO-LICENCES-REVIEW.md`): B1, PR 542 (`claude/demo-licences` 52e5020a1)
conflicts with `claude/release-v0` 214b2ce3a in `client/viewer/index.html`: the bar's line and the `#ask` text, both changed
there by PR 544 (TELEMETRY-V0-3); a conflict in code is a blocker by this file's rule. m1, `docs/studies.md` §The demo's
series says the licence was read from `collections_index`; in `idc-index` 0.13.7 that table has no licence column, the
series index's `license_short_name` holds it. *Decided:* merge `origin/claude/release-v0`'s tip into `claude/demo-licences`
(no rebase, no force): keep the release's bar and `#ask` text whole, add only the credit link `<a id="credit" ...>` where
52e5020a1 had it; correct m1's sentence. *Rules out:* any other change to the bar. *Check:* the FIX's bar check
(`docs/queue/DEMO-LICENCES-FIX/bar-check.cjs`) again on the merged page, at the seven phone sizes and 1280 x 800 (the
release's bar now carries the telemetry box too); the client's unit tests; gate `--brief` (a step the container cannot
run named, never worked around). **Review:** DEMO-LICENCES-FIX-2-REVIEW, which merges as DEMO-LICENCES-REVIEW would have.

### DEMO-LICENCES-FIX-2-REVIEW (appended by DEMO-LICENCES-REVIEW, 12-16 15:15)

The same as a merging review, with ARM-IMAGE-REVIEW's exception to this file's order. It reads B1 and m1 closed and
nothing else changed against 52e5020a1 but the merge; the licences were re-read by DEMO-LICENCES-REVIEW and need not be
again. With no blocker it merges PR 542 into `claude/release-v0`, `--no-ff`, and reads the push's CI run.

### PRESET-NAMES

*Decided by the owner:* the user-facing names are **on demand**, **nearby** (was window, the default), **wider** (was
read-ahead) and **whole series**, in labels, saved setting values, code identifiers, lab scripts, `docs/glossary.md` and
every doc that names a preset. No aliases: an old saved name falls back to the default, which `presets.test.mjs` already
proves; keep that test and add the old names to it. *Rules out:* the other TERMS-DK renames (the keep part, `heldMs`,
`decodePart`, `wireMs`), the server's disk prefetch, and the retired words where they name history in `docs/`. *Check:*
a search for each old name left only where it names history; the presets' tests and the page check; gate `--brief`.

### USAGE-MERGES (appended by the coordinator, 12-16 13:30, as LINE-DOCS-MERGE; the gate PR added 13:45)

*Decided:* four branches reviewed in `docs/queue-usage-2026-12-16.md` merge into the release here, in this order:
GATE-NO-DAEMON's draft PR (`scripts/gate.sh` skips the decoders' rebuild by name when no docker daemon answers, fails it
under CI; first, so the three gates after it run whole in a cloud container), PR 539 (`claude/line-docs-release`, once LINE-DOCS-RELEASE-FIX-REVIEW has fast-forwarded it), CLIENT-TRIM's draft PR
(`docs/lines/client.md` at most 12 288 bytes), then PR 540 (`claude/line-size-check`; LINE-SIZE-CHECK-REVIEW found no
blocker in the change, only the gate red on the merged tree until the line docs fit). *Check, each in turn:* the head is
the one its review names; merged at the tip as it then stands (a `docs/lines/` conflict keeps both sides in the file's
order; a code conflict is a blocker); `scripts/gate.sh --brief` on the merge, a step the container cannot run named in
the status file, never worked around (no starting dockerd, no hiding tools); pushed; the push's CI read, a red run a
blocker for the fix loop and nothing after it merged. *Rules out:* any edit beyond conflict resolution.

### LINE-DOCS-RELEASE-FIX-2 (appended by USAGE-MERGES, 12-16 17:00, its fix loop)

*Decided:* PR 539 merged at `claude/release-v0`'s tip (`fb4ccf318`) conflicts in `docs/lines/codecs.md` (§In flight) and
`docs/lines/release.md` (its first line), and USAGE-MERGES' keep-both-sides resolution leaves the gate red: `check_links`
finds `docs/lines/codecs.md:65` naming `lab/element/paths/README.md`, which the element's shelve (PR 536) removed, and
both files carry two versions of the same entries. *Do:* merge `claude/release-v0` into `claude/line-docs-release`
(`--no-ff`, not forced), resolving each hunk to the release's facts in LINE-DOCS-RELEASE's shape (the shelved element as
the release's side says it; one "Last verified" line), each line doc at most 12 288 bytes as PR 539 left it; push; PR 539
updated. *Check:* `python3 scripts/check_links.py` 0 unresolved; `scripts/gate.sh --brief` green on the branch; every
entry the release added since `71550b59b` kept or mapped in `docs/queue/LINE-DOCS-RELEASE/map.md`'s manner. *Rules out:*
any change outside the two files.

### LINE-DOCS-RELEASE-FIX-2-REVIEW (appended by USAGE-MERGES, 12-16 17:00)

Blind, by a session that wrote none of it: the merge's resolution against `claude/release-v0`'s two files hunk by hunk,
nothing the release added since `71550b59b` lost, the link check and the gate re-run. Findings in its status file; the
merge is USAGE-MERGES-2's.

### USAGE-MERGES-2 (appended by USAGE-MERGES, 12-16 17:00)

USAGE-MERGES' brief, its checks and rules, for its last three merges in its order: PR 539 at the head its review names,
then CLIENT-TRIM's PR 550, then PR 540. PR 553 is merged (USAGE-MERGES, `5ae88bcec`).

### CLIENT-TRIM-FIX (appended by USAGE-MERGES-2, 12-16 18:00, its fix loop)

*Decided:* PR 550 (`claude/client-trim` `690c4137d`, trimmed from `6e07bbd00`) merged into `claude/release-v0` at
`2c19d4a57` conflicts with the release's PRESET-NAMES entry (`c5cd36d7d`) in `docs/lines/client.md` §In flight; the
keep-both-sides resolution leaves the file at 13 128 bytes, and PR 540's size step then fails the gate ("docs/lines/client.md
is 13128 bytes, over 12 288", run on the merge of `5bf65482e` at `2c19d4a57`). *Do:* from the release tip, bring
`docs/lines/client.md` to at most 12 288 bytes in CLIENT-TRIM's manner: the PRESET-NAMES entry (done, reviewed, merged)
cut to what the line still needs, each removed entry a line of `claude/work-ledger:docs/queue/CLIENT-TRIM/map.md` (or
a `CLIENT-TRIM-FIX/map.md` beside it); "Last verified" at the new tip. *Check:* `wc -c` at most 12 288; `check_links.py`
0 unresolved; PR 540's size step run on the branch passes; `gate.sh --brief`, a step the container cannot run named.
*Rules out:* any change outside `docs/lines/client.md` and the map.

### CLIENT-TRIM-FIX-REVIEW (appended by USAGE-MERGES-2, 12-16 18:00)

Blind, by a session that wrote none of it: every removal in the map, nothing else changed, the size and link checks
re-run. No blocker: merge into `claude/release-v0` `--no-ff` at its tip, push CI read green.

### USAGE-MERGES-3 (appended by USAGE-MERGES-2, 12-16 18:00)

USAGE-MERGES' brief, its checks and rules, for its last merge: PR 540 (`claude/line-size-check` `5bf65482e`, the head
LINE-SIZE-CHECK-REVIEW names). PRs 539 and 550 are merged (USAGE-MERGES-2, `30426d69e`, `2c19d4a57`).

### MAIN-MERGE (appended by the coordinator, 12-16 14:00: PR 509's merge preview red)

*Found:* PR 509's `pull_request` gate (run 49796110844, on `6e07bbd00`) fails `scripts/check_links.py` on six backticked
paths of `docs/worker-start.md`, which PR 532 put in `main`: `docs/design/worker-usage.md`, `docs/design/plans-and-starts.md`,
`docs/queue/DONE.log`, `docs/queue/due.py`, `docs/queue/START-WORKER-REVIEW.md`, `docs/queue/usage/start_check.sh`, all
files of `claude/work-ledger` or `claude/worker-usage`, none in the release. SHELVE-REVIEW saw the same before and after
its merge. *Plan first:* merge `origin/main` into the branch (`--no-ff`; a conflict in code is a blocker), then the
options: (a) `docs/worker-start.md` named in `PATHS_AS_WRITTEN` (`scripts/check_links.py:19`), as two other files that
point at other branches are; (b) the six paths written so the check does not read them as this tree's (state the form
the check accepts, from its code). Pick the one with the smaller change that keeps the check catching a wrong path in
every other file. *Check:* `python3 scripts/check_links.py` red before and green after on the merged tree; a wrong path
added to another doc still caught (mutation); gate `--brief` (a step the container cannot run named, never worked
around). *Rules out:* editing `main`; any other change. **Review:** MAIN-MERGE-REVIEW.

### MAIN-MERGE-FIX (appended by MAIN-MERGE-REVIEW, 12-16 19:50, its fix loop)

*Found:* PR 554 merged into `claude/release-v0` at `cebfbaeea`; the push's gate (run 49881169040) fails its step "No skip
but those the runner cannot open": "the gate skipped what this workflow does not allow: SKIPPED: the start guard's test
reads the workflow with PyYAML". `scripts/gate.sh` runs `scripts/start-worker_guard_test.py` (from `main`, PR 532) only
when `$PYTHON` imports `yaml`; the runner's Python (`actions/setup-python`, 3.11.17, `lab/av1/requirements.txt` installed
with `--require-hashes`) has none, and the release's `gate.yml` allows only the viewer's cross-codec skip. *Plan first:*
(a) PyYAML pinned with its hashes where the workflow already installs Python packages, so the runner opens the test;
(b) the skip added to `allowed`. (a) keeps the test run in CI; (b) only if the runner cannot open it, with why. *Check:*
the guard's test passes locally with PyYAML and fails with a broken guard (mutation); the branch's push CI read: that
step green. *Rules out:* editing `main`; skipping or removing the test; any other change. **Review:** MAIN-MERGE-FIX-REVIEW.

### MAIN-MERGE-FIX-REVIEW (appended by MAIN-MERGE-REVIEW, 12-16 19:50)

Blind, by a session that wrote none of it. No blocker: merge into `claude/release-v0` `--no-ff` at its tip; done once the
push's CI and PR 509's merge preview are read green (what MAIN-MERGE-REVIEW could not read green).

### MAIN-MERGE-FIX-2 (appended by MAIN-MERGE-FIX-REVIEW, 12-16 20:30, its fix loop)

*Found:* PR 559 merged into `claude/release-v0` at `aae9b7485`; the push's gate (run 49890322379) and PR 509's merge preview
(run 49890337750) both fail at "every line doc in docs/lines/ is at most 12 288 bytes": "docs/lines/release.md is 12631
bytes, over 12 288" (12 276 at `cebfbaeea`; PR 559's three-line "In flight" entry added 355). The gate stopped there, so
the "No skip" step PR 559 is for was not reached. *Plan first:* (a) drop PR 559's "In flight" entry, now finished (merged),
which `docs/lines/README.md` says leaves the file, plus any other finished entry needed to keep a margin; (b) nothing
else. *Check:* `wc -c docs/lines/*.md` all at most 12 288; the gate's line-doc step and `check_links.py` green locally;
the release push CI read past that step. *Rules out:* raising the limit; editing `main`; any other change.
**Review:** MAIN-MERGE-FIX-2-REVIEW.

### MAIN-MERGE-FIX-2-REVIEW (appended by MAIN-MERGE-FIX-REVIEW, 12-16 20:30)

Blind, by a session that wrote none of it. No blocker: merge into `claude/release-v0` `--no-ff` at its tip, after running the
gate's cheap repo steps (line-doc size, links, comment budget) on the merged tree; done once the push's CI (its "No skip"
step included, which reads PR 559's fix) and PR 509's merge preview are read green.

### DOCS-PASS

*Decided by the owner:* (1) two known limits, documented only: DK-SIMPLIFY's narrow-preset case and PR 508's painter's
edge row, each in plain words with where it shows and its pointer; (2) the warm list (the list preloads 434 KB of
`/client/`) stays, with its cost on a cellular link stated; (3) the demo is reached by a plain link from another page: no
change needed (the deploy's CSP has `frame-ancestors 'none'`, so a link, never an embed). Each goes in the file that owns
its subject. *Rules out:* any host fact. *Check:* the link check; each number traced to its source.

### RELEASE-SUMMARY

`docs/lines/release.md` §V0 (as LINE-DOCS-RELEASE left the file) and PR 509's body made true of the tip: what the branch
carries over `main`, the element shelved and why, the presets and their names, telemetry, the server limits, the known
limits, what is measured and what is not, the fixtures and their limits, what is open and whose, and the word ("merge
#509"). The body's text goes in the status file; RELEASE-SUMMARY-REVIEW writes it to PR 509 with no blocker.

### LAB-HOST-V0-CHECK

The tip's images (`image.yml`, tagged with the commit) deployed on the lab host as HOST-TOOLS-GATHER did
(`lab/host/deploy.sh`), holding the host. *Check:* `health.sh` green; the net-check from a GitHub runner opens a demo
series and every frame is exact; the WebSocket arm through nginx; the admission and CPU limits in force. A failure is
named with its log for the coordinator, not fixed here. Fixtures and limits stated: one small host, one runner's path.
