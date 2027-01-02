# Coordination

Last verified 2026-12-16 03:30 UTC: every PR and row the removed sections named, read by `gh api` and git; §Queue files
and §Resume 2026-12-15 as their writers left them. Finished entries are in git at `c342e4188`, each mapped in
`docs/queue/LINE-DOCS-COORD/map.md`.

## Plan

None written here: by `docs/design/worker-usage.md` N4 (on `claude/worker-usage`) the plan comes from the owner's design
session.

## Goal

Get finished, reviewed work from the lines into `main`, keep `main` deployment-ready, and keep the branch and PR set
small enough that every open item has an owner and a next step. The product is for phones first, computers second (the owner, 2026-12-24). Now: Release V0, `claude/release-v0` into `main`
through PR 509, in the order §Resume 2026-12-15 gives.

## Queue files

The workers read these in order, each until its closing time, and take the first due row:

1. `docs/queue-2026-11-30.md`, closes 2026-12-09 23:59 UTC (Amendments 1 to 24; the last is the newest word).
2. `docs/queue-2026-12-05.md`, closes 2026-12-09 23:59 UTC; its rows are due from 2026-12-05 00:00, after Amendment 21's and before Amendment 5's.
3. `docs/queue-2026-12-09.md`, closes 2026-12-13 23:59 UTC (extended 12-11 03:45 for the night's rows): transport on the lab host to Friday, one measuring row on the host at a time (its §The host is one at a time).
4. `docs/queue-client-2026-12-09.md`, closes 2026-12-13 23:59 UTC (extended 12-11 03:45): the client's two APIs from the owner's reading (goal 2); nothing on the lab host.
5. `docs/queue-release-2026-12-16.md`, closes 2026-12-21 23:59 UTC: the V0 release's remaining rows (the owner, 12-16 03:10), builds side by side, merges into `claude/release-v0` one at a time; only LAB-HOST-V0-CHECK holds the lab host.
   SHELVE-REVIEW done 12-16: PR 536 merged into `claude/release-v0` at `3dc0bc3c3`, no blocker; PR 509's merge-preview gate is red before and after it on `docs/worker-start.md`'s six paths (from PR 532 in `main`), not this change: `docs/queue/SHELVE-REVIEW.md`.
   PRESET-DOCS-GATHER-REVIEW done 12-16: PR 543 merged into `claude/release-v0` at `63d9ad51c`, no blocker; one pointer fix past conflict resolution accepted (m1); push gate, image and deploy green: `docs/queue/PRESET-DOCS-GATHER-REVIEW.md`.
   DOCS-PASS-REVIEW done 12-17: PR 561 merged into `claude/release-v0` at `b5c093c3f`, no blocker, no conflict; CI green on it (gate, deploy, both images); m1, m2 (an unsourced Chromium version, a per-DPR count) in `docs/queue/DOCS-PASS-REVIEW/findings.md`; RELEASE-SUMMARY is next.
6. `docs/queue-usage-2026-12-16.md`, closes 2026-12-21 23:59 UTC: worker usage (`docs/design/worker-usage.md` §10 on `claude/worker-usage`), the owner's order; nothing on the lab host; after the release file (moved 12-16 13:00 so the release rows go first). START-WORKER done 12-16: draft PR 532, live checks wait on the owner (`docs/worker-start.md` §Owner on `claude/start-worker`).
   WEEK-REPORT-FIX-REVIEW done 12-16: B1 closed, nothing else changed; claude/week-report fast-forwarded to 32703a4ab (PR 529). LEDGER-CMDS-REVIEW done 12-16: PR 531's commands right, two fixes first (`take` claims a blocked row; no test of two finishes at once): `docs/queue/LEDGER-CMDS-REVIEW/findings.md`. START-WORKER-REVIEW done 12-16: no blocker; F1 (fired rows listed up to 30 min before not-before) in its status file. HOST-CMD-REVIEW done 12-16: PR 535 no blocker; M1 (an empty heartbeat line is taken at once) and two missing tests: `docs/queue/HOST-CMD-REVIEW/findings.md`. START-WORKER-FIX done 12-16: F1 and F2 closed on `claude/start-worker` 3132c5743 (PR 532), each tested and mutated; its review START-WORKER-FIX-REVIEW is next. START-WORKER-FIX-REVIEW done 12-16: F1 and F2 closed, nothing else changed, no blocker; m1 to m3 (two test gaps, one theory) in its status file. CMDS-FIX done 12-16 (100bfc58b). CMDS-FIX-REVIEW done 12-16: F1, F2, M1, M2 closed, nothing else changed, no blocker; `claude/host-cmd` merged into this branch `--no-ff` (PRs 531 and 535): `docs/queue/ledger.py` and `docs/queue/host.py` are here, not yet in the worker's procedure (WORKER-PROMPT). LINE-DOCS-RELEASE-REVIEW done 12-16: two blockers (open PRs 265, 404, 406, 409 dropped from every line doc), fixed on `claude/line-docs-release-review` 5779699b6, not merged; PR 539 waits on a fix review. WORKER-PROMPT done 12-16: the procedure and the worker prompt name `ledger.py` and `host.py`, checked on a throwaway origin; draft PR 541 into this branch, its review WORKER-PROMPT-REVIEW is next. WORKER-PROMPT-REVIEW done 12-16: one blocker (B1: the prompt's `HOST_WAIT_SECONDS=1800` lets a waiting row's lab-host hold go stale, shown on a throwaway origin), m1 minor; not merged; WORKER-PROMPT-FIX and its review appended: `docs/queue/WORKER-PROMPT-REVIEW/findings.md`. WORKER-PROMPT-FIX done 12-16: B1 closed in `host.py` (`wait` beats the hold at every poll; test fails on 3418e7b2d, mutated), m1 closed in the procedure (the gate log's ledger work tree, step by step); `claude/worker-prompt` 0cd7229bc, PR 541 updated, not merged; WORKER-PROMPT-FIX-REVIEW is next. WORKER-PROMPT-FIX-REVIEW done 12-16: B1 closed (the new test fails on 3418e7b2d and on two mutants), m1's steps run on a throwaway origin, nothing else changed, no blocker; `claude/worker-prompt` merged into this branch `--no-ff` (PR 541): the procedure names `ledger.py` and `host.py`; the coordinator applies `docs/queue/usage/worker-prompt.txt` to the worker task. FIRED-PROMPT-REVIEW done 12-16: no blocker, nothing changed; M1 (both prompts name `mcp__github__create_pull_request`, not offered to these sessions: fix both together), m1 (D's no-second-waiter clause dropped), m2 (procedure step 1's stale close date) in its status file.
   ROW-PLANS done 12-16: the worker's procedure step 6 makes the row's own plan (N2) the rule for brief writers and, where a brief has none, for the worker (`## Plan` in its status file); draft PR into this branch, ROW-PLANS-REVIEW next. ROW-PLANS-REVIEW done 12-16: no blocker, merged into this branch `--no-ff` (PR 548); m1 to m3 in its status file. STATUSLINE-CONTEXT-REVIEW done 12-16: no blocker, merged into this branch `--no-ff` at `f251e489e` (PR 551); m1 to m6 (none blocks) and a later conflict with `claude/worker-usage` on `week_report.py`: `docs/queue/STATUSLINE-CONTEXT-REVIEW/findings.md`; the owner's local check of the line is still owed.
   12-17 (the usage session): the live check passed and D's push trigger is removed; STRANDED-FIX-GUARD (a blocked review may not strand its own fix row) and START-SCHEDULE (`start-worker` every 30 minutes, then D's timer goes) queued with their reviews. START-SCHEDULE done 12-17: draft PR 566 into `main` (schedule at :07 and :37; left-out rows in the job summary; no row is left to the timer today); START-SCHEDULE-REVIEW next, then the owner's merge and first-run check (`docs/worker-start.md` §Owner step 5).
   GATE-NO-DAEMON-REVIEW done 12-16: no blocker; PR 552 (the procedure's line) merged into this branch `--no-ff` at `e90a795bb`; PR 553 (the gate) left for the release coordinator; m1 (whether "installs" covers README's setup) in its status file.
7. `docs/queue-release-fixes-2026-12-18.md`, closes 2026-12-23 23:59 UTC: fixes on the V0 release from the owner's use of the demo (the owner, 12-18); each review merges into `claude/release-v0`, nothing into `main`; nothing on the lab host.
8. `docs/queue-deploy-2026-12-18.md`, closes 2026-12-23 23:59 UTC: fixes from the first deploy (the owner, 12-18), kept by the deploy session; merges into `claude/release-v0`, one at a time with file 7's; nothing on the lab host.
9. `docs/queue-network-change-2026-12-20.md`, closes 2026-12-27 23:59 UTC: what a network change costs and what connection migration is worth; the browser client inside an app; from 12-21 the mechanisms, a theory and a lab tool for each empirical arm, the tools that split a switch's wait, and the design of a client that migrates. Three rows build lab tools; nothing runs on a device, nothing merges; nothing on the lab host.
10. `docs/queue-measure-2026-12-22.md`, closes 2026-12-29 23:59 UTC: measurements that decide something the theory leaves open (network change, the local link, transports), telemetry as product code, and skeptics on what each piece of complexity earns; emulators and CI runners for behaviour, never for a phone's times; nothing on the lab host or a phone.
   OPEN-PRS-AFTER-GATHER-13 done 12-27: of 400 open PRs, 160 close now, 45 once 999 is merged, 57 the app's, 138 kept with a next step; two forgotten (886, 936: no reader gain); STUDY-PAGES-GATHER and its review appended for fifteen cited study pages: `docs/queue/OPEN-PRS-AFTER-GATHER-13/table.md`.
   OPEN-PRS-AFTER-GATHER-13-FIX done 12-27: the table rewritten in place at 406 open PRs: 157 close now, 45 once 999 is merged (by a merge commit), 147 kept, each with a step and an owner; 739, 744, 775 kept until #785 is decided; eleven inside gather 14 (1044) close once it is merged; its review is next.
   OPEN-PRS-AFTER-GATHER-13-FIX-REVIEW done 12-27: B1 and B2 closed, only the named lines changed, the old classifier's mutant puts 739, 744, 775 back; no blocker; m1 (seven keeps with no owner) for the gathering row: `docs/queue/OPEN-PRS-AFTER-GATHER-13-FIX-REVIEW/findings.md`.
   OPEN-PRS-NOTHING-LOST-2 done 12-25: of 49 open PRs 400 to 599, one forgotten (480, the lossy-HTJ2K phone cell, in neither phone page; lab, no row); 522 (TCP idle setting) and 513 (naming B2) wait on the owner but are off `TO-DECIDE-12-24.md`; eight study pages only on their branches: `docs/queue/OPEN-PRS-NOTHING-LOST-2/table.md`.
   OPEN-PRS-NOTHING-LOST-3 done 12-25: of 73 open PRs below 400, none forgotten (the reviewed product fixes, 337, 345, 349, 376, 378, are in the release, rewritten); three studies the release cites by branch but does not hold: 397 (13 mobile-decode pages), 388 (the reports' second run and verdict), 389 (§10, the 8-bit rounding); 368 waits on the owner: `docs/queue/OPEN-PRS-NOTHING-LOST-3/table.md`.
   OPEN-PRS-NOTHING-LOST-1 done 12-25: of 150 open PRs from 600 up, four reviewed and in no batch (858, 861, 862, 869); RELEASE-GATHER-8 appended for 861, 862, 869: `docs/queue/OPEN-PRS-NOTHING-LOST-1/table.md`.
   CHOICES-OWED-A-MEASUREMENT done 12-25: `docs/queue/CHOICES-OWED-A-MEASUREMENT/page.md`, items 8, 9, 10, 12, 13, 17, 31 read at `9c7399ff8`, nothing run: four answered by theory (throttle keep; range pass and deferred GL start removable; `end_stream` has no reason left); sitting C's image predates PR 803; the initial-window flag's 12 000 is Cubic's (`bbr` starts at 240 000); four rows appended (SITTING-C-IMAGE-AFTER-BOUND-FIX, INITIAL-WINDOW-WORDS-UNDER-BBR, KEEP-ALIVE-IDLE-CELL, DISK-READERS-FORCED-ON-RUNNERS), each with its review.
   CHOICES-OWED-A-MEASUREMENT-REVIEW done 12-25: every quoted line and quinn constant rechecked, holding; blocker B1: Chromium pings every 15 s (the idle-sessions ADR), so a long read does not close its session and KEEP-ALIVE-IDLE-CELL's off arm is predicted not to redial; the native client does not ping. KEEP-ALIVE-IDLE-CELL-FIX and its review appended; m1–m4 for the closing row: `docs/queue/CHOICES-OWED-A-MEASUREMENT-REVIEW/findings.md`.
   SITTING-C-IMAGE-AFTER-BOUND-FIX done 12-25: sitting C's server is B13, the release's own `image.yml` run 51819942493 at `9c7399ff8` (holds PR 803), no new build; `PHONE-SHORT-SITTING/page.md` §Sitting C and §Builds and the sheet's §C re-pushed, B5 kept for sittings 2–4 (`bbr` only); the review is next.
   SITTING-C-IMAGE-AFTER-BOUND-FIX-REVIEW done 12-25: no blocker; B13's commit holds PR 803, the run's logs, the registry's index and configs and the amd64 binary agree, nothing else of §Sitting C changed; m1 (the host's `.Id` check may print the index digest under the containerd store, theory) in its status file.
   PHONE-SITTING-C-RESTATED done 12-26: `docs/queue/PHONE-SITTING-C.md` replaces §Sitting C (marked so, kept): `cubic-restart` alone, mobile then Wi-Fi, the three facts of `links-and-needs.md`, about 60 min, 1.4 GB; the candidate is no arm (its skips are read from Cubic's loss trace); facts 2 and 3 need B14 from SITTING-C-TOOLS (appended); the review is next.
   PHONE-SITTING-C-RESTATED-FIX done 12-26 (ledger `793ace745`, `0d4f8a311`); its review done 12-26: B1, B2 closed, no blocker; M1 (on mobile every quiet sample follows a radio wake) and M2–M4 for the gathering row, M1 before the sitting: `docs/queue/PHONE-SITTING-C-RESTATED-FIX-REVIEW/findings.md`.
   WHAT-STAYS-LIST done 12-25: `docs/queue/what-stays-list.md`, the living list of second ways and unused pieces, 44 lines (32 yours to decide with a recommendation, 12 already decided with the owner's words), checked against `claude/release-v0` with PR 854 in (`7a6c9b467`); a row that finds a second way adds a line there; nothing removed.
   TO-DECIDE-12-24 done 12-24: `docs/queue/TO-DECIDE-12-24.md` §Page, ten decisions (first: merge PR 789 then PR 816 into `claude/release-v0`), the done rows a line each, APP-CLIENT-COST-EMULATED blocked on a refused PR create, three rows running.
   PHONE-OWED-CELLS done 12-23: `docs/queue/PHONE-OWED-CELLS/page.md`, nine phone-owed entries sorted, nothing run: add Q14's §23.2 cells (energy cell D after, if its speed holds), cell 1's static form (R135) and a screen-lock cell (R122, its driver a build) as one short sitting D, about 85–115 min, 0 GB; R93/N72 already in sitting C; R138, R157, R136, R73 no cell; R120 needs an iPhone.
   PHONE-OWED-CELLS-REVIEW done 12-23: no blocker; quotes and sums hold; M1 (R122's 60 s hold sits on the 60 s idle timeout: add one of 120–180 s, the rule in seconds) and M2 (D14's WebGPU phone stage is built and pre-registered, missed; Q31, N45, C12, C49, R1, R2, R13 placed) for PHONE-SITTING-3-SHEET; m1 to m5: `docs/queue/PHONE-OWED-CELLS-REVIEW/findings.md`.
   PHONE-SITTING-3-SHEET done 12-23: `docs/queue/PHONE-SITTING-3-SHEET/page.md`, nothing run: six short sittings in order (R the release over mobile, C controllers, H HTTP/3 fill, D decode on Wi-Fi, P probe, N native), about 7–8 h, 6.5 GB; 18.6 GB with the still-owed 2, 4, 5 and one rerun, of 24.5 GB left; owner decisions listed last on the page.
   PHONE-SITTING-3-SHEET-FIX done 12-23: the page corrected in place: the lab page's 1.6–2.7 s no longer given as a reader's wait (the viewer's 12-22 rows instead), D before H; D's §23.2 on battery (adb over Wi-Fi); 18.8 GB of 24.5 left; PHONE-ROWS-READER and its review appended for N's rows. PHONE-SITTING-3-SHEET-FIX-REVIEW is next. PHONE-SITTING-3-SHEET-FIX-REVIEW done 12-23: B1, B2, M1 closed, nothing else changed, no blocker; m1 to m4 (wording) for the gathering row: `docs/queue/PHONE-SITTING-3-SHEET-FIX-REVIEW/review.md`.
   PHONE-SITTING-3-SHEET-REVIEW done 12-23: B1 (H ordered on the lab page's 1.6–2.7 s, not sitting 1's viewer), B2 (§23.2 on the charger, not battery), M1 (no reader of `phone.py`'s rows); PHONE-SITTING-3-SHEET-FIX appended: `docs/queue/PHONE-SITTING-3-SHEET-REVIEW/findings.md`.
   RULED-OUT-RECHECK done 12-23: `docs/queue/RULED-OUT-RECHECK/page.md`, 537 options set aside (the list in its `areas/`): 309 hold, 187 unclear (mostly desktop or stand-in fixtures), 40 no longer hold; four rows and their reviews appended (RULED-OUT-CORRECTIONS, DATA-CHANNEL-SWITCH, QUIC-PART-LEVERS, PHONE-OWED-CELLS); the frame for option studies is the owner's to adopt.
   COMPLEXITY-BUILD done 12-22: `docs/queue/COMPLEXITY-BUILD/page.md`, 9 full rows, nothing edited; the nightly timing job has timed nothing since 11-04 (its branch stopped), io_uring's deploy surface waits on P0, the dev image's arm64 push is 4 of the last 5 red image runs.
   SAFARI-SESSION-FIX-REVIEW done 12-22: B1 closed in place, the rerun's section pushed before run 50955671007, its rows the artifacts' and recomputed (macOS 15 stalls after 7 frames whatever their size), nothing else changed, no blocker; ready to merge: `claude/safari-session`, `f9b459403` (PR 607); n1, n2 in `docs/queue/SAFARI-SESSION-FIX-REVIEW/findings.md`.
   COMPLEXITY-SERVER done 12-22: `docs/queue/COMPLEXITY-SERVER/page.md` at `aa8e4958e`, 15 full rows, nothing edited; five cost and earn nothing in the product (the repeated-Initial patch, `bbr-bound`, the planner's `served` set, lab fields in product types, raw QUIC); the ring, four tile slots and the buffer pool wait on runs of settings that exist; nothing measured on a phone over cellular.
   COMPLEXITY-DECODE done 12-22: `docs/queue/COMPLEXITY-DECODE/page.md` at `aa8e4958e`, 15 full rows, nothing edited; three earn nothing for a reader (the paint settle shipped in the product, `painter.js`, an uncalled `valueAt`), the lossless-AV1 paths serve no series, and the read-back overlap measured +3.5 % slower at 1×; the ring, the pool on the AV1 view and WebCodecs-first lack a measurement on the real case; `'unsafe-eval'` in the CSP is the decoders' glue.
   COMPLEXITY-SUMMARY done 12-22: `docs/queue/COMPLEXITY-SUMMARY/page.md`, twelve candidates for the owner under the draft bar (six go with nothing lost to a reader; the race and lossless AV1 need a direction; the dav1d load change; io_uring, tile slots, cubic-restart, the resumable upload wait on a run), the defence's holds one line each; nothing edited.
   STAND-IN-AUDIT-REVIEW done 12-22: every quote, F1 and F2 hold; one blocker (B1: the ranking breaks the page's own rule, shipped defaults 5 and 6 below open 2 to 4), m1 to m5; STAND-IN-AUDIT-FIX and its review appended: `docs/queue/STAND-IN-AUDIT-REVIEW/findings.md`.
   GATHER-STUDIES-REVIEW done 12-22: PR 624 at `55da266aa`, every merge at its reviewed commit, no `server/src` or `ingest/` change, CI green; no blocker, not merged; ready to merge: `claude/release-gather-studies`, `55da266aa`; m1 (#595/#598's owed owner read gone from `release.md`), m2 (switch-client's tests not in the gate, one timing flake), m3 in `docs/queue/GATHER-STUDIES-REVIEW/findings.md`; #603 left out for the owner.
   PHONE-SHORT-SITTING-REVIEW done 12-22: no blocker; the page's arithmetic recomputed, its quotes found at their pins, the native cut keeps every applied rule of §5.3; 12 of 13 mutants killed; ready to merge: `claude/phone-short-sitting`, `524e57ed0` (PR 627); m1 (the CLI's `--conditions`/`--arms` wiring untested), m2, m3, n1 in `docs/queue/PHONE-SHORT-SITTING-REVIEW/findings.md`.
   WIRE-ASKS-TRIM-FIX-REVIEW done 12-23: B1, m1, m2, n1, n2 and the fix's own F1 closed, nothing else changed, CI's whole gate green at the tip (run 51211258498, attempt 2), no blocker; ready to merge: `claude/wire-asks-trim`, `e78d86b0d` (PR 687). m1 (a port race in `crafted.mjs`, release-v0's) has its fix row CRAFTED-PORT-RACE; `claude/release-v0`'s own tip is red on `docs/lines/release.md`'s size (run 51208511734): `docs/queue/WIRE-ASKS-TRIM-FIX-REVIEW/findings.md`.
   PHONE-PLAN-NATIVE done 12-24: `docs/queue/PHONE-PLAN-NATIVE/page.md`, nothing run: the 12-23 order rewritten for the native direction, long sittings A (the page in an app, Wi-Fi), B (the network change, cell S's *nearby* repaired with frames owed at the loss), C, then the browser-only R and V; H and sitting 6 dropped; about 6.7 GB for A–C; five build rows and their reviews appended.
   PHONE-PLAN-NATIVE-REVIEW done 12-24: two blockers, B1 (the repaired cell's `t` ≤ 0.67 s lets the window land before the loss in 9 of 10 of cell S's opens, and its check reads the command, not the loss) and B2 (A3 has no bound that rules a route out and voids a kill); M1–M5; PHONE-PLAN-NATIVE-FIX and its review appended, three build briefs amended: `docs/queue/PHONE-PLAN-NATIVE-REVIEW/findings.md`.
   PHONE-PLAN-NATIVE-FIX-REVIEW done 12-24: one blocker, B1 (the void rule `held = window` counts frames decoded, not arrived; the page restates a design other than PHONE-SWITCH-FRAMES-OWED's pushed one), M1, m1–m3; the rest closed and the totals hold; PHONE-PLAN-NATIVE-FIX-2 and its review appended: `docs/queue/PHONE-PLAN-NATIVE-FIX-REVIEW/findings.md`.
11. `docs/queue-list-2026-12-30.md`, closes 2027-01-31 23:59 UTC: the ordered list only, by its own session (the owner, 12-30): the spec is `docs/queue/LIST-DESIGN/page.md`, draft 12; what the first build lost and its two gains apart (done), then the build on `claude/ordered-list`, off by default, and its trial against today. Nothing merged.
12. `docs/queue-migration-2026-12-30.md`, closes 2027-01-08 23:59 UTC: a small lab test that shows a quinn connection migrating without `rebind` (the owner, 12-30), with its controls, and its review. Nothing merged, no device.
    *12-31: every row done and reviewed, both PRs drafts, CI green, waiting for the owner's read:* PR 1104 (`c12bea52c2`, the test) and PR 1105 (`901b19d2b4`, holds it; `docs/transport/evidence/migration-by-the-system.md`). The owner's words, not a decision: with the old network off, sending something is probably the only guarantee that the connection moves and so survives. Open, to evaluate (§8 there): how soon the native client sends after a change. Its 15 s PING, if the first packets on the new network are lost, could take about 33 s (*derived*, not run), past the 30 s idle limit; at 1.5 s it took 3.1–6.0 s (105 lab runs).
   LIST-ONLY-MESSAGE-FIX done 12-30: `docs/queue/LIST-ONLY-MESSAGE/page.md` corrected in place for B1 and m1–m3 of its review (the page keeps `landedHere` for `forget`; the exact decoder's loss; the transport contract and telemetry wrapper; `forget` as `again` restored under a rule); its blind review LIST-ONLY-MESSAGE-FIX-REVIEW is next.
   LIST-ONLY-MESSAGE-FIX-REVIEW done 12-30: holds; B1 and m1–m3 closed against the code at `36a13101a6`, nothing else on the page changed, no blocker; n1 (a line range one too wide) in `docs/queue/LIST-ONLY-MESSAGE-FIX-REVIEW/findings.md`. The proposal C′ waits on the owner.
   LIST-MESSAGES-UNDER-OVERLOAD-FIX-REVIEW done 12-30: holds; B1 closed by `way.diff` (the newest list beside a full channel): the asserting probe fails on `36a13101a6` and on `probe.diff` alone (35 first), passes with the way (95 first, 18 of 18); five mutants killed, 225 tests pass; m1–m3 closed; n1, n2 (wording) in `docs/queue/LIST-MESSAGES-UNDER-OVERLOAD-FIX-REVIEW/findings.md`. ORDERED-LIST-LIMITS-BUILD builds `way.diff`.
   LIST-SIMPLEST-SERVER-FIX-REVIEW done 12-31: holds; B1 and m1–m7 closed against `claude/ordered-list` `2b7c5af0da`, the rows and RFC 9000, line counts redone by function, nothing else on the page changed, no blocker; n1 (3a's TURN-CLOCK twice is way 7's too) in `docs/queue/LIST-SIMPLEST-SERVER-FIX-REVIEW/findings.md`.
   LIST-LIMIT-AND-CONTROLLER done 12-31: W never lengthens a queue the controller keeps short (in flight is min(C, W − U)); it caps Cubic's at (W − R m) ÷ R, seconds below 100 Mbit/s; W holds quinn's BBR in Startup, whose window then grows without end (read, model): BBR-HELD-STARTUP-FIX and its review appended; proposed W fixed at 4 MiB and the promise reworded; `docs/queue/LIST-LIMIT-AND-CONTROLLER/page.md`.
   LIST-NEVER-TWICE done 12-31: `docs/queue/LIST-NEVER-TWICE/page.md`, nothing built: both promises need the page to say one thing more than its lists; proposed `forget` with a bit per frame written for the connection (A), or no field and a new connection for a frame landed here and needed again (B, ≈ 0.16 to 0.87 s each time); every order of events checked (`check/orders.py`), each fault put back caught; LIST-SIMPLEST-SERVER §2.1 way 6 corrected (never, not a wait).
   LIST-NEVER-TWICE-REVIEW done 12-31: two blockers, each a rule of the page: a frame cut on its way is never sent again under A or B (it must count as had), and `forget` goes once per letting go, else twice; the reruns match; LIST-NEVER-TWICE-FIX and its review appended, ORDERED-LIST-ONLY-BUILD waits on them: `docs/queue/LIST-NEVER-TWICE-REVIEW/findings.md`.
   LIST-NEVER-TWICE-FIX done 12-31: B1 (a frame cut on its way counts as had: A forgets it, B re-dials) and B2 (7′'s page keeps the frames let go and names each once, in the first list that wants it) and m1–m3 in `docs/queue/LIST-NEVER-TWICE/page.md` and `check/`; with `CUT=1` 7′ holds (36 085; wider 575 871), R holds (10 619; 57 049), 6 now finds never (no rule for a cut, not proposed); both mistakes put back are caught; LIST-NEVER-TWICE-FIX-REVIEW is next.
   LIST-NEVER-TWICE-FIX-REVIEW done 12-31: holds; `results.txt` and `results-wider.txt` rerun with `CUT=1` byte-identical, B1's and B2's faults caught, A 15 lines, B 7, nothing else changed; three wording minors in rows not proposed: `docs/queue/LIST-NEVER-TWICE-FIX-REVIEW/findings.md`.
   LIST-LIMIT-AND-CONTROLLER-REVIEW done 12-31: fix rows; B1: in the page's own model quinn's BBR is never held in Startup (ProbeRtt at its first acknowledgement, then ProbeBw on every link named) and its window grows through `max_ack_height` over a halved bandwidth estimate, with W or without, so BBR-HELD-STARTUP-FIX's premise fails (a note under its brief); the regions, sources and rows hold (rows reproduce byte for byte); LIST-LIMIT-AND-CONTROLLER-FIX and its review appended, ORDERED-LIST-ONLY-BUILD re-pointed: `docs/queue/LIST-LIMIT-AND-CONTROLLER-REVIEW/findings.md`.
   LIST-LIMIT-AND-CONTROLLER-FIX done 12-31: B1 and m1–m5 closed in place on `docs/queue/LIST-LIMIT-AND-CONTROLLER/page.md`, with BBR's mode traced per run (`bbr-modes.patch`, `modes.tsv`, `modes.txt`; the 416 rows unmoved): held Startup shown on 1 of 80 BBR session-runs (two sessions on slow-deep, 2 MiB); elsewhere ProbeBw or Drain, the window gain × BDP + `max_ack_height` over an estimate of R ÷ k (quinn's per-packet ack rate, read), with W or without; BBR-HELD-STARTUP-FIX's premise replaced (its patch, PR 1107, moves that one run), its review re-pointed, BBR-BANDWIDTH-SAMPLE-FIX and its review appended; W stays fixed at 4 MiB.
   LIST-LIMIT-AND-CONTROLLER-FIX-REVIEW blocked 12-31, for the owner: the trace reproduces byte for byte, m1–m5 closed, held Startup shown on the one run; F1: "W is the only working limit on quinn's BBR on all eight links" is false on slow-shallow, mid-short (every W), slow-deep (4 MiB, 10 MB) and mid-deep (10 MB), where losses bind and the rows are the same without W; wording fix proposed, the proposal (W 4 MiB) unmoved: `docs/queue/LIST-LIMIT-AND-CONTROLLER-FIX-REVIEW/findings.md`.
13. `docs/queue-large-series-2027-01-02.md`, closes 2027-01-31 23:59 UTC: series of several GB, the target: what grows, synthetic fixtures, the whole product run on them, a plan. Nothing merged.

A new queue file is added here, not to the workers' prompts.

**Leaner workers, since 2026-12-12 (the owner: cut waste, never checks).** `due.py` lists only rows a worker can take
(start within 30 min, named prerequisites done, not running; `--all` lists every row not done). Workers D and E read a queue
file down to its Rows heading plus their own row and brief, wait on a long job at most every 30 minutes, end without watching
a PR they open, and carry no Claude Docs connector. Reviews, fix loops and models are unchanged.

**Workers start on events, since 2026-12-10 (the owner's word); through GitHub Actions since 2026-12-17.** A push to
`claude/work-ledger` that changes a `docs/queue-*.md` file (rows added, a fix loop's rows included) or
`docs/queue/DONE.log` (a row finished) runs `ledger-push`, then `start-worker` on `main` (`docs/worker-start.md` there),
which fires the task "wt-pacs queue worker (fired)" once per ready row, at most 2 running; no session starts when no row
is ready. Worker D's GitHub push trigger was removed by the owner 12-17 after the live check passed (`docs/queue/usage/max-session.md`
on `claude/worker-usage`). D keeps its 04:15 timer: until START-SCHEDULE is merged and seen to start a row, it is the only
start for a row whose not-before passes with no push after it, a stalled row, a `(Fable)` row, or a needs cell naming no
row. Worker E only at 16:35, as a second fallback; B and C are off; the coordination check runs once a day, at 21:50.
Each firing runs `docs/queue/due.py` first (`docs/queue-2026-11-24.md` step 0).

**The pause ended at the 2026-12-08 04:00 UTC reset**, but no worker fired after it: the routines had been disabled together
at 12-07 18:40:59 UTC (all eight workers and the coordination check; the line written here then, "the routines stay
enabled", was wrong), and nothing enabled them again. Found 12-08 13:30. Since 12-08 14:20 UTC, **four workers run**
(D at :15, B at :25, E at :35, C at :45) and the coordination check: each idle firing re-reads the queue files, so four are
enough for what is left. The order until 12-09 23:59 is Amendment 27 of `docs/queue-2026-11-30.md`. The second account's
*wt-pacs transport worker* finished Amendment 26's rows (LAB-HOST-BUILD-REVIEW, 12-08 03:20) and is off.

## Resume 2027-01-02, the app routes

* They and everything native have their own cloud session: start at [`docs/queue/APP-ROUTES-BRIEF.md`](../queue/APP-ROUTES-BRIEF.md).

## Resume 2027-01-02, 12:00 UTC (the list and the large series go on in the cloud)

* **Start here**, then the spec `docs/queue/LIST-DESIGN/page.md` (draft 13), then queue files 11 and 13. The ordered list's local session is closed; its work, and the large series, go on in cloud sessions. Rows start by themselves once their needs are done.
* **Decided by the owner:** lists only, with the shallow QUIC send buffer, is the design and the two go in together; "the list alone" is not worked on. One ordered stream. No cap on lists. Finish what is written. One loss accepted: a jump while the window is still filling. *Wider* and *whole series* are gone. W at 6 MiB "for now" (01-01), before the trial
  found it 0.17 s slower than 2 MiB at c55; the branch still has 4 MiB. PR 1111 ("theory first" in `CLAUDE.md`) is merged.
* **Waits for the owner, on LIST-DECISION-PAGE once it is reviewed:** adopting lists only (PR 1110); `resend` (they lean to yes, and want RESEND-FINAL-EVALUATION first); W. They asked to see where the list is still worse than today, and why.
* **Not to merge:** PR 1113 (a restart from idle; its review found no gain). PR 1108 (BBR's rate sample) holds and waits for the controller goal. PR 1107 stays a draft.
* **Not for a cloud session:** phone runs, deployments, the December phone scripts (they wait for the next phone run).

## Resume 2026-12-30, 15:00 UTC (the ordered list has its own session)

* **The owner, 12-30:** one downloader is done and no longer a goal. A session works on the ordered list alone until its design is settled; the rest of the coordination continues in another after it. Start at `docs/queue/LIST-DESIGN/page.md`, draft 12, then queue file 11.
* **Frames sent twice during a fill:** the owner expects the list to solve it; its spec carries it as a promise (§2, *once*). A fix for today's messages is built, unreviewed and without a PR: `claude/fill-frames-twice-release`.
* **Both deploys are live** at `8f4e57e66`. Reviewed and not merged into `claude/release-v0`: PRs 1075, 1087, 1088, 1089, 1091; three conflict with the others, in documents.

## Resume 2026-12-28, 01:15 UTC (the release merged; its deploy under proof)

* **The owner, 01:00:** the deploy goes first again, without the ordered list. Merged into `claude/release-v0` at their word: PR 1060 (holds 999 and 1044), PR 1066 (holds 1065), and PR 1028's own eight commits, picked, since its branch also holds PR 959. Tip and commit to deploy: `8f4e57e668ca0df49b94e4e713a934fa57bd5bd0`. In PR 1060's merge a throwaway emulator's public key was taken out of one evidence log.
* **The controller:** started with `--congestion bbr-bound` (CONTROLLERS-SAME-START, reviewed: 8 of 64 readings lost, `bbr` 11, `cubic-restart` 24); the built-in default stays `bbr`, and PR 959 stays out.
* **Under proof:** `gate` and `image` on the commit; DEPLOY-BY-HAND-AGAIN, DEPLOY-BROWSERS-AGAIN, then DEPLOY-READY, whose notice tells the owner. The virtual machine stands in for the lab host, by the owner's word.
* **Not in it:** PR 1075, the client under its key, which a by-hand host could not serve yet (CLIENT-UNDER-ITS-KEY-BY-HAND); PR 1052, which conflicts with 1060 in code; the list (`docs/queue/LIST-DESIGN/page.md`, a draft that waits for the owner's two answers).

## Resume 2026-12-27, 15:10 UTC (the improvements end before the next deploy is tried)

The app's routes have their own session. Where this differs from the sections below, this one holds.

* **The owner, 12-27:** the project's improvements are finished first; the deploy's verification comes after them. DEPLOY-READY and the rows behind it stay waiting; the candidate `1a5f52324` is not the one to deploy.
* **The release, reviewed and unmerged:** PR 1060 (`954f735cd`, holds 999 and 1044), then 959, 1052 (conflicts with 1060 in `downloader.js` and `viewer.js`), 1066; the first window of 240 000 B under `cubic-restart` waits for the owner's word.
* **The ordered list:** the trial is done and reviewed (`list-under-cubic.md` §5: off on every link). *Corrected 19:50:* the cause given here at 15:10, a begun frame keeping its old rank, was one of three rules (**read**, `docs/queue/LIST-DESIGN/page.md` §5): every message also begins one more frame past the limit, and the newest
  list's farthest frame goes first, so near frames are overtaken in a plain forward scroll. The owner asked for the design stated first: that page is the draft; no build is queued until they agree.
* **Queued at the owner's word, 19:50:** CONTROLLERS-SAME-START (`bbr`, `bbr-bound`, `cubic-restart`, each from 240 000 B; the best two go to a short phone sitting) and CLIENT-UNDER-ITS-KEY (PR 502 on today's release).
* **Code left in a browser's cache after a deploy:** `no-cache` on the modules costs round trips at every open (`docs/client/evidence/stale-client-code.md`); the build key (PR 502) does not. The owner chose to go on with the key (CLIENT-UNDER-ITS-KEY).

## Resume 2026-12-26, 18:30 UTC (the release's four gathers are one merge; the list's losses before its build)

The app's routes have their own session and its own rows; this section is everything else.

* **The next deploy comes first (the owner, 18:30):** DEPLOY-CANDIDATE builds `claude/release-next` (PR 999, reviewed ready to merge at `f85ee6319`, with PR 959 on top) and its images; DEPLOY-LAB-HOST, DEPLOY-BY-HAND-PROOF and
  DEPLOY-BROWSERS try it; DEPLOY-READY gives the verdict and writes `docs/queue/DEPLOY-READY/notice.md`, whose push tells the owner. PR 999 is not merged by itself: `claude/release-v0` is to be moved, on the owner's word, to the very commit that was tried.
* **The release:** `claude/release-v0` is still `2c2fc1849`. PR 999 (`claude/release-gather-13`, `f85ee6319`) holds PRs 972, 975 and 994 whole (`git merge-base --is-ancestor`), so
  one merge brings the four; its last review passed at 18:35. PR 959 (`cubic-restart` the default) conflicts with it in three documents only: DEPLOY-CANDIDATE joins them on `claude/release-next`, RELEASE-NEXT-WHOLE
  runs them against today's release and writes the owner's page. Two defect hunts read what changed since `aa8e4958e`.
* **The list, tried for the same deploy (the owner, 18:50):** both losses' causes are close to known (their rows' Resume lines). LIST-IN-THE-PRODUCT-BRANCH builds it on the deploy's candidate behind one switch, off; LIST-UNDER-CUBIC tries it there with the
  proposal's stopping tests (default, by link only, or not in); DEPLOY-WITH-LIST makes the second candidate. The deploy does not wait for it; the default is the owner's word.
* **The controller:** its main cost is the deep queue of a mobile network; CUBIC-ON-A-DEEP-QUEUE looks for the smallest change, by theory.
* **Dispatch:** more than eight rows run, so the starter starts nothing; the six ready rows were fired by hand once. Until 23:40 UTC only the rows of the deploy and of its list run, by the hourly workers and the starter; from then four hourly workers and the remote coordinator, no local session
  (`docs/queue/remote-coordinator.md` §Order is new).
* **Waits for the owner:** the default controller (PR 959), and `claude/release-v0` moved to the candidate; then the coordinator's log of 15:46, items 3 to 8.

## Resume 2026-12-26, 01:50 UTC (PR 912 merged; the controller and the whole list studied; cloud coordinators through the night)

* **Night:** scheduled cloud runs at 03:40, 06:40, 09:40, 12:40 and 15:40 UTC: `docs/queue/remote-coordinator.md`, log `docs/queue/remote-coordinator-log.md`. They merge nothing and change no default. They cannot fire rows: they put ready ones at the top of the Rows table,
  `start-worker` takes them in that order while fewer than 8 run, and two hourly workers (from 03:45 and 04:15 UTC) take the first ready row. This session watches nothing.
* **Release:** `claude/release-v0` `2c2fc1849` (PR 912 merged on the owner's word), images built; read `gate (product)` before naming it to anyone. `main` not moved.
* **Ready for the next gather:** PR 905 `bbb16a357` (one conflict, `docs/lines/release.md`), PR 911 `849cca0fb`, PR 915 `b3362d04d`, PR 903 `24f4441d7`,
  PR 902 `1c6651116` (docs), PR 844 `273c00677`, then PR 913 and PR 914 `0863c6284`. PR 857 when the native client needs it.
  Not ready: PR 916, 917, 918, 919 (fixed, their reviews due), PR 924 (FALLBACK-SWITCH-WITHOUT-TYPE-FIX).
* **The controller (the owner, 12-26: quinn's BBR as it is is not the product's):** the fixes of the studies (PRs 941, 939, 935; 950) → CONTROLLER-DECISION, whose first line names
  what the release starts with instead. The change of default is the owner's. Behind it: CONTROLLER-RELEASE-DEFAULT (a branch ready for the word), CONTROLLER-TESTS, CONTROLLER-CANDIDATE-IN-LAB, PHONE-SITTING-C-RESTATED; beside it REORDERING-ON-QUINN, LINKS-FROM-RECORDINGS.
  Sitting C waits for it; no phone time or port is asked before.
* **The list (the owner: the whole list at every gesture):** LIST-EVERY-GESTURE-THEORY, LIST-BOUNDED-TRIAL (its second set runs) → LIST-GESTURES-TRIAL → LIST-PROPOSAL → LIST-IN-THE-PRODUCT-BRANCH (unmerged), with today's messages beside it. Pausing a begun frame is allowed in the trial only.
* **Told to the owner and since corrected by the reviews, to say again with the fixes' numbers:** Cubic's jump at the cellular median is up to 914 ms, not 652; the newest ask first is far worse than today at a jump from rest (24 ticks against 1), so "2 against 5" holds only with asks owed.
* **Morning, first:** the log, then `docs/queue/CONTROLLER-AND-LIST-PAGE/page.md` (from 11:30 UTC), RELEASE-GATHER-11's PR.
* **Also queued:** SERVER-REFILL-WHEN-BUSY (nothing built unless needed), SERVER-CPUS-BY-LOAD, CLEAN-UPS-OF-THREE (the owner's yes to three; `--initial-window-bytes` waits for the controller).
* **Phone:** A3 and B1 done; B1 read in `docs/queue/SITTING-B1-READING/page.md` (recovery 1.55 s, not 56 ms). W3 waits for HOST-SERVES-THE-PROBE-PAGE.
* **Dispatch:** past eight running rows the starter starts nothing; ready rows are then fired by hand, once each.

## Resume 2026-12-24, 20:30 UTC (phones first; the native decision and the messages written out, theory first)

**Start here; it replaces the sections below where they differ.**
* **Release:** `claude/release-v0` = `2b7610d05`: PRs 820, 821, 822 and 824 merged at the owner's word (22:35), after 789, 816 and 795 (with 818). CI's gate and image are green at that commit. No host is updated.
* **Phones first, computers second (the owner, 12-24).** Several pages still say the opposite: DOCS-MOBILE-FIRST. The iPhone may be the most common phone: READERS-DEVICES.
* **The direction under study (the owner, 12-24, open to change):** the network part native; our page kept for the asking, the decoders and the paint, so that WebTransport can return when Safari and Chromium migrate it; no second transport for a reader with only a browser. Written out with its pros and cons: NATIVE-TRANSPORT-DECISION. Migration's benefits and noticing a change are kept apart.
* **Messages:** the owner proposes one ordered, capped list of frames a gesture, each replacing the last, the server keeping it as its queue. MESSAGES-BY-METRICS sets our metrics first, then judges it against today's and the built C+. `fill_ended` (PR 667) is off.
* **First pages back (21:15), all theory:** PR 823 (the decision; two blockers, its fix queued), PR 826 (the messages; three blockers, its fix queued), PR 825 (the readers' devices, under review), PR 824 (phones first; reviewed, ready). The phone plan's review found its new network cell would drop Wi-Fi too late; its fix is queued.
* **Added at the owner's word (21:15):** MESSAGES-LIST-OR-RANGES, APP-RESOURCES-THEORY, APP-ON-COMPUTERS (no browser there either), SIMPLIFY-AT-NATIVE. A network that blocks UDP is not a cost of native: the page's WebSocket fallback goes with the page.
* **Queued 22:30 at the owner's word:** APP-FEATURES-BY-ROUTE (every need of our web app against every app route; **it may decide the route**) and its probe, IOS-PAGE-THREADS, MIGRATION-WHOLE-ACCOUNT, SAFARI-MIGRATION-OFFICIAL. **Correction:** a port-only change keeps the server's speed since 12-21 (our patch); PR 823 says the opposite until its fix.
* **The phone:** long sittings are possible; *nearby*'s 10 of 10 across a Wi-Fi loss is not valid for a fill in flight. PHONE-PLAN-NATIVE reorders the sheet.
* **Nearby stays as released** (PR 799 not adopted). **The rule:** such a change is adopted only for a clear gain to the reader on real gestures that are not rare.
* **The owner, 12-25 00:30:** app routes with no link inside the app come first (APP-ROUTES-WITHOUT-LINK; the link stays a valid way); 0-RTT rests on its three server changes (ZERO-RTT-SERVER-COST builds them, not to merge); no question goes to Apple or WebKit; is threading one frame used at all? **No, only the lab** (LEFTOVERS-CENSUS looks for more of the kind; IOS-PAGE-THREADS-FIX held); a new list drops only frames not started, a started one finishes (LIST-UNHELD-TRIAL); no copies of branches to start the gate (GATE-ON-RELEASE-PRS). These five, ASK-AHEAD-TEST-TIMING and EXACT-OWN-FILE-REDIAL-TEST were fired by hand at 00:39.
* **The owner, 12-25 02:20:** PR 854 (RELEASE-GATHER-7) is merged into `claude/release-v0` once its CI is green and its review ends with no blocker: **yes**. A new design does not always replace the old way: generally one path remains, except where several are a product decision; what is found goes to the pending list `docs/queue/what-stays-list.md` (WHAT-STAYS-LIST), the owner says what stays. The removals (SIMPLIFY-NOW, LAB-FLAGS-OWNED, UNCALLED-CODE) wait: the owner first asked what each is for. Every channel in every app route, and other routes searched: the CHANNELS rows, APP-ROUTES-WIDE-SEARCH. Parked PRs: OPEN-PRS-NOTHING-LOST-1 to 3. Windows kept full to the morning without a limit hit.
* **Pace, 12-25 02:40:** session window 24 % (resets 06:10, then 11:10 UTC); **the week at 93 %**, resets 12-29 04:00, about 0.1 % a worker (878 workers since 12-22 04:00), so about 65 more. Eight at once fills a window to about 85 %: no hand starts past it. Rows for later windows need `WEEK-RESET done` (`docs/queue/WEEK-RESET.md`), written by the coordinating session once the week's reading allows. At 98 % of the week, move the `not before` of every unclaimed row past the reset, so that no worker is cut.
* **The owner, 12-25 01:10:** the one downloader and the wire messages may be merged **if their final checks are fine** (DOWNLOADER-FINAL-CHECK, WANTED-LIST-IN-PRODUCT, each with its review; the second builds nothing if LIST-UNHELD-TRIAL says no). They doubt our simplification studies, since unused pieces keep turning up: CODE-THE-PRODUCT-RUNS measures by coverage and lists every removal found and not done. They want the talk between page and native part avoided or shown necessary: PAGE-NATIVE-CHANNELS. The reviewed changes wait as one batch, RELEASE-GATHER-7. No session waits for another: PR 798 goes in with the batch; REPORT-ASKS-AGAIN's session has ended.
* **App routes have their own session since 12-25 13:00** (crd-app-rts): it writes the app rows, `docs/app` and `docs/lines/app.md`; since 13:45 also everything native: the native network part (PRs 823, 768, 788, 829, 834), moving against reconnecting, 0-RTT's use by a native client, WebKit inside an app. Not decided: whether to build any of it. The release, the messages, PR 857's code and the phone's sittings stay with the coordinating session. Six rows and their reviews queued 13:11 (gather the app pages; Arm decoding; the Rust plan against the browser's; Valdi; an iPhone by the minute and its kit; Swift screens), joined by APP-ORDER-AGAIN. WEEK-RESET is done: the week reads 6 %.
* **LEFTOVERS-CENSUS and APP-ROUTES-WITHOUT-LINK are done** (PRs 851, 848; reviews next). ASK-AHEAD-TEST-TIMING found a defect of the release: an ask leaves behind one packet of each fill stream not begun (54 packets, 74 KB, in the test); PR 852 fixes it by a 17-line patch.
* **The wait before connecting for lossless in its own file is gone** (PR 842, `92f58ab4d`): the page had the file's name already.
* **Ready to merge, waiting for the owner's word:** PR 825 (`f10a295e8`, the readers' devices). Not answered: PRs 796, 803, 805; the draft PR of `claude/app-client-cost`; SIMPLIFY-NOW (held); `docs/queue/TO-DECIDE-12-24.md`.
* **Blocked:** REPORT-ASKS-AGAIN (PR 798), on CI's gate alone: the worker's push of a `claude/release-*` mirror was refused; the owner is asked.
* **EXACT-OWN-FILE-BUILD** was due since 15:30 and never started (`scripts/start-worker-ready.py` on `main` does not read a name whose first part is one letter); fired by hand. The next gather carries the fix.

## Resume 2026-12-24, 02:15 UTC (PR 782 merged; the owner's thirteen points queued)

**Start here; it replaces the sections below where they differ.**
* **Release:** `claude/release-v0` = `8d8f81d40` (PR 782, merged at the owner's word, 01:59 UTC). The deploy session tries it on the lab host; the owner updates other hosts by hand after SAFARI-DRAWS-RELEASE and their word. `main` is still `65cebb8e4` and moves **by a PR**, after MAIN-BY-PR-CHECKS-FIX and the ruleset in PR 784. Releases gather in batches: RELEASE-GATHER-5 is the next.
* **The owner, 12-24:** the report endpoint in the server: yes (REPORTS-IN-SERVER-BUILD). *nearby* does not work correctly with little memory: they show it with the window made small (NEARBY-SMALL-WINDOW). One downloader with the exact frames **in their own file**, not one custom container (EXACT-IN-ITS-OWN-FILE). Messages: a frame asked again is always sent again; the list must be complete (MESSAGES-COMPLETE, before WANT-MESSAGE-TRIAL). How often the switch cases happen decides whether moving is worth it, and the order (SWITCHES-HOW-OFTEN, VISIT-RECORDS-SWITCHES). App routes judged on efficiency, reuse, risk, maintainers, security (APP-ROUTES-JUDGED).
* **Open with the owner:** reconnect or move first; the clock-at-start patch (first image about 0.2 s sooner, more bytes: BBR-START-UNDER-BOUND); the messages; two rules for `CLAUDE.md` (an option set aside names its goal and what brings it back; a new goal starts its survey from zero).
* **The night, set at 02:20 UTC:** every row is on the ledger; sixteen started by 02:21, past the starter's cap once, by hand. The Safari hand-off is released as a draft (SAFARI-BITMAP-HANDOFF); the release passed on the lab host, forward and back. New from the owner: the window's memory fixed at 256 MiB is an assumption, not data (VIEW-MEMORY-BY-DEVICE); the strip shows the window off its design at `g` 8 (NEARBY-STRIP-AGAINST-DESIGN). Two one-time cloud starts: RELEASE-GATHER-6 at 09:35 UTC, TO-DECIDE-12-24 at 11:20 UTC, whose page is where the owner's day begins.
* **Next for the coordinator:** read TO-DECIDE-12-24 and any blocked row; after these rows, the team's page on messages, switch cases and app routes.

## Resume 2026-12-23, 19:01 UTC (a deploy done by hand; the next release gathered)

**Start here; it replaces §12:50 below where they differ.**
* **Deployed elsewhere:** `f893d7743`, 18:58 UTC, with the by-hand setup (one server container, the host's nginx, visit reports kept); its facts are in the owner's private notes. `main` is still `65cebb8e4` and waits for the owner's word.
* **The next release:** RELEASE-GATHER-3 joins PR 766 (holds 759) and PR 746 (holds 743); the owner says the one yes after its review. The lab host is free, at its compose deploy of `f893d7743`.
* **The owner, 17:15 to 17:55:** deploys the owner does use what runs only, telemetry included; two guides: a public simple one for a machine with nothing (`deploy/NEW-MACHINE.md`, PR 769, sound, its fix queued) and the page for a host with its own nginx (`deploy/BY-HAND.md`, PR 758). Nothing the product does is left out of a guide without a reason. A smaller flow for agents comes after the owner's deploys show which steps are needed.
* **The coordinator coordinates:** a host's work belongs to the local deploy session.
* **Native, measured in emulation (NATIVE-FIRST-VERSION-TRIAL, reviewed):** a new connection before the old one dies stays in; on a sudden Wi-Fi loss, moving the connection led a reconnect by 0.10 to 0.37 s on a jump; one image held ahead was late in 2 of 12. NATIVE-NEW-CONNECTION-TRANSFER-FIX looks for why the new connection's first frame is slow before the owner chooses.
* **Waits for the owner:** `main`'s fast-forward; RELEASE-GATHER-3's merge; the clock-at-start patch of quinn (PR 744: no late start at two speeds on the rig), carried by us or sent upstream; move or resume by offset, after the row above; the messages, C or B (PR 763).

## Resume 2026-12-23, 12:50 UTC (the night read; the owner's words of midday; the window filled)

**Start here; it replaces §02:45 below where they differ.**
* **The release is where it was:** RELEASE-GATHERED stopped at its push of `19b9465fa` to `claude/release-v0`, refused by the worker's own permission check, and did not go round it. The fast-forward is asked of the owner; after it the row goes on from step (3). RELEASE-EMULATOR-CHECK and GATHER-READY-2 no longer wait for it: both start from `19b9465fa`. No later row is given a push to the release branch: the coordinator does that step.
* **The owner, 12:45:** WT-START-PROBE-RTT-FIX may be built and timed, lab only. The app trials are compared before any other Flutter trial, and **theory leads**: each way characterized in one frame, a trial entering only as "shown possible" (APP-TRIALS-COMPARED, brief rewritten; the team's presentation follows the same frame). On Apple devices the two latest major versions are assumed (APPLE-VERSIONS-FLOOR). No Apple device is available, so Safari's 15 s hold is read in WebKit's source (SAFARI-HOLD-SOURCE). The deployment is to be made simpler, with fewer pieces: explained first, then DEPLOY-FROM-ZERO. High priority work starts at once when a window is underused.
* **Corrected:** the web view with no socket was shown on iOS too (the app's scheme, simulator, iOS 18.6 and 26.2), not on Android only; what iOS lacks is a network change, which the simulator cannot give. The start-up guard is no longer the owner's question: `19b9465fa` holds PR 665, which removed it.
* **A gap found:** no trial ran the shipped viewer in a web view on its own WebTransport, the way with the least new code: WEB-VIEW-OWN-TRANSPORT.
* **The owner, 13:45:** the release moves by a merged PR, not by a push: PR 741 (`claude/release-gather-2` `9b067f95b`, reviewed, green, holds `19b9465fa`), a merge commit, never a squash; after it the lab host is deployed at that commit. In an app the transport is native; the web view's own HTTP/3 stays a browser's route. nginx stays, two programs (DEPLOY-TWO-PROGRAMS). No investment in *on demand* now (PR 702 parked; it comes back when *on demand* is a goal). No exact downloader is worth more than pausing it: ONE-CONNECTION-TRIAL.
* **The owner, 15:00:** PR 741 merged at their word: `claude/release-v0` is `987a442d2` (RELEASE-LAB-HOST tries it; `main` waits for RELEASE-EMULATOR-CHECK and the owner). **The first native version reconnects and does not move its connection:** a new connection opened before the old one dies where the system gives time, *nearby* held ahead for the rest; moving is deferred with what brings it back (NATIVE-FIRST-VERSION). The WebSocket on BBR is the baseline for the native transport's server load, memory included (NATIVE-LOAD-BASELINE). Two programs becomes an ADR (DECISIONS-WITH-A-HOME). A host holds only what runs, by hand if its owner prefers (HOST-BY-HAND-GUIDE). One downloader is wanted for its simplicity, a delay to the frames behind the exact one accepted, and a shorter exact wait may be worth more (EXACT-ONE-DOWNLOADER-THEORY). Two app ways were missing from the study (APP-ENGINE-AND-MESSAGES).
* **The owner, 16:15:** reconnect first or move first is **open again**: it turns on how often the cases only a reconnect serves really happen (SWITCH-CASES-WEIGHED). No iPhone way may be missing (IPHONE-WAYS-COMPLETE). The exact downloader's work does not enter the release yet; a simpler design comes before its trial (ONE-DOWNLOADER-DESIGN). The team is to agree on the client's messages (IDEAL-PROTOCOL). A deploy elsewhere is wanted by 17:15 UTC: `d38be878b` is tried first (LAB-HOST-EARLIER), since `987a442d2` has no images and the Wi-Fi fault. PR 748 merged at the owner's word, 16:25: `claude/release-v0` is `f893d7743`, which RELEASE-LAB-HOST tries first.
* **Waits for the owner (before 13:45; the release's push is replaced by PR 741, PR 702 is parked):** the release's push; an exact frame that pauses the download (PR 694, 695); on demand's slices from the kept copies (PR 702); .NET MAUI's trial; the `CLAUDE.md` rule, after NEW-GOAL-RULE-TEST; when this workstation may be idle for the disk runs.

## Resume 2026-12-23, 02:45 UTC (the release gathered and queued for the lab host; the app as a new goal; close of the day's session)

**Start here; it replaces §13:00 below where they differ.** First: `git fetch`, `python3 -I docs/queue/due.py origin/claude/work-ledger --all`, and the Results of what DONE.log lists after 02:40.
* **The release.** `claude/release-v0` = `d38be878b` (its gate green, images published). Next is `19b9465fa` on `claude/release-next`: PR 679 with the test fix PR 699. RELEASE-GATHERED forwards the release to it once FLAKY-CHECKS-FIX-REVIEW passes and its gate is green, tries it on the lab host and writes what a deploy needs. Blocked or failed: read its status file; `d38be878b` is the fallback. `main` (`65cebb8e4`) and any deploy elsewhere wait for the owner's word, after a visit on a phone over mobile data.
* **Pace (the owner):** by the 5 h session window, each kept full without reaching its limit; about 110 workers fill one (a rough estimate). Windows from 03:10, 08:10 and 13:10 UTC. The starter's 30-minute timer really fires every 4 to 8 hours (read from its runs, 12-23), so rows start on ledger pushes, on worker D's 04:15, and on two one-time tasks at 08:20 and 13:20 UTC of 12-23 that change the line "Starter woken" of that file. The rows of `docs/queue-measure-2026-12-22.md` are stocked for the first two; the third is thin: add rows on the night's results.
* **A new goal starts from zero (the owner).** The app that goes on across a network change has its own page, `docs/app/README.md` (APP-OPTIONS); earlier native findings enter only re-read for it. All routes are tried, not only read: React Native, Flutter, Compose, and a web view with no socket inside the phone; then APP-TRIALS-COMPARED. Labels of options are no ranking.
* **Network change:** reconnecting and moving, each at its best, after the loss, on the signal or before it: SWITCH-BEST-DESIGNS; drops in Chrome and Firefox beside Safari: SHORT-DROPS. Corrected: Safari's session ends at a short drop only if the page sends during it (12 of 12), and survives if quiet (12 of 12). The 0.2 to 0.56 s for a move is a floor from one phone.
* **Transport by link:** "no rule earns its code" is open again: a second cell (a jittery enterprise Wi-Fi form, unbalanced) has the WebSocket 16 % ahead; TRANSPORT-BY-LINK-FIX-REVIEW. WebTransport's late start is found: BBR enters its round-trip probe at the first acknowledgement (theory (e), 15 of 16 slow visits, 0 of 4 fast). The collapse behind the lab's rate limiter is probably the limiter dropping bundled sends: POLICER-BUNDLES.
* **Waits for the owner, each measured:** (1) WT-START-PROBE-RTT-FIX, held: build and time the one-line controller patch, yes or no (recommended: yes, lab only until it is measured); (2) an exact frame asked during a download pauses it and cancels what is on its way: 0.8 to 1.3 s sooner on bad links, 4.5 MB sent twice a press (PR 694, 695); (3) on demand, the slices around the reader decoded from the kept copies: 95 % of a fast scroll drawn against 52 %, for 128 MiB (PR 702, its review to come);
  (4) the fill over HTTP/3 `GET` on Android, which moved at 20 of 20 emulated switches where WebTransport died at 20 of 20 (PR 701): first a phone cell, FETCH-FILL-PHONE-TOOLS makes it ready; (5) the project rule for `CLAUDE.md`: four lines, tested on 46 cases (prevents 35 against §4's 10), `docs/queue/NEW-GOAL-RULE-TEST/page.md` §4; (6) .NET MAUI in APP-OPTIONS; (7) when this workstation may be idle for the disk runs. Older: the jump variant, `bbr-delivered`, idle decoders, #638.
* **Dates:** Tuesday 2026-12-29, the first removal of merged branches (`docs/queue/remove_branches.py`); this queue file closes the same day.

## Resume 2026-12-22, 13:00 UTC (the night's queue done; six follow-ups queued)

**Start here; it replaces §00:30 below where they differ.**
* **Done and reviewed overnight:** every row of `docs/queue-measure-2026-12-22.md` opened at 00:05; read each status file's Result.
  Nothing merged. GATHER-PRODUCT and GATHER-STUDIES put what is ready on two branches for one word each.
* **Queued 12:59:** JUMP-WAIT, then KEEP-AHEAD-DEPTH (the owner's question on *nearby*'s K); the two gathers; PHONE-SHORT-SITTING; EMULATOR-DATA-OFF; WEBSOCKET-FALLBACK-DESIGN.
* **Queued 14:40 (the owner's reading of the night's results):** SENT-BYTES, FAST-LINK-DESIGN, HTTP3-SWITCH-EMULATED, NATIVE-HARNESS-CLOSE-FIX, STAND-IN-AUDIT.
  PHONE-SHORT-SITTING corrected: several sittings by importance, 25 GB in all, native, decode and HTTP/3 kept.
* **PR 623 (15:23), 624 (16:29) and 627 (17:19) merged by the owner's word**: `claude/release-v0` = `524e57ed0`, each gate green on its branch before the merge. **The image run failed at all three**, at the step that pushes the prod images, on either platform; the images build. IMAGE-PUSH-RETRY is queued; until it is in, no image of the tip is published and the dev image is unproven.
* **The owner's words, 17:15:** the WebSocket fallback replaces the race (WEBSOCKET-FALLBACK); no phone run for lossless AV1, its code to the lab (AV1-LOSSLESS-TO-LAB); more data on the disk readers across machines, against simpler ones (DISK-READERS-PLAN; its runs on the hosts are the coordinator's to schedule). Asked, not answered: items 5 and 7 of COMPLEXITY-SUMMARY; `bbr-bound` or a fixed pacer as default, once SENT-BYTES-FIX reports (the owner leans yes, wants the cause explained first).
* **The owner's words, 22:00:** items 5 and 7 of COMPLEXITY-SUMMARY go (GATE-LAB-ASIDE, QUIC-PATCH-OUT). Investigations: one downloader (ONE-DOWNLOADER), the messages and interfaces in use (SURFACE-CENSUS), React Native, Compose Multiplatform, Flutter and WebKit as routes (APP-FRAMEWORKS), a WebSocket on a wired link (FAST-LINK-RUN, TRANSPORT-BY-LINK), Safari across a network change (APPLE-NETWORK-CHANGE), the video element's buffer (ELEMENT-BUFFER-CONTROL), the paths set aside for the next release (NEXT-PATHS), what fills first at scale (DISK-FILLS-FIRST).
* **State 22:05:** the cwnd-following send window is **not adopted** (a far ask 58 % slower on one link: WINDOW-HELD-CAUSE); `bbr-delivered` sends 0.6 of `bbr`'s bytes at 150 ms with the fill tied, opt-in, a test fix owed; IMAGE-PUSH-RETRY is ready (PR 644), the registry's "unknown blob" its cause; the reviewed fixes are gathered by GATHER-FIXES for one word. Phone sitting 1 started 22:06 by a local run session. The disk readers' hosts runs wait for a quiet workstation.
* **State 22:12:** all rows of 22:05 that are ready were started, eleven by hand past the cap. Owed: a merge word on PR 644 (`2e57ee97a`, reviewed, fast-forward onto `524e57ed0`); a quiet workstation for the disk runs.
* **The owner, 12-23 00:26:** reviewed PRs may be merged into `claude/release-v0` when they are ready (never `main`; a choice of behaviour or default is still asked). **State 00:30:** #644 merged, tip `2e57ee97a`; next is #679 (GATHER-FIXES) when GATHER-FIXES-FIX-REVIEW passes. New rows RULED-OUT-RECHECK, APP-OPTIONS, VIEWER-IN-APP-SHELL, TCP-CONTROLLERS; TRANSPORT-BY-LINK widened to native.
* **State 01:20:** phone sitting 1 ran (cell S 20 of 20; the WebSocket checks void by the probe's fault: PROBE-LOOPBACK-FIX); the lab host is at `0318beb2d`, free. The image of `2e57ee97a` is published; the release's gate is red there on `docs/lines/release.md`'s size only: RELEASE-LINE-SIZE-FIX (PR 693) first, then #679 once its review and FLAKY-CHECKS-FIX pass. Check a line doc's size on the merged tree before a fast-forward.
* **Pace, the owner, 12-23 (corrected 02:25):** by the 5 h session window, not the week: keep each one full without reaching its limit, which interrupts work; night and morning stocked; about 110 workers fill one; no hand starts past the cap while above the recommended rate. **State 02:00:** #693 merged, release tip `d38be878b`; #679 (`4a4e1d1cd`, reviewed) waits on FLAKY-CHECKS-FIX and then needs the tip merged in. The app is a new goal with its own page, `docs/app/README.md` (APP-OPTIONS).
* **NEXT-PATHS done 22:25:** the paths set aside, each with its deciding question, refuted ones in one line: `docs/queue/NEXT-PATHS/page.md`. Appended: FRAMES-OVER-HTTP3-DESIGN (after NEXT-PATHS-REVIEW), FIRST-VISIT-ROUND-TRIPS, ON-DEMAND-FROM-KEPT, each with its review.
* **NEXT-PATHS-REVIEW done 12-23 01:25:** quotes and refutations hold; B1 (the emulator cell's return, check 3) and m2, m3 written under FRAMES-OVER-HTTP3-DESIGN's and FIRST-VISIT-ROUND-TRIPS's briefs; B2, m1, m4 (the owner's paragraph, rows already done called queued) go to NEXT-PATHS-FIX and its review: `docs/queue/NEXT-PATHS-REVIEW/review.md`.
* **Decided by the owner 12-22:** COMPLEXITY-SUMMARY items 3, 4 and 12 as recommended; the **Rust** ingest is to be the product's one, later (item 1: nothing removed now, ingest is not a priority).
* **Queued 15:30:** FINDINGS-WITHOUT-ACTION, five WASTE rows, SENT-BYTES-FIX, PHONE-CONTROLLER-CELL, NATIVE-PARTS-SURVEY, the three removals, MINOR-DEFECTS-FIX.
* **The owner's, on the phone:** installing the test apps and clearing the two sites' data in Chrome are allowed.
* **Waits for the owner:** the word for each gather when its review passes; COMPLEXITY-SUMMARY's twelve items and its bar.

## Resume 2026-12-22, 00:30 UTC (measurements, skeptics and the telemetry move queued)

**Start here; §22:45 below still holds where this says nothing.**
* **Queued at the owner's word:** `docs/queue-measure-2026-12-22.md`. Usage is plentiful: what the starter leaves is fired by hand once.
* **Decided by the owner:** the server's telemetry is product code (TELEMETRY-INTO-PRODUCT); the phone waits for **one complete
  sitting** (that file's §The phone: one sitting), so no phone run starts before; the GitHub rule is in `CLAUDE.md` §Agents.
* **Corrected:** §22:45's "ready" for measurements 1, 2 and 4 and for D/E is wrong: the tools were read against their protocols at 23:52
  (`client.md` and `native.md` §Open 0) and each has gaps, now rows. P's build is `claude/app-shell-probe` `349dd3fed`, reviewed since.
* **Ready to merge, waiting for the owner's word per PR:** 589 `claude/server-port-change-window-review` `ec0fd59ab`; 597
  `claude/release-studies` `f491dead8`; 595 `claude/paths-inventory` `720399b03`. After its fix review: 592, from
  `claude/migration-docs-review` `45954012a`.
* **Waits for the owner:** what counts as a significant benefit (draft in COMPLEXITY-SUMMARY's brief), read with that row's page.

## Resume 2026-12-21, 22:45 UTC (every ready row running; the merges wait for a word)

**Start here; §22:00 below still holds where this says nothing.**
* **Queued and started** (`docs/queue-network-change-2026-12-20.md`): MIGRATION-DOCS-PORT (the blocked merge by option (a): cheap to
  undo, and the phone session uses the tool), STUDIES-INTO-RELEASE, PATHS-PROPOSALS, PRODUCT-LAB-BOUNDARY, SPLIT-RUN-PROTOCOL-FIX-2,
  PHONE-SPLIT-DRIVER-FIX, NETWORK-CHANGE-SPLIT-TOOLS-FIX-2, each with its review; LOCAL-LINK-PROBE-FIX fired by hand at 22:30.
* **Merges into the release:** none from the cloud (that file's §Merges says why). Ready and waiting for the owner's word:
  `claude/server-port-change-window-review` `ec0fd59ab` (PR 589: a port-only change keeps the connection's speed), missed by §22:00.
* **After PR 592 is reviewed:** IN-FLIGHT-ON-RELEASE and OLD-BASE-AUDIT start from its branch by themselves; then the lab tools'
  branches (PRs 583, 584, 585, 586, 590, 591) into the release, one gather row, not queued yet.
* **Phone runs:** the session closed at 22:35; C, measurements 1, 2 and 4, the viewer cells, D/E and P are ready at the commits
  `docs/queue/PHONE-NETWORK-2026-12-21.md` names; 3 waits for SPLIT-RUN-PROTOCOL-FIX-2-REVIEW. P runs at its reviewed `a5d2568b9`;
  the local-links page waits for LOCAL-LINK-PROBE-FIX-REVIEW.
* **Rule recorded:** branches from the release's tip (`CLAUDE.md`, below, the worker's procedure). The GitHub API rule waits for the owner.

## Resume 2026-12-21, 22:00 UTC (connection migration: studies done, phone runs started; close of the day's session)

**Start here; it replaces §13:30 below.**
* **The release:** `main` `65cebb8e4` (the worker starter's cap 2 -> 8, at the owner's word; no images for it), merged into
  `claude/release-v0` `aa8e4958e`. The demo stays at `0318beb2d`; the next deploy is from the release's tip, by the owner's own deploy
  session. PR 580 (the reports' minor findings) merged into the release.
* **Rows start by themselves** (GitHub Actions, up to 8 at once). Fire by hand only a burst of ready rows, once; never a watch.
* **Decided by the owner today:** no provisional recommendation, the best viable client designed then built; the faster reconnect
  (arm B) is not under the WebTransport pause and becomes the default if measured as predicted; local link theory then practice;
  rank network changes by importance and measure the top ones deeply; settle duplicate product paths; every row from
  `claude/release-v0`'s tip, studies merged into the release after review.
* **Done and reviewed, to discuss with the owner:** PR 579 (mechanisms, data in flight: read on an old base, being redone), 582
  (native theory and protocol), 581 (app-shell checks), 587 (design: candidates A-D, choice open), and today's later studies on
  their branches: NETWORK-CHANGE-RANKING, PATHS-INVENTORY, CANDIDATE-DISCOVERY, LOCAL-LINK-COST (each with its fix and review), the
  phone drivers (PHONE-VIEWER-DRIVER, PHONE-SPLIT-DRIVER), SPLIT-RUN-PROTOCOL, LOCAL-LINK-PROBE. Read each status file's Result.
* **Blocked, the owner's call:** MIGRATION-DOCS-INTO-RELEASE (PR 592): four study branches merged; `claude/migration-official`
  conflicts in code (`lab/server-telemetry/src/path.rs`, the client address per row the phone's migration cell uses), and three
  studies built on it wait with it. Options (a) port that per-row address onto the release's sampler, then merge (recommended: the
  phone session uses the tool); (b) cherry-pick the three studies' own commits; (c) drop the tool. Until then IN-FLIGHT-ON-RELEASE
  and OLD-BASE-AUDIT wait.
* **Phone runs (a local session):** arm A repeated 2026-12-21 (`docs/queue/PHONE-NETWORK-2026-12-21.md`), matching 2026-12-10.
  Next: measurements 1-4 and arm B with the split driver; C (HTTP/3), D/E (native), P and the local-link probe as their reviews pass;
  the viewer cells on both hosts with PHONE-VIEWER-DRIVER.
* **Waits for the owner:** whether to record two rules in CLAUDE.md and here (how this laptop reaches GitHub's API for PRs;
  every branch from the release's tip); PR 578 (release to `main` by a reviewed PR).

## Resume 2026-12-21, 13:30 UTC (connection migration: the plan)

**Start here; it replaces §2026-12-20 below where they differ.**
* **The release:** `main` and the demo at `0318beb2d` (deployed 12-20). Owed: the phone over cellular, then the team's devices.
  MAIN-BY-PR-DESIGN (PR 578) reviewed twice, no blocker: the owner reads it.
* **Connection migration (the owner, 12-21):** no provisional recommendation; the best viable design, then built; ideas that keep
  the current client wanted; a browser-only client may not meet the requirement (a browser migrates only HTTP/3, only on Android
  Chromium), which the owner weighs with the team. Every claim verified before it is trusted: PR 577's review found it holds, with
  one correction (Cronet's default is off) now queued.
* **Queued 12-21** in `docs/queue-network-change-2026-12-20.md`: PR 577's fix; the mechanisms of migration and which stacks do each;
  native reconnect against migration (a theory with its protocol, and the quinn tool, side by side); the browser client in an
  Android app (a theory, and the probe app, side by side); the tools that split a switch's wait; then the design of a client that
  migrates. In `docs/queue-release-fixes-2026-12-18.md`: RELEASE-MINOR-FIXES.
* **Owed after the tools:** one phone session, run locally: network-change.md §6 measurements 1 to 4, the native arms, the probe.

## Resume 2026-12-20, 19:08 UTC (the release's fixes merged; what a network change costs)

**Start here; it replaces §18:10 below where they differ.**
* **The release:** PR 574 merged into `claude/release-v0` at `0318beb2d` at the owner's word (12-19), CI green on it (gate, deploy,
  arm64 tests, both images). `main` and the demo stay at `52b4bf95c` until the owner's word for that commit.
* **Reports (the owner, 12-19):** they stay in the host's append-only log, no copy off it and no database for now; PR 570's design
  is not built.
* **Transport:** a WebTransport session does not move when the phone's network changes (measured 2026-12-10, one phone: 16 of 16
  switches re-dialled). The owner asks what migration is worth before more tuning: theory first,
  `docs/queue-network-change-2026-12-20.md`, then the owner picks what is measured.
* **Corrected:** `claude/release-v0:docs/lines/transport.md` lists the cellular sitting as owed; it ran 2026-12-10
  (`docs/queue/PHONE-ROUND-SITTING-CELLULAR.md`).

## Resume 2026-12-18, 18:10 UTC (the second deploy done, the rest of the release's fixes running)

**Start here for the release's fixes and the next deploy; it replaces the two of 14:45 and 14:40 below where they differ.**
* **Deployed:** `main` fast-forwarded to `52b4bf95c` at the owner's word and the demo moved to it at 17:56 UTC: PRs 567, 568, 569,
  571 and 572. The checks from outside passed: `usb_cine` 64 of 64 frames exact and drawn over WebTransport and over the
  WebSocket, the 51 series listed, `/visit-report` 204, the list offers telemetry. A user's report is kept from now on.
* **Running by themselves** (`docs/queue-release-fixes-2026-12-18.md`), each merging into `claude/release-v0`:
  WINDOW-SHARE-REVIEW (PR 573; its one slower leg decided a tie, `docs/queue/WINDOW-SHARE.md`), then SCROLL-REPORT, then
  SCROLL-REPORT-REVIEW. `docs/queue-deploy-2026-12-18.md` is finished.
* **Next:** those three done and the push's CI green, `main` forwarded at the owner's word and deployed again. The host's clone now
  holds the `deploy.sh` that hands over, so `deploy/deploy.sh <commit>` is enough. SCROLL-REPORT asks users their yes again.
* **Until SCROLL-REPORT is deployed** an automated visit with telemetry on is kept like a user's: send none to the demo.
* **Waits for the owner:** PR 570 read (the reports' storage: a design, nothing built); the phone over cellular, with telemetry on;
  whether the demo is shown to a group behind one address (16 sessions each; raising it needs a deploy setting, not queued).

## Resume 2026-12-18, 14:45 UTC (the deploy's fixes)

**The deploy it plans is done: §18:10 above.** The demo is live at `91c73b8b4`; its state
is kept by the deploy session.
* **Queued:** `docs/queue-deploy-2026-12-18.md`. The dropped port's fix is merged into `claude/release-v0` (PR 569,
  `262f2969b`); DEPLOY-OWN-SCRIPT and REPORTS-BY-CHOICE follow, each with its review.
* **Decided by the owner (12-18):** a user's yes is the only switch the client's telemetry has, and a deployment that wants
  none shows no option; it reaches the demo through the release, with no change by hand on the host. No report is trimmed;
  where they are copied to is designed apart (the release session).
* **The next deploy:** `main`, at the owner's word, fast-forwarded to the release tip (only its pushes build images). It must
  carry REPORTS-BY-CHOICE, or the demo goes on losing reports. Run the new commit's own `deploy/deploy.sh`, as
  `deploy/README.md` says: the one in the host's clone predates PR 569 and would roll a good deploy back.
* **Waits for the owner:** the phone check over cellular; whether the demo is shown to a group behind one address (16 sessions each).

## Resume 2026-12-18, 14:40 UTC (release fixes, then the next release)

**Start here for the release's fixes.** `docs/queue-release-fixes-2026-12-18.md`, each row with its review, merging into
`claude/release-v0`.
* **Merged:** on demand's limits and the session limits (PR 567); *Data usage* on the list, out of the viewer (PR 568).
* **Queued:** WINDOW-SHARE (*nearby* three quarters ahead, a quarter behind, kept at a stop; it replaces NEARBY-REST);
  SCROLL-REPORT (each step and its wait, and whether a visit is a user's, the team's or automated), after it and after
  REPORTS-BY-CHOICE; REPORT-STORAGE-DESIGN, a design for the owner to read, nothing built, not merged by its review.
* **Decided by the owner (12-18):** every user's report is kept and copied off the host, automated visits not (*corrected 2026-12-23*: reversed by the owner
  12-19, no copy off the host and no database for now, §Resume 2026-12-20; `docs/adr/visit-reports-stay-on-the-host.md`, PR 756); on demand's fast
  scroll is documented now and designed later. No `no-cache` on the client's modules: a fresh deploy is checked in a private tab,
  and the build key (PR 502, dropped 12-15) is a question for the next release.
* **Next:** the rows done, `main` at the owner's word (the deploy's section above says what it must carry); then the next release's
  scope and the transport line, whose cellular sitting unblocks five of its questions (`docs/lines/transport.md` §Owed runs).

## Resume 2026-12-17, 23:45 UTC (release and demo deploy)

**Start here for the demo deploy; §Resume 2026-12-16 21:20 below for its background.**
* **PR 509 merged** on the owner's "merge #509" (12-17): `main` fast-forwarded to `91c73b8b4`. `main` had gained PR 566
  (22:14 UTC), so `main` was merged into `claude/release-v0` first (`91c73b8b4`; one paragraph of `docs/worker-start.md`
  resolved: `main`'s text with the release's `branch:path` spelling); its gate, deploy, both images, arm64 server tests
  and manifest green before `main` moved.
* **The demo deploys `91c73b8b4bd6ac0eaa1f8a74af643b7dc9a00174`.** The owner is creating the host, x86-64 (corrected 12-17: not
  the ARM VM, which availability ruled out; the commit's images are amd64 and arm64 alike); the local deploy
  session does steps 1 to 5, then `deploy/deploy.sh` at that commit. The deploy agent
  (PR 563) is installed later, not for the first deploy.
* **Waits for the owner:** the VM; PR 522 (TCP-IDLE-ADOPT, not adopted by its rule) to close or keep.

## Resume 2026-12-16, 21:20 UTC (release and demo deploy)

**Superseded by §Resume 2026-12-17 23:45 above; kept as its background.**
* **The demo deploys from `main` only** (the owner, 21:20; 16:00's "from `claude/release-v0`" was a misrecord, corrected
  there). Order: CI green on the release tip → LAB-HOST-V0-CHECK → "merge #509" → `deploy/deploy.sh <main's commit>`. The
  docs rows (DOCS-PASS, RELEASE-SUMMARY) may follow the merge if they are late; the owner decides at "merge #509".
* **Merge #509 as a fast-forward.** `image.yml` builds images only on a push to `claude/release-v0`, and `deploy.sh` pulls
  images by commit: a merge commit on `main` has none. `main` is an ancestor of the release tip (0 commits the release
  lacks), so `main` moves to the tip and deploys a commit with images; else dispatch `image.yml` on `main`.
* **Now:** the owner creates the ARM VM; the local deploy session readies the host (steps 1 to 5, the same
  for either source) and waits for `main`'s commit. MAIN-MERGE-FIX-2-REVIEW: change reviewed with no blocker and merged
  (`a3ac5c27e`); CI stopped on a Docker Hub 429, the failed jobs re-run 21:10 (runs 49898472050, 49898489508,
  49898471930); green marks the row done. DOCS-PASS and LAB-HOST-V0-CHECK now need it (`998875ad8`), not the blocked
  MAIN-MERGE-REVIEW.
* **Waits for the owner:** "merge #509" after the lab-host check; PR 522; the Pro account's release worker.

## Resume 2026-12-16, 16:00 UTC (release and demo deploy)

**The release and its demo deploy have their own coordinating session; start here for them.** Transport options
and the next release are another session's; worker usage is the usage session's (§Resume 14:00 below).
* **The owner (12-16):** ~~the demo deploys **today**, from `claude/release-v0` (not `main`)~~ **corrected 21:20 UTC:
  the owner never decided that; the demo deploys from `main` only, after "merge #509"** (§Resume 21:20). First to an ARM64
  host, later the second deploy host.
* **Done today:** ARM64 images on every push to the release branch (ARM-IMAGE, 180 server tests on aarch64); the
  admission limits with the check's own bound (SERVER-LIMITS-FIX); the idle-worker fix; PR 509's link check fixed on
  `claude/main-merge` (MAIN-MERGE, review pending). The licences: all twelve demo sets CC BY 4.0, the credit fixed twice
  (DEMO-LICENCES-FIX-2-REVIEW running).
* **Reshaped for the deadline (owner's go):** reviews the day's deploy needs (ARM-IMAGE, DEMO-LICENCES, DEPLOY-CMD) merge
  out of the table's order; LAB-HOST-V0-CHECK runs after the last code merge (MAIN-MERGE-REVIEW), the docs rows beside it;
  code PRs keep their own blind review (the usage session's advice).
* **Next:** DEPLOY-CMD (`deploy/deploy.sh <commit>`, `deploy/host-setup.sh`), then its review, about 17:15 UTC; then the
  local deploy session runs them on the host and updates to each newer tip. DEPLOY-AGENT (remote sessions deploy by a
  pushed request) from 12-17 03:00.
* **Lesson:** before doing what a worker was refused, read why (its run log): SERVER-LIMITS-REVIEW's refused push was a
  red gate after it tried to hide a tool; pushing it anyway turned the branch red.
* **Waits for the owner:** PR 522 (the TCP idle setting; recommended adopt); the Pro account's release worker; "merge #509" after the lab-host check.

## Resume 2026-12-17, 21:10 UTC (worker usage)

**Start at `docs/queue/usage/max-session.md` on `claude/worker-usage`, §Pending: first the owner's "merge #566".**
The queue ran 16:56 to 17:54 with every start from `start-worker` and none from D: DEPLOY-AGENT-FIX and its review
(the release's CI green again on `9a54107e8`), STRANDED-FIX-GUARD and its review (merged at `26ff19128`), START-SCHEDULE
and its review (draft PR 566 into `main`, no blocker). The times the rows wrote into the Resume below (17:50, 17:30) are
the rows' slips; their commits are 17:18 and 17:23.

## Resume 2026-12-17, 17:00 UTC (worker usage)

**For worker-usage work, start at `docs/queue/usage/max-session.md` on `claude/worker-usage`, §Pending.** The live check
(A5) passed overnight and the owner removed D's push trigger; rows now start only through `start-worker` (§Queue files).
DEPLOY-AGENT-FIX was stranded 12 hours (its review ended `blocked` while the fix needed it `done`); its needs set to `—`
at `b307f3507`, and the fired task took it at once. STRANDED-FIX-GUARD and START-SCHEDULE queued at the owner's word.
STRANDED-FIX-GUARD (12-17 17:50): on `claude/stranded-fix-guard`, `ledger.py done --state blocked` refuses while a row
still needs the blocked row done (`--leave-waiting` for the owner's), and The review fix loop says what the appended fix
needs; draft PR 565 into `claude/work-ledger`. STRANDED-FIX-GUARD-REVIEW (12-17 17:30): no blocker, merged `--no-ff` at
`26ff19128`; findings in `docs/queue/STRANDED-FIX-GUARD-REVIEW/findings.md`.

## Resume 2026-12-16, 16:05 UTC (worker usage)

**For worker-usage work, start at `docs/queue/usage/max-session.md` on `claude/worker-usage`, §Pending: first the
live check (A5).** Today: D runs the `ledger.py` prompt, with no connector and no auto-fix; the fired task
(`trig_01KsRiSjbKTrogj8QDV7ikqm`) passed its start check; `ledger-push.yml` is on this branch since `5ba420cf4`, so a
queue push now also runs `start-worker` on `main`. D's push trigger stays until A5 passes, then the owner removes it.
Every usage row queued today is done; the release queue's USAGE-MERGES merges what they hand to `claude/release-v0`.

## Resume 2026-12-16, 03:15 UTC (worker usage)

**For worker-usage work, start at `docs/queue/usage/max-session.md` on `claude/worker-usage`, §Pending.** What
changed tonight:
* Worker D is on again (off since 12-12), with its push trigger, so rows chain overnight. At the owner's word, the 14
  adoption rows of `docs/queue-usage-2026-12-16.md` are queued: fixes, the remaining line docs, the size check and the
  worker prompt.
* Merged at the owner's word: PRs 528, 534 and 532 into `main` (532 inert until `docs/worker-start.md` §Owner); 529
  into `claude/worker-usage`; 530 and 533 into `claude/release-v0`.
* The owner (12-16): starting rows is not the coordinator's job; the push trigger does it.
* The new worker prompt is applied by the next session after its review, not overnight.

## Resume 2026-12-15

**Start here.** Nothing starts without the owner's explicit go: no agents, runs or queue rows; rows only once the
owner says the new queue setup (`docs/design/plans-and-starts.md`) is tested, in its format.

**Decided by the owner (12-15).** The video element is shelved from the release (PR 536, draft, `claude/element-shelve` into
`claude/release-v0`, three commits, blind review owed). The release ships the four data usage presets, named **on demand /
nearby / wider / whole series** (nearby, was window, the default; wider, was read-ahead; no aliases). Dev and prod
images kept; CODE-FRESH (PR 502) dropped; DK-SIMPLIFY's narrow case and PR 508's edge row documented as known limits only;
telemetry in the release; admission at a quarter (256 sessions, 16 per address) and a CPU limit on the container; the
native client stays off; the warm list kept, its cellular cost documented. Gates: only release branches and `main`
matter; CI runs the full gate on a push to `claude/release-*` and on PRs into `main`, so a PR into the release branch is
checked at its merge. Order at the end: a lab-host check of `claude/release-v0`, then "merge #509", then the demo
deploys from `main` only.

**Done (12-15).** PR 536 opened; PRs 504, 494, 493, 492, 491 and 486 closed, each head an ancestor of
`claude/release-v0` (branches kept); the other 13 open PRs into `main` carry work the release does not.

**Pending for the release, in order:** (1) PR 536's blind review and merge; (2) merge `claude/view-dk-design` and
`claude/read-ahead-o1` (reviewed; conflict in `docs/lines/client.md` only); (3) the preset names in code, labels, lab
scripts and the glossary; (4) `claude/telemetry-one-step-v0-2` rebased, reviewed, merged; (5) admission at a quarter
(`server/src/transport/admission.rs`) and a CPU limit in `deploy/compose.yml`; (6) the idle-worker fix
(V0-TEST-GAPS-CLIENT-2-REVIEW m2, the owner may drop it); (7) licence and credit per demo series with idc-index, public
series only; (8) docs: known limits, the warm list's cellular cost, the demo by link; (9) `docs/lines/release.md` §V0
and PR 509's body refreshed, the element's revert recorded; (10) the lab-host check, "merge #509", the demo deploy.

**After the release:** access per series (ACCESS-OPTIONS option C, theory first); the native client built out of the
server; the API page's decisions; the second round of `docs/surveys/http3-layer.md` and `us-playback.md`; the remaining
TERMS-DK renames.

## PRs

Open drafts the removed sections named, outside §Resume 2026-12-15's list (states by `gh api`, 2026-12-16 about 03:20 UTC;
"in the release" means the head is an ancestor of `claude/release-v0`).

| PR | branch -> base | state | next |
| --- | --- | --- | --- |
| 509 | `claude/release-v0` -> `main` | open | the last step of §Resume 2026-12-15 |
| 473, 495, 496, 498, 499, 500, 501 | each -> an older release branch | open, in the release | closed by name with the owner's yes once 509 merges |
| 502 | `claude/code-fresh` -> `claude/release-2026-12-07` | open, not in the release | dropped by the owner 12-15; closing is the owner's |
| 522 | `claude/tcp-idle-adopt` -> `claude/release-v0` | open, not in the release | the owner's call on the setting (recommended adopt, cheap to undo, risk unmeasured) |
| 506 | `claude/paint-edge-row` -> `claude/eval-release` | open, not in the release | the GPU run below, then the coordinator's word on F1 (`docs/queue/PAINT-EDGE-ROW-REVIEW.md`) |
| 508 | `claude/snapped-quad` -> `claude/paint-edge-row` | open, not in the release | a known limit for the release (12-15); low priority after it |
| 255, 303, 378, 404 | line-viewer, core-onepass, lossless-under-loss, agents-docs | open, not in the release | the owner's inventory call (below) |
| 399 | `claude/merge-a-server` -> `claude/unified-server` | open, in the release (LINE-DOCS-COORD-REVIEW m1) | closed by name with the owner's yes once 509 merges |

Branches the removed sections named whose work is outside the release, with no open PR named there: `claude/exact-levers`
(for the release after, 12-04), `claude/window-v1` (the window's design, nothing built), `claude/frame-ring`
(FRAME-RING-FIX `held`), `claude/scroll-feel` (today's behaviour stays, the owner 12-04), `claude/view-feel` (its
evidence, `docs/phone-rows/view-feel.md` §5), `claude/phone-tour` (the film tool, never for the product).

## Owed runs

* VIEWER-FLOW's timed open: owed since 12-09 (`docs/queue/VIEWER-FLOW.md`; the arm and command in
  `docs/client/evidence/opening-order.md` §3 on `claude/release-v0`).
* The transport items T1, T6, T7, T8 and T11 of `docs/queue/V0-INVENTORY.md`: each needs a host and real links (12-07);
  the lab-host and phone rows since answer parts of them, not re-checked item by item here.
* PAINT-EDGE-ROW's GPU run on PR 506's head (`check.mjs --renderer gl`, its mutants the same): a local machine's.
* The 12-09 phone run's tools into `lab/devices` and its numbers into `docs/lines/codecs.md` and
  `docs/design/view-decision-2026-12.md`: a local session's (the tools are kept locally with the device kit); not checked done.
* The phone round's run card, `docs/phone-rows/run-card-2026-12.md`: the owner's to run; sittings 1, 2 and the cellular one
  ran (`docs/queue/PHONE-ROUND-SITTING-*.md`); the next sitting starts from `docs/queue/PHONE-ROUND-RESUME.md`.

## Waits for the owner

Carried from the removed §Resume sections; each was open there and is not answered in a later one. Recommendations as
written there.

* PR 566 into `main` (START-SCHEDULE, 12-17): `start-worker` every 30 minutes on GitHub; review found no blocker.
  Recommended: merge; then D's 04:15 timer goes once a scheduled run has started a row.

* API-V0-CANDIDATES B2 (status `blocked`): accept with one line naming the `first`/`decodeFirst` clash (recommended), or
  one more round. The D2 lab door, V1 or V2 (V2 recommended). The single-series probe: adopt after its list-page port fix
  (recommended).
* DK-ONE-KIND's wire change, after its measurement. HOST-2-DESIGN's rental and setup.
* `claude/keep-arrivals-build`: merged; its deletion was refused to the session's tools.
* The lab-host page's clause about the image's firewall chain (RELEASE-V0-GATHER-3-REVIEW).
* The view questions of 12-07: W against A; the element's grey form, (a) 8-bit limited, (b) full with a description,
  (c) 4:0:0 with a `colr` box, (d) 10-bit limited; the window's budget rule; the decoded store (its cell); whether a zoom
  fetches the exact frame; strips in the payload format. A server-side link probe is not queued.
* The simplification candidates of 12-08 (server S2, client S1 and S2), with the API page's decisions.
* §Decisions this week's open lines: DBT-HW-VERDICT's table, CLIENT-CALLS-T's rule, DELETE-LAB-HOOKS' rest.
  FRAME-RING-FIX is `held`. QUEUE-LEAN's status reads `blocked`, though QUEUE-LEAN-FIX-3 closed B4 and installed
  `due.py`.
* Securing the workflow: the lab host's write key on wt-pacs, rulesets, who may push what (after the goals, 12-08).
* On the phone: USB debugging off and the tour's tabs closed (12-05).
* On the owner's machine: the local routine CACHE-DESIGN `trig_01J8qVddPdmn495MrJuiJXXo` still enabled for 2027-11-24
  (11-30).
* From 11-09 to 11-15, not re-checked beyond the PRs' states: the inventory's proposed actions
  (`claude/repo-inventory:docs/inventory-2026-11-09.md`); "Generated by" lines in the PR bodies it lists; the archive policy
  and the discarded record (`docs/queue/ARCHIVE-POLICY-TRADEOFF.md`, `docs/queue/DISCARDED-RECORD-FIX-REVIEW.md`).
* Optional: unused skill plugins disabled in this project (`/plugin`, about 7k tokens a call).

## Decisions this week

Every adoption or removal from 2026-12-06, one line each: what, the row, the evidence's quality (cells, runs, interleaved, A/A,
fixtures), who decided (the owner, or a standing rule). Amendment 23. Lines whose branch is now in `claude/release-v0` are in
git at `c342e4188` and mapped; the lines left name work outside it.

* *Removed* (the owner, 2026-12-15; SHELVE-REVIEW, 12-16): the video element, `claude/element-shelve` (PR 536) merged into `claude/release-v0` at `3dc0bc3c3`. Evidence: the two reverts byte-identical to merges `ee46397bf` and `ec48c80dd` undone, no element name left in `client/ deploy/ scripts/ server/ lab/ ingest/`, presets and image builds unchanged; gate OK on the merged tree (cloud, browser and fixture steps skipped by host) and CI's gate and image runs on the push green. A decision, not a measurement.
* *Not proposed* (MODES-ONE-RUN, `claude/modes-one` `0cc0ff82f`, `docs/client/evidence/one-mode.md`): `?fill=0` (on demand) is not removed, and R3 (`?window=v0`) does not go on by default. On demand beats the default on `g1` reading on LOSS and on two decode-bound CLEAN cells, and the head-first re-check does not recover them. It loses turns on LTE (x2.6-2.95) and cine on LTE and LOSS. V regresses on `g1` read-through, turn and burst. Evidence: 1 194 visits, interleaved (Williams), with an A/A arm, 15/15/9 runs (H re-check 9). `dbts_b1` at g1 and g8 and two clips. One 4-vCPU cloud host with software decode (CLEAN is decode-bound: this host's order only), a userspace relay, no phone. Decides: MODES-ONE-RUN-REVIEW, then the owner.
* *Proposed, not merged* (`claude/delete-lab-hooks`, DELETE-LAB-HOOKS): `startOnNeed`, `recycleAtBytes`, `readMin` and `View.tick` deleted (product -123 +7 lines), each one commit; six other lab switches probed and kept with what broke (`docs/client/evidence/lab-hooks.md`). Evidence: the whole gate on the tip, nothing failing, the same 9 skips as the base, perf counts unchanged; each removed test restored and seen to fail or duplicate; nothing timed, one container. Decides: DELETE-LAB-HOOKS-REVIEW, API-V0-OPTIONS, then the owner (two are open owner trade-offs, `recycleAtBytes` the iPhone workaround).
* *Parked* (the owner, Amendment 24): the decoder copy's pack in WASM SIMD, FRAME-COPY's leftover; its ceiling is the range pass, a few ms a slice (*theory*, node on a cloud host, not the browser); reopened only if a phone shows the pack in the fill's time. The faster pack (FRAME-PACK-DEFAULT, adopted) stands.
* *Named for the owner, not proposed* (`claude/client-calls-t` `3eba758a5`, CLIENT-CALLS-T-FIX): transferred frames, the default since 12-03, fail cell T's registered rule at 4× on `dbts_b1`'s fill (`transfer`/`shared` median 1.106, mean 1.073, 95 % 1.011-1.136; about 4-6 % pooled over 18 rounds, with the two identical shared arms 3.7 % apart); a tie on `dbts_a1`; the first picture no slower. Evidence: 9 + 9 rounds, three arms interleaved (the second 9 balanced by position), an A/A arm; two series of one dataset, one 4-core container, headless Chromium, software decode, per-thread CPU caps (not a slow machine), loopback; no Firefox, phone or WebKit. Decides: the owner (keep transferred frames for their memory, or go back to `pixels: "shared"`), perhaps after a phone run; the fix re-reviewed, no blocker, every number re-derived (CLIENT-CALLS-T-FIX-REVIEW).
* *Proposed, not merged* (`claude/hardware-table` `ea864b888`, DBT-HW-VERDICT, reviewed 2026-12-06 with no blocker: `docs/queue/DBT-HW-VERDICT-REVIEW.md`): the phone's hardware decoder for the DBT view discarded for V0 (nothing built, so nothing removed; §20.5's phone cell kept written as evidence; `docs/decode/hardware.md` §21). Evidence: theory, declarations (×1.3-×14 frames a second, *derived*, not decoded at the view's size) and one phone (Galaxy S23, Chrome 157) at 256 × 256 only; nothing interleaved, no A/A; the 1 024-against-256 levels conflict reconciled from Chromium 157's WebGL upload source (WebGL2's half-float copy of a hardware frame keeps depth, inexact; `FLOAT` refused on Android). Decides: the owner (the owner leaned discard). **Withdrawn 2026-12-06 about 22:40 UTC by the owner** (Amendment 24): tried, not dropped; §21.4 corrected in place and the arm built with its phone protocol pre-registered (`claude/hardware-table` `bf6468cac`, DBT-HW-TRY, §23; a headless software dry run only, nothing on a phone). Its home: `docs/adr/hardware-view-unchecked.md` (PR 756).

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
* Every point discussed with the owner that deserves work becomes a row at once, without asking (2026-12-06); rows are
  spread over the usage windows with capacity, each window five hours after the last, before the Tuesday reset.
* One question per row. Never re-list or re-ask what the owner already answered; search the queues, amendments,
  decision pages and this file before interpreting an ambiguous owner term.
* **When the owner says usage is plentiful, nothing ready waits** (the owner, 2026-12-21): every row whose needs are met runs at once.
  The coordinator fires what the starter has not, once each, past its cap of 8 if need be, and does not spread rows over
  windows. It holds until the owner says otherwise or the allowance runs short. Unchanged: reviews, one session at a time on the lab
  host, no watch that wakes the coordinator per row, and no row invented to fill capacity. At the start and the close of a session,
  read `due.py` **and** the rows that ended `blocked`, which it leaves out: `grep -l '^state: blocked' docs/queue/*.md`, each either
  answered by a later row or brought to the owner.
* Otherwise, pace usage: the weekly allowance resets on Tuesday; spread a window's work across it rather than burning it in a
  few hours, and compress queued work before the reset.

**Branch removal** (the owner, 2026-12-22). Merged branches are removed once a week, never at once. `python3 -I docs/queue/remove_branches.py`
rewrites `docs/queue/remove-branches.md`: a branch in full in the release's or `main`'s history, with no open PR on it, waits there at least seven days
from its date; a branch a document names a file on waits until the document points at the commit. The coordinator runs it on Tuesdays, removes only
what is due and still at its listed tip, and commits the list. First removal: 2026-12-31, 462 branches (`docs/queue/removed-branches-2026-12-31.md`). Workers never remove a branch.

**Decisions.**

* Decide by the evidence, not by the owner's wish: asked which tie rule they wanted, the owner answered "not what I
  want, but what evidence points at" (2026-11-30). Bring each decision with its context: what it is, the mechanism,
  the numbers with their labels, what each answer changes, and a recommendation; the owner learning the design is a
  goal of every exchange.
* **Checks by intervention, not only by theory** (the owner, 2026-12-10): every measuring row states the differences theory makes firm for its setup (a cold HTTP/2 connection one round trip longer, a profile's delay on the wire, a lever that must change a counter) and checks them first by a reading or an intervention; a result that does not show them counts for nothing. When a result is unexpected, and when an expected one matters, it is checked by an intervention (switch the cause off and on), not by "as predicted" alone.
* **Where candidates live** (the owner, 2026-12-10): a product candidate lives in the product tree, beside the path it competes with, in a directory named by its role (`client/view/` and `client/view-element/`, never `approach1`); code shared stays where it is and moves only when a second candidate uses it; `lab/` holds experiments and harness, never a product candidate. Which candidate an image carries is a build setting of the dev and prod images (IMAGES-DEV-PROD).
* **The WASM client stays in prod** (the owner, 2026-12-11, confirming 10-16): images choose what they carry by build flags; "one candidate per seam" never drops a product client the owner kept.
* **Everything discussed lands in `claude/release-v0`** (the owner, 2026-12-11): the release keeps growing; PR 509 into `main` waits for the owner's word when they call it done.
* A choice that is cheap to undo is decided on today's evidence and revisited only when a measurement shows a cost.

* Adopt when no regression: a measured winner with no trade-off becomes the default without asking. Bring the owner
  only trade-offs and changes outside the rig. What the owner proposes needs no permission to be queued and tested, and
  the numbers for its test are ours; but it is evaluated like any other idea, and where theory or evidence points
  against it, say so plainly ("I can make mistakes and my points many times are not the best ones", 2026-12-01).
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

**Reading a result before it is relayed** (the owner, 2026-12-23 to 2027-01-02).

* **Theory leads.** Options are compared in one frame: how each works by its specification and code, what it needs, its pros and cons, its worst case. A run supports or contradicts a prediction; where they differ, the difference is explained before either changes.
* **A loss is explained against what ships.** Before a "refuted" or "lost" is passed on: open the page, name the arm it lost to and whether we ship it, the mechanism, what was void or never ran.
* **A figure is checked first.** Look for a newer run of the same arm, open the raw samples, read what a ratio sums. If the thing under test did not run, there is no result. A limit with no derivation is no limit; the owner says what difference is significant.
* **When the goal changes, what was ruled out is read again:** it was ruled out for another goal. Option labels are not a ranking.
* **A change is adopted for a clear gain to the reader on a common gesture,** good for the common case and safe for the rest; the loss, who pays it and how often stand beside every gain. Extreme links and rare events may be studied, not built for.
* **A platform's fault is reproduced without our code**, and every documented way compared, before a workaround is proposed.
* **A removal is asked in one plain line:** what it is, what it was for, yes or no; not left inside a long page. A new path does not always replace the old one: the owner says what stays (`docs/queue/what-stays-list.md`).
* **The list's rules:** a new message, field or state in the server is shown to be the only way; the design does not depend on the congestion controller; the links are those readers commonly have, and the server is not assumed to be in the reader's region; never say a bare "buffer": the QUIC send buffer, or the network queue.

**Merges and the repository.**

* A merge needs the owner's word naming it ("merge #N"), except where a queue's amendment gives a standing yes (phase
  2's was reviewed PRs into `claude/unified`, gate green, never `main`). Merges are `--no-ff` merges of the branch
  itself; nothing reaches `main` uncleaned or unreviewed. The work ledger never merges.
* **A new branch starts at the tip of `claude/release-v0`** (the owner, 2026-12-21): a study built on an old branch read code 846
  commits old. A study's document is merged into the release as soon as its review passes and its branch removed, so none goes stale.
* Push any branch but `main` without asking. Branches and worktrees already merged may be removed without asking;
  anything else is named, file by file, and gets a yes first. No deletion by reading a general rule widely.
* PRs from the cloud with `gh pr create --draft` from Bash (12-17: the sessions have `gh` and no GitHub MCP tool); a routine's prompt
  forbids the merge tool and the "Generated by" footer.
* Routine prompts in plain ASCII; a prompt containing a `file:line`-style reference has been rejected by the API
  (bisect with `update` if a body is refused).
* The repository is public. No private product or vendor names, nothing about any deployment host, no person's
  schedule or details beyond the commit author, and no team activity (meetings, presentations, what is shown to whom
  and when): documents are about the project. Presentations are never pushed. On the owner's machine a commit hook scans for the forbidden terms;
  a cloud session has no such hook and no term list (it is never committed), so it writes in this project's own
  words and, when unsure, asks. Work for the private projects is not coordinated from here.

**Talking to the owner.**

* Explain in prose before asking: the background, the mechanism, the numbers, the cost, and what each option changes,
  in simple words; the owner learning is a goal. Never cram that into a question form. Lead with the theory, label
  each number source, theory, derived or measured, and show the comparison.
* Use the formal term, defined in a clause the first time, and keep it. Explain a design on its plainest case (one step while a frame is on its way), not on its hardest.
* A new name for a version or an arm says what differs from the others; two that sound alike ("lists only", "the list alone") are told apart each time.
* Give commands, not conditions: a sequence handed over is complete from any state, fallbacks included. Anything
  needing sudo goes to the owner as a command. Tool plumbing is not asked about.
* Documents: essential, diagram-first, a claim with its proof chain on one screen, official sources quoted verbatim;
  extend the file that owns a subject. Summaries for discussion: plain monospace text, lists and pipe tables, about five screens,
  candidates first, expected then measured, clickable permalinks, methods as commands.

## Decisions (the owner's)

* 2026-10-03: push any branch but `main`; never force-push or rewrite pushed history.
* 2026-10-07: an independent product, fully MIT; author `dary-dc <crespoydelgado@gmail.com>`, no trailers.
* 2026-10-14: a work branch takes finished work only. 2026-10-17: every merge needs the owner's explicit word per PR.
* 2026-10-18: direction, not destination: designs show what decides each choice and stay switchable; test-only code
  stays out of product functions.
* 2026-10-28: wt-pacs's choices are the owner's; the PCS's are its team's, so the two may differ by design (XXH3
  here, BLAKE3 at the PCS).
* 2026-11-04: experiments live in a line branch while still used; `main` is deployment-ready only; a dropped
  experiment becomes an `archive/<name>` tag and one index line (*corrected 2026-11-11*, noted here 2026-12-23: no tag; a
  dropped experiment is removed and recovered from history, `docs/lines/release.md` §Goal).
* 2026-11-09: nothing reaches `main` without review; the demo is built on `claude/core`.

## Pointers

`CLAUDE.md`, `README.md`, `scripts/gate.sh`; `docs/queue/due.py` (takeable rows; `--all` every row not done) and
`tail docs/queue/DONE.log`; the queue workers' scheduled tasks by id, never listed whole: D `trig_01CpA9SUS9qTvrEeUHL845RT`,
E `trig_01R63jZZatN64Lxyqb75JRi2`. The removed entries: `docs/queue/LINE-DOCS-COORD/map.md`.
