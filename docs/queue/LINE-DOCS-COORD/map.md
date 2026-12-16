# docs/lines/coordination.md: the map of removed entries

From `claude/work-ledger` `c342e4188` (87 088 bytes) to `claude/line-docs-coord` (the new size in the status file). One line
per removed entry: "done at <commit, PR or status file>" or "moved to <place>". Where an entry held an open item, the item
is named and where it now stands. Line numbers are the old file's. Kept whole: §Queue files (l.6-35), §Resume 2026-12-15
(l.64-93), §How the coordinator works (l.554-630), §Decisions (the owner's) (l.704-715); §Goal's sentence kept.

Checked 2026-12-16 about 03:20 UTC: every PR number the removed text names by `gh api` (state, merged, head), each open
head against `claude/release-v0` with `git merge-base --is-ancestor`; every row name it names by its status file's `state:`
on this branch. Not `done` among them: API-V0-CANDIDATES `blocked`, QUEUE-LEAN `blocked`, FRAME-RING-FIX `held`; every
other named row with a status file is `done`. Named with no status file: DEMO-DEPLOY (the demo deploy is §Resume 2026-12-15
item 10).

## Header

* l.3-4, "Last verified" (12-11, 12-09): moved to git; the new header names this map.

## The week toward V0 (l.37-62)

* l.39-40, the goals carry no dates: done at the goals' end; the release order now is §Resume 2026-12-15.
* l.42-43, how the work lands (one branch, `claude/release-v0`, one merge into `main`): kept in substance in §Goal (PR 509).
* l.47, goal 1 (front door, PR 495, T1-T11): front door built and merged into `claude/release-v0` (§Decisions this week's merged lines, l.504-553); PR 495 open, its head in the release: moved to §PRs; T1, T6, T7, T8, T11 needing a host: moved to §Owed runs; UDP-PORT-REACH-REVIEW done.
* l.48, goal 1's host (LAB-HOST-DESIGN, -BUILD, NET-CLIENT-ACTIONS, NET-CHECK-BUILD, WS-NGINX-443): each done (status files); the faster host's rental: moved to §Waits (HOST-2-DESIGN).
* l.49, goal 2 (the API page, the two deletions): done at API-V0-GATHER (`d7472cb7c`, status `done`); `claude/delete-fill-cancel` in the release; `claude/delete-lab-hooks` not whole, by decision: moved to §Decisions this week (kept line) and §Waits (the D2 lab door).
* l.50, goal 3 (the element build chain): IMAGES-DEV-PROD-BUILD merged (PR 520), ELEMENT-LAYOUT-BUILD, US-MP4-H3-BUILD, US-ELEMENT-BENCH done; the element shelved from the release by the owner 12-15 (§Resume 2026-12-15, PR 536).
* l.52-54, the phone round's run card: moved to §Owed runs.
* l.55-56, open for the owner (ACCESS-OPTIONS, the host, D2 probe, single-series probe, closing PRs into `main`): ACCESS-OPTIONS is §Resume 2026-12-15's "after the release"; the host is in the private notes (§Resume 2026-12-15); D2 and the single-series probe moved to §Waits; PRs into `main` closed 12-15 where carried (§Resume 2026-12-15 §Done), the rest moved to §PRs.
* l.58-60, after the goals: securing the workflow moved to §Waits; QUEUE-LEAN done at QUEUE-LEAN-FIX-3-REVIEW (`due.py` installed), its own status still `blocked`: moved to §Waits.
* l.62, not from the goals: QG-MODALITY-MEASURE done (status file); SNAPPED-QUAD done, PR 508 open: moved to §PRs.

## Resume 2026-12-14 (l.95-102)

* l.97-102, the usage proposal `docs/design/plans-and-starts.md` for the owner's review; D's new name: §Resume 2026-12-15 holds it (rows only once the owner says the new queue setup is tested); D runs as "queue worker (Opus)" (its scheduled task's name, 12-16). E's pause: not checked here.

## Resume 2026-12-12, 15:10 UTC (l.104-131)

* l.106-109, start here: moved to §Pointers (`due.py`, `DONE.log`, D and E by id, never listed whole).
* l.111-113, usage, the leaner workers: done (§Queue files, *Leaner workers*).
* l.115-120, results since 12-11: done, each in its status file (RANKED-ADOPT, PHONE-ROUND-SITTING-RANKED-REVIEW, CARRIER-COUNT, BBR-RATE-SAMPLE, BBR-CUBIC-RANDOM, BBR-HOST-THREE, H2-ARM-EXT, SMALL-XFER-CAUSE); TCP idle: PR 522 moved to §PRs.
* l.122-123, running or queued: BBR-START, POLICER-CAUSE, SLOW-LOAD-CAUSE, EXACT-BEHIND-FILL, ELEMENT-LAYOUT-BUILD-REVIEW, US-MP4-H3-BUILD, US-ELEMENT-BENCH: each `done`.
* l.124-126, the owner's call on EXACT-BEHIND-FILL: done at EXACT-BEHIND-FILL-FIX-3 and STREAM-STOP-BUILD (PR 527 merged into the release at `600b96832`).
* l.128-131, open for the owner: TCP-IDLE-ADOPT (PR 522), DK-ONE-KIND, keep-arrivals-build, HOST-2-DESIGN, API-V0-CANDIDATES B2, D2, the single-series probe, plugins: moved to §Waits and §PRs; TERMS-DK and ACCESS-OPTIONS: §Resume 2026-12-15 "after the release"; PR 509: §PRs and §Resume 2026-12-15.

## Resume 2026-12-11, 03:45 UTC (l.133-169)

* l.135-140, the ultrasound direction and where candidates live: the rules are in §How the coordinator works; the element shelved 12-15.
* l.141-142, workers start on events: kept in §Queue files.
* l.143-145, modes become D and K: done at VIEW-DK-DESIGN and VIEW-DK-BUILD (status `done`); the preset names of 12-15 supersede them (§Resume 2026-12-15 item 3).
* l.146-151, transport measured 12-10: done, each in its status file (H3-HOST-RUN, TCP-WAYS-RUN, RANKED-DEEP-CAUSE, RANKED-LEVERS, DECODE-FAIL-RANKED, HOST-OUTAGE-LONG, KEEP-WHAT-ARRIVES).
* l.152, the cellular sitting: done (PHONE-ROUND-SITTING-CELLULAR).
* l.153-154, the egress helper: done at `claude/egress-replace` merged (`64dcefe57`); the profiles' install: done, H2-ARM-RUN reinstalled the helper with its profiles 12-11 (its status file).
* l.156-158, running and next: each `done` (DECODE-FAIL-RANKED, VIEW-DK-BUILD, H3-ASK-FILL-RERUN, KEEP-ARRIVALS-BUILD, HOST-OUTAGE-LONG, RANKED-ADOPT, READ-AHEAD-O1, H2-ARM-RUN); `claude/read-ahead-o1`'s merge is §Resume 2026-12-15 item 2.
* l.160-164, for the next local session: (1) the profiles' install done (above); (2) the idle check by intervention done at TCP-IDLE-CHECK (its status file).
* l.166-169, open for the owner: moved to §Waits (B2, D2, single-series probe); ACCESS-OPTIONS and PR 509 as above.

## Resume 2026-12-09, 18:00 UTC (l.171-185)

* l.173-177, VIEWER-FLOW merged (`a8156e2ae`): done; its timed run: moved to §Owed runs; ELEMENT-SCROLL-SEARCH done.
* l.179-185, the phone's local measurement: the numbers are in this paragraph in git; ELEMENT-CODEC-CPU done; moving the tools and numbers: moved to §Owed runs.

## Resume 2026-12-09, 02:45 UTC (l.187-198)

* l.189-195, the owner's reading and what it settled: done, its rows in `docs/queue-client-2026-12-09.md`, all gathered by API-V0-GATHER.
* l.196-198, to continue the reading (a scroll, a lossless press): the owner's, when wanted; in git here; not an open row.

## Resume 2026-12-09, 00:45 UTC (l.200-229)

* l.202-210, 12-08 in one paragraph: done (VM-SETUP, HOST-FIRST-RUN, HOST-T7-PUBLISH, HOST-EXACT-4434, RELEASE-V0-GATHER-3, US-ELEMENT-BUILD, QUEUE-LEAN); workers F-J: §Queue files says which run now.
* l.212-214, the owner's answers 12-08: recorded in Amendment 27 of `docs/queue-2026-11-30.md`; in git here.
* l.216-229, next in order (cell 5, VIEW-DECISION-UPDATE, TRANSPORT-HOST-RESULTS (PR 511 merged), RELEASE-V0-SUMMARY, PHONE-HOST-CELLS, US-ELEMENT-PHONE-CELL, the 12-09 queue, US-ELEMENT-DEMO-MODES, V0-SIMPLIFY-*, API-V0-GATHER-EARLY): each `done`; open for the owner: PR 509 (§PRs), the API page (done, goal 2), QUEUE-LEAN (§Waits), the firewall clause: moved to §Waits.

## Resume 2026-12-08, 01:30 UTC (l.231-238)

* l.233-238, the credit rows: done; V0-TEST-MUTATION-CLIENT and V0-SIMPLIFY-SEARCH-CLIENT, left `started`, are now `done`; their fix rows done; the simplification candidates S2, S1, S2: moved to §Waits.

## Resume 2026-12-07, 02:40 UTC (l.240-278)

* l.242-251, the session and the owner's words: in Amendment 24 of `docs/queue-2026-11-30.md`; DBT-HW-VERDICT's line kept in §Decisions this week.
* l.252-264, landed, reviewed: done (status files named there).
* l.265-269, done, review due; queued (EXACT-SWAP-COMPARE, WINDOW-SIZE-TRADE, TILES-REUSE, CANDIDATES-STATE, MIGRATION-PHONE-CELL, RANGE-10BIT-COSTS, DECODED-CACHE-PROTOCOL-2, PHONE-ROUND-PREP, DISCARDED-RECORD): each `done`.
* l.270-276, open for the owner (W against A, grey form, the window's budget, the decoded store, a zoom's exact frame, strips, no link probe): moved to §Waits.
* l.277-278, PR 493: closed 12-15 (§Resume 2026-12-15 §Done); USB debugging and the tour's tabs: moved to §Waits.

## Resume 2026-12-05, 16:30 UTC (l.280-304)

* l.282-284, the pause: done (FULL-SCREEN-CHECK-FIX, MIDDLE-PHONE-BENCH-REVIEW `done`).
* l.286-290, RELEASE-1204-REVIEW and "merge #493": PR 493 closed unmerged 12-15, its head in the release; Amendment 21's rows (LOSSLESS-BACK-M2, PHONE-SCREEN-DEFECTS, FRAME-PACK-DEFAULT, PR450-OPEN-POINTS, RELEASE-1207) `done`.
* l.292-294, ten queue workers by id: superseded by §Queue files (D and E); D and E's ids moved to §Pointers.
* l.296-298, the week toward V0: as l.37-62 above.
* l.300-304, the local phone session of 12-04: `claude/phone-tour` moved to §PRs (branches outside the release); USB debugging and tabs: §Waits.

## Resume 2026-12-04, 16:40 UTC (l.306-341)

* l.308-311, where things stand (PR 487 merged; PR 493; `claude/list-phone`): PR 487 merged into `main`; PR 493 closed 12-15; `claude/list-phone` in the release.
* l.313-319, first things 1-6: (1)-(2) LIST-PHONE-REVIEW `done`, list-phone in the release; (3) PR 493 closed; (4) PR-BASES `done`; (5) DEMO-DEPLOY: §Resume 2026-12-15 item 10; (6) the film tool: §PRs (branches outside the release).
* l.321-323, open findings and the release after: LOSSLESS-BACK done at LOSSLESS-BACK-M2; FULL-SCREEN-CHECK-FIX and FRAME-COPY `done`; `claude/open-dial-first` and `claude/list-preload` in the release; `claude/exact-levers` outside it: moved to §PRs; TELEMETRY-ONE-STEP: §Resume 2026-12-15 item 4.
* l.324-328, decided 12-03 and 12-04: in Amendments 13 to 19 of `docs/queue-2026-11-30.md`.
* l.329-334, the window: `claude/window-v1` outside the release: moved to §PRs; WINDOW-RULES-FIX-REVIEW `done`.
* l.335-337, the phone's answer: `docs/phone-rows/view-feel.md` §5 on `claude/view-feel`: moved to §PRs (branches outside the release).
* l.338-339, the slots: FRAME-RING-FIX `held`: moved to §Waits; `claude/frame-ring`: §PRs.
* l.340-341, running unattended: superseded by §Queue files.

## Resume 2026-11-30, evening (l.343-485)

* l.345-351, how a coordinating session starts, the week's plan: superseded by §Resume 2026-12-15 and §Queue files; the rule "every new owner word goes into this file or an amendment" is in §How the coordinator works.
* l.353-358, the goal by 12-04: done at PR 487 (Release 2026-12-03, merged); PR 450 merged.
* l.362-369, done and next (CACHE-DESIGN-1130, PHONE-ROUND-2-READY, its fixes, SYSTEM-FLOW, SIMPLIFY-AUDIT, CACHE-DESIGN-1130-REVIEW): each `done`.
* l.370-390, open owner questions (1)-(8): answered, Amendment 2 of `docs/queue-2026-11-30.md`; the archive policy: §Waits; `docs/reviews-2026-11-27.md` §1: done at RECOMMENDED-ROWS-BRIEF (12-06).
* l.391-392, the box's domain and certificate: superseded by the demo host in the owner's private notes (§Resume 2026-12-15).
* l.396-422, how the work ran then (create_session workers, the disabled routines `trig_01JYhN5bYQMnsyGokiar8W71` and `trig_014u6nQFeab2Uv5axrgFoTh8`, Fable on Opus, the coordinators' handovers, DEMO-DEPLOY's commands kept outside the repository): superseded by §Queue files; WT-STATUS and PAINT-EDGE-ROW `done`, PAINT-EDGE-ROW's GPU run: moved to §Owed runs; PR 506: §PRs.
* l.423, heartbeat times once wrong: history.
* l.425-428, before 11-30: the closed program and phase 2; the brief's §3 owner actions: covered by §Waits' 11-09 to 11-15 line.
* l.430-475, the owner's words of 11-30: in Amendment 1 of `docs/queue-2026-11-30.md` and in git here; superseded on scope by the releases since.
* l.477-481, the local CLI's routines: all disabled but CACHE-DESIGN `trig_01J8qVddPdmn495MrJuiJXXo`: moved to §Waits.
* l.483-485, what only a machine can do: in §How the coordinator works (a step the cloud cannot do is recorded for a local run) and §Owed runs.

## Decisions this week (l.487-553)

The section, its rule and five lines kept (l.495 MODES-ONE-RUN, l.497 DELETE-LAB-HOOKS, l.500 the parked SIMD pack, l.502 CLIENT-CALLS-T-FIX, l.503 DBT-HW-VERDICT: none of their branches is in the release). Removed, each branch an ancestor of `claude/release-v0` (checked):
* l.492, DEP-AUDIT-FIX (`claude/dep-audit`): in the release.
* l.493, CERT-RENEWAL (PR 500): in the release; PR 500 still open: §PRs.
* l.494, HEALTH-PROBE (`claude/health-probe`): in the release.
* l.498, DELETE-FILL-CANCEL (`claude/delete-fill-cancel`): in the release.
* l.499, MANIFEST-PRELOAD (`claude/manifest-preload`): in the release; PR 504 closed 12-15.
* l.501, OUTAGE-WITHHELD-FIX (`claude/outage-withheld`): in the release; its review `done`.
* l.504-553, the merged lines of RELEASE-V0-GATHER, -2, -3, HOST-TOOLS-GATHER, API-V0-GATHER-EARLY, VIEWER-FLOW-REVIEW, API-V0-GATHER, EGRESS-REPLACE-REVIEW, RANKED-ADOPT-REVIEW, IMAGES-DEV-PROD-BUILD-REVIEW, STREAM-STOP-BUILD-REVIEW: done, each at the merge commit it names; `docs/lines/release.md` on `claude/release-v0` and PR 509's body are the release's record (§Resume 2026-12-15 item 9).

## State now (2026-11-09) (l.637-653)

* l.639, `main` at #319: superseded; `main` has moved since (PR 487).
* l.641-643, branch and PR counts, the inventory: the inventory's call moved to §Waits.
* l.644-646, `claude/av1-unified-mainbase`: superseded by `claude/release-v0`.
* l.647-649, the line branches of 10-30: PRs 250, 254, 256, 258 closed; 255 open: §PRs.
* l.650-651, CI `deploy` failing on `claude/core`: PR 250 closed unmerged; moot.
* l.652-653, "Generated by" lines in PR bodies: moved to §Waits.

## Open (ordered) (l.655-688)

* l.657, (1) the inventory: moved to §Waits.
* l.658-662, (2) the demo path by 11-13: PRs 289, 299, 302 closed, 303 open (§PRs); superseded by the releases since.
* l.663-664, (3) the order into `main`: superseded by `claude/release-v0` (§Goal).
* l.665-672, (4) the archive index and policy, DISCARDED-RECORD: moved to §Waits.
* l.673-674, (5) "Generated by" lines: moved to §Waits.
* l.675-683, (6) the unification by merges, stage A: PR 399 open: §PRs; stage B superseded by the release path.
* l.684-688, (9) the two weeks' program: done (PROGRAM-PLAN-FIX-REVIEW).

## Unification (the owner, 2026-11-09) (l.690-702)

* l.692-693, the purpose: superseded by the release path (§Goal).
* l.695, (1) the inventory: §Waits. l.697, (2) one path into `main`: §Goal. l.698-699, (3) one name per concept: `CLAUDE.md` §Names and `docs/glossary.md`. l.700-701, (4) one implementation per job: the release's simplification rows, done. l.702, (5) line files reflect the state: this row and its siblings (N4).

## Pointers (l.717-720)

* `claude/repo-inventory:docs/inventory-2026-11-09.md`: in §Waits; `docs/merge-readiness.md` and "the line branches above": superseded; the rest kept.
