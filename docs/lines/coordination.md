# Coordination

Last verified 2026-11-30 (§Resume 2026-11-30, read from `origin`; the handing-over session's answers and the owner's direction added the same day). The sections from §Goal down are older
(2026-11-09 to 11-15) and kept for their decisions; §Resume and §How the coordinator works supersede them.

## Resume 2026-11-30 (read this first)

A session that coordinates wt-pacs starts here, in the cloud or on a machine: **everything it needs is on `origin`**.
From 2026-11-30 coordination runs in a remote (cloud) session. Nothing is held only on a machine; a cloud session has
no memory between sessions, so **every new owner word or preference goes into this file** (§How the coordinator
works) **or a queue's amendment, before the session ends**.

**Where things stand.**

* **The program and phase 2 are closed** (`docs/queue-2026-11-14.md`, amendments 27 and 28; `docs/queue-2026-11-24.md`,
  closed after 2026-11-27 23:59). Every phase 2 row is `done` but the blocked and held ones listed in the brief's §3 B
  and §4.
* **The owner's brief**: `claude/reviews-2026-11-28:docs/reviews-2026-11-27.md` (BRIEF-WEEKEND). §1 is one table of
  every yes or no the decision pages (`claude/reviews-2026-11-28:docs/decisions/`) ask; one word, "as recommended",
  answers it. **Not yet answered** (as of 2026-11-30). §3 is what needs the owner beyond the table; §5 is what did not
  fit and seeds the next queue.
* **The release**: PR 450, draft, `claude/eval-release` → `main`, nothing merged. Of `final-state` §5's seven
  conditions, 4 (PRs 411, 412, 424 and 449 wait on `unified-to-main` 1 and 4) and 5 (CI red on an unlisted skip) are not met.
* **Integration**: `claude/unified` (UNIFIED-SYNC-1124 to -1127 merged 33 PRs, gate green on each). PR 438 not merged
  (code conflict), PR 420 waits on its VL-READS review.
* **Blocked for the owner**: PHONE-ROUND-2 (code and plan on `claude/phone-run-2`, a local device session runs it);
  CACHE-CELLS' Firefox cells (the cloud's tool permission check refused the browser fetch; commands in
  `docs/queue/CACHE-CELLS.md`); CACHE-DESIGN-1124 never ran, so its review waits.
* **Owner actions** (brief §3 C): send the PCS note; the device-cloud trial; the dataset hub's token; delete 21 PR
  bodies' old revisions; merge PR 449 and PR 450 when chosen.
* Counts on 2026-11-27: 104 open PRs, 399 remote branches, 39 tags.

**The owner, 2026-11-30 (the week's direction, in their words' substance).** A demo on Friday 2026-12-04, and the
release merged into `main` before it, cleaned, simplified and optimized: nothing unnecessary or suboptimal reaches
`main`. This week stays at analysis and planning, with little usage: close every design decision theory can close,
or pick its top candidates, each backed by our investigation and, where it exists, measured data; each is worth
discussing with the team. Where theory cannot pick one, the release carries several, switchable. The target links
(mainly wireless, varying in loss, round trip, congestion and bandwidth) are not yet characterized; that is next
week's work, with phone runs and an internet-reachable deployment, once the client is in its best shape. Empirical
work this week is allowed but is not the focus. The owner remembered the name for what reaches `main` as
"production ready"; the recommended name is `final-state` item 1's (*evaluation release*, *bench-verified*), not yet
answered.

Later the same day, the owner: **this session only plans** (not "low usage": planning is the scope); the heavy
lifting runs in independent sessions on another claude.ai account, so everything they need is on `origin`, routine
prompts included as text. **The cache matters for any real-size study** ("without it we will be resending in
practice"; minimizing what reaches the client is one of the main goals), so parking it after the release was
questioned; with amendment 28's "we will need a persistent or disk cache either way". **The branch's cleaning,
simplification and optimization is not yet done** and must be, before `main`. On contradiction 2, a leaning, not a
decision: a screen-fitting resolution level is "the ideal preview" for the HTJ2K-only arm.

Later still, the owner: **the simplification and the cache both land for Friday's demo** ("it has to be in").
The cache's case is not "minimize transfer": the goals are the README's (latency first; lowest server and network
cost), and sending a frame once is a resource saving on both sides and, client side, possibly a simplification,
which may justify a cache even if a local re-read is slower than the transport; these reasons, once validated, may
justify more runs, better candidates, or a store below the pre-registered bars. The in-tab refetches (a two-frame
rock; a group restarting at its keyframe) "seem more like bugs". A comparison worth having: the screen-fitting level
against the AV1 view at the target screen, on the same metrics ("classic preview vs preview"). The level picture's
label: **"screen-fitting resolution"** (the owner's correction of "exact at that size").

Last, the owner: **the view is decided tomorrow (12-01) by the phone run**, and nothing is removed before; desktops
use the product too, so whether the view worker is right for desktops is investigated, and if the two show no
difference one view may serve both, likely the one better on phones. PSNR (and other standard metrics) should at
least be present in view comparisons. This account may run rows: CACHE-DESIGN-1130 started 17:02 UTC
(`docs/queue-2026-11-30.md`), then about one session every two hours through the night and tomorrow. A persistent
store's residue is **assumed** removed by us or another process.

**This account's runs** (2026-11-30, the cloud coordinator). A routine's fresh session has no repository attached and
cannot push (the git proxy's 403, 17:26), so routine `trig_01JYhN5bYQMnsyGokiar8W71` is **disabled**. Instead the
scheduled task `trig_014u6nQFeab2Uv5axrgFoTh8` wakes this coordinating session every 2 h (at :04 on even hours UTC),
which starts the next due row as a session with the repository attached (Opus, effort high: the owner, "we do not even
need Fable"; Fable needs usage credits on this account), at most three running. CACHE-DESIGN-1130 ran on Opus 17:26
to 17:37 (unreviewed); PHONE-ROUND-2-READY started 18:04. **Paused 20:36 for the usage window**: the tick is disabled and a one-off
reminder (`trig_01Lit4kBtD7jSdgVWTV5Cvxs`, 23:04 UTC) re-enables it (cron `4 1-23/2 * * *`) and resumes
PHONE-ROUND-2-READY-REVIEW first, which was asked to stop at a safe point with its Resume written.

The owner, 18:00: **away Wednesday 12-02**, so every question is asked by Tuesday evening and Wednesday builds,
reviews and merges what Monday and Tuesday found; Thursday continues and deploys. **The week's merge rule: phase 2's**
(reviewed, gate green, `--no-ff` into `claude/eval-release`, never `main`). **Both accounts work from one ledger**:
`docs/queue-2026-11-30.md`'s rows, claimed by status file. The owner wants a whole-system flow to refresh the design
(row SYSTEM-FLOW), and the paint's place weighed with future CPU work (window/level and other operations), not only
today's costs.

**Next, in order.**

1. Get the owner's answer to the brief's §1 (one word or per-row exceptions); record it verbatim as the next queue's
   first amendment.
2. Write the next queue, `docs/queue-<first day>.md` on this branch, from the answers and the brief's §5, in the form
   of `docs/queue-2026-11-24.md` (procedure, no work lost, standing rules, rows), with its review row first. The
   owner sets the work days and the closing date (to be agreed on 2026-11-30).
3. Re-point the routines at it (below) and enable them for those days only.

**The routines** (claude.ai routines, all **disabled** since phase 2 closed; their prompts still name phase 2, so update
the prompt before enabling): queue workers (Opus) A `trig_01Y6vNmyv6K54Uqcs8RXV1Gu` at :45, B
`trig_014L1Sgp7h8TW8qnzWMZ1HEQ` at :05, C `trig_01Ax5o7S1Su75LUsYrg99mgu` at :25; Fable worker
`trig_01YLsjSbhwbThdUxmqydUve2` at :20. CACHE-DESIGN `trig_01J8qVddPdmn495MrJuiJXXo` fired on 2026-11-24 00:39
and was refused at once by the usage limit (seven-day; it reset 04:00 UTC), so it did no work; its cron has no year,
so it is still enabled and next matches 2027-11-24 (disable it, or re-point it when the cache's store is next on
the queue). A routine fires at most hourly; a one-off has an empty cron and is started with `run`. Read a routine's
prompt with `get` before editing it. **These routines belong to the claude.ai account the owner's local CLI uses; a
cloud session sees none of them** (2026-11-30: `list_triggers` empty, `get_trigger` not found), so from the cloud
they are recreated under the cloud's account or managed from the machine. 15 older wt-pacs routines there are
one-offs or disabled.

**What only a machine can do**: phone and GPU runs (the device kit is `lab/devices` on `claude/phone-run-2`), anything
needing sudo, and the commit hook's term scan (below). The cloud session writes the protocol and the commands; the
owner runs them.

## How the coordinator works

The owner's standing words for the coordinating session, gathered 2026-11-30 from the earlier sessions. The rules every
agent follows are `CLAUDE.md` and, once PR 404 lands, `docs/agents/` (today on `claude/agents-docs`); they are cited,
not repeated here.

**The role.**

* Orchestrate; do not do the work. Research, measurement, builds, edits and checks go to routines or subagents; the
  coordinator writes briefs, verifies results, keeps the queue and the merges the owner names.
* Cloud whenever the cloud can do it; never ask the owner where to run. A step the cloud cannot do is recorded with
  its exact error and the complete commands for a local run.
* Fable creates options and questions premises; Opus works out one known option each, in parallel; synthesis and
  review are separate sessions (`docs/agents/queue.md` §Which model). A review's blockers start the fix loop
  itself (`docs/agents/reviews.md`).
* One question per row. Never re-list or re-ask what the owner already answered; search the queues, amendments,
  decision pages and this file before interpreting an ambiguous owner term.
* Pace usage: the weekly allowance resets on Tuesday; spread a window's work across it rather than burning it in a
  few hours, and compress queued work before the reset.

**Decisions.**

* Adopt when no regression: a measured winner with no trade-off becomes the default without asking. Bring the owner
  only trade-offs and changes outside the rig. What the owner proposed is approved; the numbers for its test are ours.
* A floated idea ("what if…") gets a comparison, not an implementation. A leaning is not a decision; never write
  "agreed" for the owner's choice.
* Evaluate, don't assert: survey the options first, then a sourced theory and a pre-registered protocol, the
  empirical part in a separate session. Every verdict carries its scope: the cells tested, the fixtures and their
  limits (few fixtures: three DBT volumes timed, no breast cine), and what lies outside.
* Direction, not destination: no fixed targets; a design shows what decides each choice across a band and stays
  switchable.
* Product direction, settled: scope is breast ultrasound and DBT, stacks first; the final image is bit-exact
  (lossless), and comparison content and encoding are not levers; the target is a phone on a lossy wireless link,
  and both a faster fill and lower latency count; a low-resolution preview is never re-proposed (the preview is a
  tiny full-size frame); comparisons use client telemetry only; the device kit is kept and reusable.

**Merges and the repository.**

* A merge needs the owner's word naming it ("merge #N"), except where a queue's amendment gives a standing yes (phase
  2's was reviewed PRs into `claude/unified`, gate green, never `main`). Merges are `--no-ff` merges of the branch
  itself; nothing reaches `main` uncleaned or unreviewed. The work ledger never merges.
* Push any branch but `main` without asking. Branches and worktrees already merged may be removed without asking;
  anything else is named, file by file, and gets a yes first. No deletion by reading a general rule widely.
* PRs from the cloud only through `mcp__github__create_pull_request` (`gh` is refused there); a routine's prompt
  forbids the merge tool and the "Generated by" footer.
* Routine prompts in plain ASCII; a prompt containing a `file:line`-style reference has been rejected by the API
  (bisect with `update` if a body is refused).
* The repository is public. No private product or vendor names, nothing about any deployment host, no person's
  schedule or details beyond the commit author. On the owner's machine a commit hook scans for the forbidden terms;
  a cloud session has no such hook and no term list (it is never committed), so it writes in this project's own
  words and, when unsure, asks. Work for the private projects is not coordinated from here.

**Talking to the owner.**

* Explain in prose before asking: the background, the mechanism, the numbers, the cost, and what each option changes,
  in simple words; the owner learning is a goal. Never cram that into a question form. Lead with the theory, label
  each number source, theory, derived or measured, and show the comparison.
* Give commands, not conditions: a sequence handed over is complete from any state, fallbacks included. Anything
  needing sudo goes to the owner as a command. Tool plumbing is not asked about.
* Documents: essential, diagram-first, a claim with its proof chain on one screen, official sources quoted verbatim;
  extend the file that owns a subject. Decks: plain monospace text, lists and pipe tables, about five slides,
  candidates first, expected then measured, clickable permalinks, methods as commands.

## Goal

Get finished, reviewed work from the lines into `main`, keep `main` deployment-ready, and keep the branch and PR set
small enough that every open item has an owner and a next step.

## State now (2026-11-09)

* `main` is at #319 (`patch_crate.sh` with `git apply`); before it, #184 (rustls 0.23.46, rustls-webpki 0.103.16,
  tokio 1.53.3 for RustSec advisories, 2026-10-26).
* About 230 remote branches and about 190 open PRs, nearly all drafts. The full table, with a proposed action per
  branch, is `docs/inventory-2026-11-09.md` on `claude/repo-inventory` (temporary, no PR; it is removed once the
  owner has decided).
* `claude/av1-unified-mainbase` is the de-facto integration branch: 62 commits ahead of `main`, 3 behind; 65 open PRs
  target it. Its product change is small (`client/decode/av1*.js`: one-pass merge on by default, a signed 8-bit range
  fix; two `ingest/` fixes); the rest is `lab/av1` and `docs/`.
* On 2026-10-30 the drafts were folded into one branch per line: `claude/core` (#250, client and native),
  `claude/line-server` (#254), `claude/line-hygiene` (#256), `claude/line-pacs` (#258, not for merge yet),
  `claude/line-viewer` (#255, parked). Most older drafts are carried by one of these and need closing, not review.
* **CI `deploy` fails on `claude/core`**: the root `Cargo.toml` lists `claude/core:client/native`, which
  `deploy/Containerfile` does not copy. `main` would stop being deployment-ready if `core` merged as it is.
* 89 open PR bodies carry a "Generated with/by" line and a session link, and many commits a Co-Authored-By trailer
  (listed in the inventory). New work must not add either (`CLAUDE.md` §Agents).

## Open (ordered)

1. The owner decides the inventory's proposed actions (merge, keep, archive, delete, close).
2. The demo path into `main` by 2026-11-13 ([`optimal-quality.md`](optimal-quality.md)), each step reviewed by a
   session that did not write it, gate and CI green:
   fix `core`'s image build → #289 into `core`, then #299, then #302 rebased → `av1-unified-mainbase` into `core`
   (resolving the four `client/decode/av1*` files once, instead of #303) and `main`'s newer commits → the demo
   branches → one approving review of #250 → merge with `--no-ff`.
3. The proposed order into `main` after that: `av1-unified-mainbase` ← `line-hygiene` ← `line-server` ← `core` ←
   `line-pacs`; `line-viewer` stays parked.
4. Where the archive index lives (33 `archive/*` tags exist, no index file on `main`; `docs/archive.md` is a candidate).
5. Strip "Generated by" lines from the PR bodies listed in the inventory; trailers stay in history unless the owner
   approves a rewrite.
6. The unification by merges (`docs/queue-merge-2026-11-15.md`): stage A merges exactly the frozen list of
   `docs/queue/MERGE-INVENTORY-2-report.md` §4 (2026-11-15 12:53 UTC); its §2 names one owner question (viewer commits
   riding in with `cine-no-skip`). The baseline every stage compares against: `docs/queue/MERGE-BASELINE-report.md`
   (2026-11-15; five tips, every gate OK, `unified-pacs` on its fourth attempt; a cargo target dir per worktree).
   Stage A2 (row MERGE-A-SERVER, 2026-11-15): `claude/merge-a-server` holds the server line's 11 branches merged into
   `claude/unified-server` (five by `-s ours`, call M1), the gate green, no test count lower; the product gains the
   two lab levers of `scroll-policies` (behind `lab-levers`), its downloader lab config, and `deploy-dry-run`'s page
   without a transport file. Its blind review (MERGE-A-REVIEW-SERVER, 2026-11-15, in PR 399's body): no blocker.
   Next: stage B once the client review is done with no blocker open.
9. **The two weeks' program** (`claude/work-ledger:docs/queue-2026-11-14.md`, PROGRAM-PLAN, 2026-11-19): its
   review (PROGRAM-PLAN-REVIEW, 2026-11-19, §Program review there) found four blockers, the first that no worker
   takes its rows; PROGRAM-PLAN-FIX (2026-11-19) closed the four in place and its minors (§Program review, *Fixed*):
   the client queue's worker now takes the program's rows when none of its own is due. PROGRAM-PLAN-FIX-REVIEW
   (2026-11-19, §Program review §Re-review) found each blocker closed and none open, two nits: the program runs.

## Unification (the owner, 2026-11-09)

Every build adds code paths, tests and terms; before the owner steps back from steering, the repository is unified so
that unsupervised work starts from one clear state. For the sessions that take it on, in order:

1. Decide the inventory line by line (§Open 1), then archive or delete what it settles (`archive/<name>` tag plus one
   index line).
2. One path into `main` (§Open 2–3), each merge reviewed by a session that did not write it; nothing else merges.
3. One name per concept: reconcile `docs/glossary.md` across the merged branches (e.g. *exact series*, *optimal
   quality*, *pairing*, *lossy series*), and rename in code where two names mean one thing.
4. One implementation per job: where two branches or two clients do the same work, keep one and record the other's
   removal; experiment flags that no line still uses leave `main`; lab code stays on its line branch.
5. Every line file in `docs/lines/` reflects the unified state; stale lines say so.

## Decisions (the owner's)

* 2026-10-03: push any branch but `main`; never force-push or rewrite pushed history.
* 2026-10-07: an independent product, fully MIT; author `dary-dc <crespoydelgado@gmail.com>`, no trailers.
* 2026-10-14: a work branch takes finished work only. 2026-10-17: every merge needs the owner's explicit word per PR.
* 2026-10-18: direction, not destination: designs show what decides each choice and stay switchable; test-only code
  stays out of product functions.
* 2026-10-28: wt-pacs's choices are the owner's; the PCS's are its team's, so the two may differ by design (XXH3
  here, BLAKE3 at the PCS).
* 2026-11-04: experiments live in a line branch while still used; `main` is deployment-ready only; a dropped
  experiment becomes an `archive/<name>` tag and one index line.
* 2026-11-09: nothing reaches `main` without review; the demo is built on `claude/core`.

## Pointers

`CLAUDE.md`, `README.md`, `scripts/gate.sh`; `claude/repo-inventory:docs/inventory-2026-11-09.md`; the line branches
above; `docs/merge-readiness.md`.
