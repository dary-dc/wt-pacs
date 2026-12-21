# 2026-12-18: fixes on the V0 release

Opened 2026-12-18 13:45 UTC by the coordinating session of the release, at the owner's word, from the owner's own use of the
demo. The standing rules of [`queue-2026-11-30.md`](queue-2026-11-30.md), its amendments and the worker's procedure it cites
([`queue-2026-11-24.md`](queue-2026-11-24.md)) hold here unchanged, the review fix loop included.

Closes 2026-12-23 23:59 UTC. Nothing here holds the lab host.

**How these rows land.** Each build is on its own branch from `claude/release-v0`'s tip at its start, with a draft PR into
`claude/release-v0`. Each review is blind, by a session that wrote none of what it reads; with no blocker it merges into
`claude/release-v0`, `--no-ff`, never forced, one at a time in the order the needs give, and is done only once the push's CI
run is read green. A conflict in a `docs/lines/` file keeps both sides; a conflict in code is a blocker. Nothing here touches
`main` or a deploy: the owner says the word for `main`.

## Rows

| row | not before | needs | output | latest |
| --- | --- | --- | --- | --- |
| ON-DEMAND-LIMITS | 12-18 13:30 | — | `claude/on-demand-limits`: on demand's fast scroll documented as a known limit and an open question; the old session limits corrected in the docs; its status file; draft PR | 12-19 12:00 |
| ON-DEMAND-LIMITS-REVIEW | 12-18 13:30 | ON-DEMAND-LIMITS done | a merging review, as above; findings in its status file | 12-19 20:00 |
| USAGE-ON-LIST | 12-18 13:30 | — | `claude/usage-on-list`: the *Data usage* setting on the series list beside the other options, gone from the viewer; its status file; draft PR | 12-19 12:00 |
| USAGE-ON-LIST-REVIEW | 12-18 13:30 | USAGE-ON-LIST done, ON-DEMAND-LIMITS-REVIEW done | a merging review, as above | 12-19 20:00 |
| WINDOW-SHARE | 12-18 14:30 | USAGE-ON-LIST-REVIEW done | `claude/window-share`: the memory window three quarters ahead of the reader and a quarter behind, kept at a stop; timed against the release; its status file; draft PR | 12-20 20:00 |
| WINDOW-SHARE-REVIEW | 12-18 14:30 | WINDOW-SHARE done | a merging review, as above; the timed rows re-read from their raw lines | 12-21 12:00 |
| SCROLL-REPORT | 12-18 14:30 | WINDOW-SHARE-FIX-REVIEW done (moved 12-18 18:05 by WINDOW-SHARE-REVIEW's fix loop: nothing merged yet), REPORTS-BY-CHOICE-REVIEW done | `claude/scroll-report`: the telemetry report carries each step and its wait, and who the visit is from; its status file; draft PR | 12-21 20:00 |
| SCROLL-REPORT-REVIEW | 12-18 14:30 | SCROLL-REPORT done | a merging review, as above | 12-22 12:00 |
| REPORT-STORAGE-DESIGN | 12-18 14:30 | — | `claude/report-storage-design`: a design, nothing built: every report kept, copied off the host and read as data; a feedback form; its status file; draft PR | 12-20 12:00 |
| REPORT-STORAGE-DESIGN-REVIEW | 12-18 14:30 | REPORT-STORAGE-DESIGN done | blind; findings in its status file; not merged: the owner reads the design first | 12-21 12:00 |
| REPORT-STORAGE-DESIGN-FIX (appended by REPORT-STORAGE-DESIGN-REVIEW, 12-18 15:15: blocker B1) | 12-18 15:15 | — | a commit on `claude/report-storage-design` (PR 570); its status file | 12-20 12:00 |
| REPORT-STORAGE-DESIGN-FIX-REVIEW (the same) | 12-18 15:15 | REPORT-STORAGE-DESIGN-FIX done | blind; findings in its status file; not merged: the owner reads the design first | 12-21 12:00 |
| WINDOW-SHARE-FIX (appended by WINDOW-SHARE-REVIEW, 12-18 18:05: blocker B1) | 12-18 18:05 | — | a commit on `claude/window-share` (PR 573); its status file | 12-21 12:00 |
| WINDOW-SHARE-FIX-REVIEW (the same) | 12-18 18:05 | WINDOW-SHARE-FIX done | a merging review of PR 573, as above | 12-21 20:00 |
| MAIN-BY-PR-DESIGN (added 2026-12-20 21:40 UTC at the owner's word, relayed by the release's deploy session) | 12-20 21:30 | — | `claude/main-by-pr-design` from `claude/release-v0`: a design, nothing built, in the deploy's home under `docs/`; its status file; draft PR into `claude/release-v0` | 12-23 20:00 |
| MAIN-BY-PR-DESIGN-REVIEW | 12-20 21:30 | MAIN-BY-PR-DESIGN done | blind; every quote re-fetched; findings in its status file; not merged: the owner reads the design first | 12-23 23:00 |
| MAIN-BY-PR-DESIGN-FIX (appended by MAIN-BY-PR-DESIGN-REVIEW, 12-21 01:20: blocker B1) | 12-21 01:20 | — | a commit on `claude/main-by-pr-design` (PR 578); its status file | 12-22 20:00 |
| MAIN-BY-PR-DESIGN-FIX-REVIEW (the same) | 12-21 01:20 | MAIN-BY-PR-DESIGN-FIX done | blind; findings in its status file; not merged: the owner reads the design first | 12-23 23:00 |
| RELEASE-MINOR-FIXES (added 2026-12-21 at the owner's word) | 12-21 13:00 | — | `claude/release-minor-fixes`: the minor findings below, closed or answered; its status file; draft PR into `claude/release-v0` | 12-22 20:00 |
| RELEASE-MINOR-FIXES-REVIEW | 12-21 13:00 | RELEASE-MINOR-FIXES done | a merging review, as above | 12-23 20:00 |
| RELEASE-MINOR-FIXES-FIX (appended by RELEASE-MINOR-FIXES-REVIEW, 12-21 14:55: blocker B1) | 12-21 14:55 | — | a commit on `claude/release-minor-fixes` (PR 580); its status file | 12-22 20:00 |
| RELEASE-MINOR-FIXES-FIX-REVIEW (the same) | 12-21 14:55 | RELEASE-MINOR-FIXES-FIX done | a merging review of PR 580, as above | 12-23 20:00 |

## Briefs

Each opens with its plan: what is decided, the options, what rules each out, how it is checked. Every result names its
fixtures and their limits.

### ON-DEMAND-LIMITS

*Decided (the owner, 12-18):* on demand is not fixed now; what it does is documented, its design comes later. Docs only.
*What to write, in `docs/client/design.md`:* under §Known limits, what a fast scroll does when every frame is already on the
device. (1) Each step asks its own frame, and `#arrived` in `client/view/controller.js` paints a frame only while it is still
the current one, so past the decoder's rate the frames between are never shown and the reader sees the last one. (2) Those late
frames are then held until the memory window is full (`FrameStore`'s budget is the window in every preset), scattered along a
path the reader may never take again. *Derived*, the release's own controller run in node 2026-12-18: steps 0 to 40, five late
decodes (3, 9, 17, 26, 33), then 40: painted 40 alone, held all six. Re-run it, and keep the script only if a test fits. Under
§Open, the question, with its options and what theory predicts for each: a late frame painted when it is nearer the hand than
the one shown; frames passed let go at once; the frames around the reader decoded from the device's kept copies, with no
network use (the owner's idea, the first candidate). What decides: a timed scroll over kept frames at several speeds.
*Also:* the session limits are 256 in all and 16 an address since 12-16 (`server/src/transport/admission.rs`); every
present-tense 64 or 1024 is corrected (`deploy/README.md` and `docs/transport/design.md` have some; search `docs/` and
`deploy/`). Dated history keeps its numbers. One more fact for `deploy/README.md`: the 16 is shared by everyone behind one public
address, and a tab closed abruptly keeps its place until the idle timeout. *Rules out:* any code change. *Check:* the gate's
link check; each corrected number read against the code; `docs/lines/client.md` and `release.md` in step.

### USAGE-ON-LIST

*Decided (the owner, 12-18):* the *Data usage* setting leaves the viewer's bar and joins the list's options, beside *what is
loaded*, *telemetry* and *about the slice* (`client/viewer/list.html`'s `#extras`). It is chosen before a series opens, so
nothing reloads. *Options, simplest first:* (a) the list writes the choice as the viewer does now (`choosePreset`, this browser's
storage) and the viewer reads it with `presetOf` unchanged; (b) the choice carried in each link as the other options are.
(a) is preferred: no new mechanism, and the choice stays kept by the browser. *Rules out:* changing the preset of an open
viewer; a second copy of the presets' names or lines (`client/view/presets.js` is the one place); any change to `?preset=` and
its two aliases, which still win over the kept choice. *Removed from the viewer:* the select, its styles, `dataUsageOn`, and
whatever only they used. A host of one series has no list: there the setting is `?preset=` alone; say so in
`client/README.md`. *Check:* the list on a phone-sized page shows the four with their lines and the kept one chosen; a
choice, then a series opened, runs under it, read from the page's report; a return to the list shows it still; `?preset=`
wins; the viewer has no setting left. Unit tests and the viewer check moved with it, mutated. The opening is not slower:
nothing is added to the viewer's path, so show that by the files it fetches, not by a timing. The gate with `--brief`.

### WINDOW-SHARE

Replaces NEARBY-REST (a window centred at a stop), withdrawn 12-18 before any start: the owner wants most of the window ahead and a
part kept behind, as first designed.

*Decided (the owner, 12-18):* three quarters of the memory window ahead of the reader and a quarter behind, in the direction of the
last steps, kept when the reader stops. `docs/adr/asking-policy.md` §4 had it ("The forward three quarters of the window
lie in the direction of the last step", assumed, never built); the release was centred until `81d82f74c` (12-11) and has been
all ahead since, which leaves nothing behind after a scroll. *Measured already* (`claude/work-ledger:docs/queue/ASK-CELLS.md`,
`docs/queue/PAGE-RUNS-VERDICT/recount.txt`; `dbts_b1` exact, window 15, 20 Mbit/s, 40 ms, 10 visits a cell), seconds of wait, all
ahead / three quarters / centred: legs of 20, 5.23 / 5.25 / 6.14; legs of 12, 0.42 / 0.10 / 0; one way, 22.26 / 22.83 / 23.40.
*What to build:* one change in `wantOrder` (`client/view/controller.js`), still the one order every preset cuts: past the reader's
frame and its group, three ahead for each one behind, each side nearest first; a side that ends gives its share to the other. The
direction changes once two steps in a row agree on the other way and is otherwise kept, so neither a stop nor a one-frame rock
moves the window; before any direction the two sides in turn, as today. In groups the share is in whole groups, with one behind
wherever the window holds three or more; the two-group floor and the held-group rule stay.
*Options:* the share as one named constant in the controller (preferred), or per preset. *Rules out:* a setting; a timer; a frame held
on the device asked of the network again. *Check:* unit tests for the share at groups of 1 and 8, at both ends of the series, after a
stop, on a rock over a group boundary (no group fetched twice) and at a turn; the trace test re-recorded; each mutated.
*Timed, the rule written in the status file before any run*, on the relay's LTE form with `lab/window-v0/jump.mjs`, interleaved: the
release's tip, the same again (A/A), this branch. Cells: forward then back at 300 and 40 ms a step; back and forth in legs of 12 and
of 20; forward, a 3 s stop, then back; one series at g 1 and one at g 8. Metrics: each step's wait by leg (median, p90), bytes, the
first picture. The share is the owner's decision, so a tie or better merges; a leg or the first picture worse than the release past
the noise rule (`docs/client/evidence/measurement-noise-floor.md`) ends the row `blocked`, with the number, for the owner.
*Docs:* a dated section in `docs/client/evidence/ask-model.md` with the limits (one tomosynthesis dataset, one emulated link,
software decode, no reader data); `asking-policy.md`, `design.md` and the glossary's *want order* in step.

*For WINDOW-SHARE-REVIEW (added 12-18 18:10):* the one leg past the rule is decided a tie (`docs/queue/WINDOW-SHARE.md`
§Decision on the blocked leg): that number alone is no blocker; say so if your own reading of the raw rows disagrees. Add
the decision to `ask-model.md` §15 in the merge. *Known conflict* with the release's tip (a test merge at `52b4bf95c`):
`docs/lines/release.md` alone; keep both sides, under its 12 288 bytes. `main` and the demo are at `52b4bf95c`; this merge
moves neither. *Read for, beyond the brief:* the held-groups-first rule after a one-step turn, which the builder added.

### SCROLL-REPORT

*Decided (the owner, 12-18):* the report carries all the data likely to be useful later, not a few sums, and every user's report is
kept. It stays one a series opening, sent at each hide and once at the fill, with no notice. *Amended 12-18, before any start: the
first text asked for counts only.*
*What:* (1) each step: when, from the opening; the frame it went to; how long its frame took to be painted, or that the reader left
before it was; cine's own steps marked or left out. (2) What the view already counts and the report drops, each named with the question
it answers, or refused with the reason. (3) Who the visit is from: a user, the team, or an automated run. `by` cannot say: the list's
box opens a series with the same `?telemetry=1` an automated run uses. Options for automated: `navigator.webdriver`, or a value of its
own in the address; for the team: a mark kept on the device, set once by an address. Automated visits are not kept by the receiver;
the team's are kept and marked.
*The words must be true:* the question shown to the user says the report holds "times, counts and the browser's kind". It must say
that it also holds how the reader moved through the slices, and a yes kept from the old words is asked again, as was done once before
(`docs/adr/telemetry-in-production.md` §8). Still no picture, patient, study, name or address.
*Bounds:* a report has a stated most bytes and says when steps were left out; the browser's beacon takes 64 KiB, the receiver 4 KiB
today. The receiver's size, its buffers and its rate limits change together, with the worst case a day derived again, since nothing
trims the log. *Easy to miss:* a new field is a new schema number, and the receiver keeps only the schemas its pattern names
(`$visit_kept` in `deploy/nginx/wt-pacs.conf.template`, 1 to 3 today); the development server has its own check. A test fails on today's
pattern. *Check:* a scripted scroll with known steps, turns and stops gives the known record; the longest visit stays in bounds; an
automated visit is not kept, a team's is and is marked; the fields' table in §8 gains its rows; each mutated. Nothing but the record is
added to a step: the waits of a fast scroll, telemetry on and off, interleaved, a tie. The gate with `--brief`.

### REPORT-STORAGE-DESIGN

*Decided (the owner, 12-18):* every user's report is kept and used to improve the product; losing a host must not lose them; automated
visits are not kept and the team's are marked (SCROLL-REPORT). Nothing is built here: the owner reads the design first.
*Where:* a new section of `docs/adr/telemetry-in-production.md`, the subject's home. *Questions, each with its options simplest first,
what rules each out, what decides it and a recommendation:* (1) the record: today's append-only log, or SQLite written by a receiver;
proposed: the raw reports stay the record, and SQLite is built from them to be read, so it can always be built again. (2) The copy off
the host, and how much is lost when a host dies: a file copied on a schedule, SQLite with streamed replicas, or a replicated SQLite;
what each needs on a small host. (3) Growth: the endpoint is public and nothing is trimmed, so what bounds the disk without losing a
user's report. (4) Reading it: the questions first (how readers move and wait, by device and link), then the queries; the team's
visits apart. (5) A feedback form beside the list's options, optional: text alone first, or attachments too. An attachment can hold a
patient's data, and anyone can post to a public form: say what each would need. (6) How long reports are kept and how one is removed,
since a person can ask. *Sources:* official pages only, quoted verbatim, each with its date; theory, derived and measured labelled.
*Rules out:* a service the operator cannot run alone as the only option; anything that names a deployed host.

### REPORT-STORAGE-DESIGN-FIX

*Plan.* *Decided:* close `docs/queue/REPORT-STORAGE-DESIGN-REVIEW/findings.md` B1, M1 and M2 in ADR §9 on
`claude/report-storage-design`, a design still, nothing built; m1 to m4 too, each a clause. *Options for B1, simplest first:* today's
file copied to a destination named by its date, so the far file only grows; or today's whole file copied each time (at most 71 MB,
derived). *Rules out:* anything that keeps a same-named destination under rsync's append mode (its manual: a receiving file not
shorter than the sender's is skipped). *M1:* restate 9.1 (b)'s rule-out as its real costs (a receiver process, Litestream as a
second), not a migration; 9.2 (b)'s cell follows; the recommendation is re-argued, not assumed. *M2:* state the rotation's order
(rename, reopen, then the closed file copied once; the 15-minute copy not during it) and source the reopen from nginx's control page
or not at all. *Checked by:* each changed claim labelled (S), (R) or (I); quotes verbatim with dates; `scripts/check_links.py` adds no
unresolved link; the line doc updated. *Rules out:* anything that names a deployed host; merging.

### REPORT-STORAGE-DESIGN-FIX-REVIEW

*Plan.* A blind review of the fix commit(s) on PR 570 against REPORT-STORAGE-DESIGN-REVIEW's findings: each of B1, M1, M2 closed,
nothing else changed but the minors, the quotes re-fetched; findings in its status file; not merged: the owner reads the design first.

### WINDOW-SHARE-FIX

*Plan.* *Decided:* close `docs/queue/WINDOW-SHARE-REVIEW/findings.md` B1 on `claude/window-share`: the held groups go first
after a turn of one frame only, as the code's comment and the docs already say; a jump against the direction (the slider, `Home`,
the cine loop's wrap) asks around the new frame at once, as the release does. *Options, simplest first:* in `show()`, a turn is a
step of one frame (modulo n) against the last, and a longer step clears it as a step the same way does; or `held` cut to the groups
within the window of the reader. *Rules out:* changing the share, the direction rule or the timed rule. *Checked by:* a unit test
(a forward run, a jump back of more than one frame, the next want's window around the new frame, at g 1 and g 8), mutated; the
trace test re-recorded if it moves; the gate. Also m1: the Decision (`docs/queue/WINDOW-SHARE.md` §Decision on the blocked leg)
into `ask-model.md` §15. Not re-timed: no timed cell jumps.

### WINDOW-SHARE-FIX-REVIEW

*Plan.* A blind merging review of PR 573 after the fix, by a session that wrote neither: B1 closed (the jump replayed, e.g. with
`docs/queue/WINDOW-SHARE-REVIEW/sim.mjs`), nothing else changed but m1; then everything WINDOW-SHARE-REVIEW's brief asks for the
merge (the known `docs/lines/release.md` conflict, both sides, under 12 288 bytes), gate green on the merged tree, CI read green.

### MAIN-BY-PR-DESIGN

*Goal (the owner, 12-20):* the release reaches `main` by an ordinary reviewed PR merge, waits for CI, and the deploy runs the commit
that is on `main`, with no push to `main` from a laptop and no rule bypassed. Nothing is built here: the owner reads the design first.
*Today (read it, do not assume it):* `.github/workflows/image.yml` builds images only on pushes to `claude/release-v0`; `deploy/deploy.sh`
pulls them by commit and refuses (exit 3) when there are none. So `main` is moved by `git push <sha>:refs/heads/main`, past the rule
"Cannot update this protected ref", which GitHub reports as "Bypassed rule violations".
*First, sourced:* GitHub's merge methods (a merge commit, squash, rebase and merge) and whether each makes new commits; whether rebase
and merge always rewrites the commit ids, even when the branch is already ahead of its base; what rulesets and branch protection allow
for a fast-forward. Official GitHub documentation only, quoted verbatim with its date.
*Options, each weighed:* (a) `image.yml` also builds on pushes to `main` (the owner's own suggestion): simple; a second build per
release and a wait before the deploy; the deployed images are rebuilt, not the ones CI tested on the release commit, so say whether the
builds are reproducible enough for that to matter. (b) On a push to `main`, the release commit's images copied in the registry to
`main`'s commit tag when the two trees are identical, no rebuild. (c) `deploy.sh` accepts a merge commit on `main` and finds the release
commit whose tree it equals. (d) The fast-forward kept, made allowed instead of bypassed, if GitHub's rules permit it. Look for others.
*For each:* what changes in `image.yml`, `deploy.sh`, `deploy/README.md` and the protection rule; CI time; what the owner does per
release; what happens when `main` has moved ahead of the release. A recommendation and what decides it.
*Rules out:* anything that names a deployed host or its address; anything built. *Checked by:* quotes verbatim with dates; each claim
about the repository's files with its path.

### MAIN-BY-PR-DESIGN-REVIEW

*Plan.* A blind review of the design on `claude/main-by-pr-design`: every GitHub quote re-fetched, each claim about `image.yml`,
`deploy.sh` and `deploy/README.md` checked against the files, the options' costs re-derived; findings in its status file; not merged.

### MAIN-BY-PR-DESIGN-FIX

*Plan.* One commit on `claude/main-by-pr-design` (PR 578) closing `docs/queue/MAIN-BY-PR-DESIGN-REVIEW/findings.md`:
B1, the ruleset in §4 requires the merge-commit method and §5/§6 and `design.md` say why (a squash or rebase leaves `main`
off the release's history; the second release's PR conflicts; shown in the findings); M1, (b)'s gain restated as the
bytes the release already ran, not bytes CI tested (`server-tests-arm64` tests the source; the gate's `deploy` job its own
build), in the evidence and `design.md`; M2, the count of PRs into `main` corrected (528, 532, 534, 566) and §6's
"what decides it" re-read with it; M3, (c)'s first-deploy cost removed (the target's own `deploy.sh` runs). Minors m1-m3
as written. Nothing else changes. *Checked by:* each finding's text against the commit; links; no host or private name.

### MAIN-BY-PR-DESIGN-FIX-REVIEW

*Plan.* A blind review of the fix commit on PR 578 against MAIN-BY-PR-DESIGN-REVIEW's findings: B1, M1, M2, M3 closed,
nothing else changed but the minors, any new quote re-fetched; findings in its status file; not merged.

### RELEASE-MINOR-FIXES (added 2026-12-21)

*Plan.* Decided: the minor findings the merged reviews left, each closed by a test, a fix or a line saying why not, on a branch from
`claude/release-v0`'s tip. From `docs/queue/SCROLL-REPORT-REVIEW/findings.md`: m1 the 2048-step memory cap gets a test; m3 a cine
paint closing a reader's step: reproduce it in a test, then fix it or document it in `docs/client/design.md` §Known limits; m4
`lab/visit-report/check.mjs` brought to schema 3 with WebDriver visits dropped, or removed if nothing runs it (named in the status
file before removal). From `docs/queue/REPORTS-BY-CHOICE-REVIEW.md`'s findings: m1 a test that a hide before the host's answer still
sends; m2 the lab check's label says `VISIT_REPORTS=0`; m3 `defaults.md`'s `?telemetry` row points at the right code. And
`docs/lines/transport.md`: the cellular sitting ran 2026-12-10 (`claude/work-ledger:docs/queue/PHONE-ROUND-SITTING-CELLULAR.md`); it
leaves the owed list for a pointer to its rows. *Rules out:* anything else. *Checked by:* the gate; each new test mutated; the comment
budget.

### RELEASE-MINOR-FIXES-FIX

*Plan.* One commit on `claude/release-minor-fixes` (PR 580) closing `docs/queue/RELEASE-MINOR-FIXES-REVIEW/findings.md`:
B1, `docs/lines/release.md` brought under the gate's 12 288 bytes by `docs/lines/README.md`'s rule (no open PR or row
dropped), then CI's `gate` on the pushed commit read green, its telemetry step included (the PR's new `telemetry-check.mjs`
checks never ran in CI). m1 as written. Nothing else changes. *Checked by:* `wc -c docs/lines/*.md`; CI's gate run read.

### RELEASE-MINOR-FIXES-FIX-REVIEW

*Plan.* A blind merging review of PR 580 after the fix: B1 closed (CI's `gate` green on the branch, the telemetry step's
new checks passing in its log), nothing else changed but m1; then merged into `claude/release-v0` as §How these rows land.
