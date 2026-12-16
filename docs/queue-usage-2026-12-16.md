# 2026-12-16 to 12-21: worker usage

Opened 2026-12-16 00:40 UTC by the Max-account usage session, at the owner's word ("why don't u start all the rows? We
have plenty of usage and we need to get going"; earlier the same night: all of `docs/design/worker-usage.md` §10, in
the order WEEK-REPORT, LEDGER-CMDS, GATE-BRIEF, HOST-CMD, LINE-DOCS-CLIENT, START-WORKER, each with its review; no
usage credits, so no cache pin). The standing rules of [`queue-2026-11-30.md`](queue-2026-11-30.md), its amendments
and the worker's procedure it cites hold here unchanged.

Closes 2026-12-21 23:59 UTC. The workers read it after the other listed files (`docs/lines/coordination.md` §Queue
files). No row here holds the lab host.

**The design these rows build** is `docs/design/worker-usage.md` on `claude/worker-usage` (not on this branch: read it
with `git show origin/claude/worker-usage:docs/design/worker-usage.md`); each brief below names its section. Already in
place, so no row redoes it: the token record (`docs/queue/usage.py`, `usage_hook.py`, `.claude/settings.json` on this
branch since `ed617021f`; on `main` through draft PR 528), checked 12-16 on a Max cloud session (`account: "max"`,
author `dary-dc`); the start check on Max (N3: three sessions at once, the payload a second turn).

## Rows

| row | not before | needs | output | latest |
| --- | --- | --- | --- | --- |
| WEEK-REPORT | 12-16 01:00 | — | `docs/queue/week_report.py` and its test on `claude/week-report` from `claude/worker-usage`; the baseline column reproduced; its status file; draft PR into `claude/worker-usage`, not merged | 12-18 12:00 |
| WEEK-REPORT-REVIEW | 12-16 01:00 | WEEK-REPORT done | findings in its status file; fixes only for a blocker it states | 12-19 12:00 |
| WEEK-REPORT-FIX-REVIEW | 12-16 02:00 | WEEK-REPORT-REVIEW done | a session that wrote none of WEEK-REPORT, its review or the fix: B1 closed (both stamp forms read, an unreadable line stops the script; the fix's test fails on 73cf7f555 and passes on 32703a4ab), nothing else changed; with no blocker, claude/week-report fast-forwarded to 32703a4ab (never the findings commit 2b31a866f, never forced); findings in its status file | 12-17 12:00 |
| LEDGER-CMDS | 12-16 01:00 | — | `docs/queue/ledger.py` (`take`, `beat`, `done`) and its tests on `claude/ledger-cmds` from `claude/work-ledger`; the replay; its status file; draft PR into `claude/work-ledger`, not merged | 12-18 20:00 |
| LEDGER-CMDS-REVIEW | 12-16 01:00 | LEDGER-CMDS done | the same | 12-19 20:00 |
| GATE-BRIEF | 12-16 01:00 | — | `claude/gate-brief` from `claude/release-v0`: `scripts/gate.sh --brief` and `--log`; its status file; draft PR into `claude/release-v0`, not merged | 12-18 12:00 |
| GATE-BRIEF-REVIEW | 12-16 01:00 | GATE-BRIEF done | the same | 12-19 12:00 |
| HOST-CMD | 12-16 01:00 | LEDGER-CMDS-REVIEW done | `docs/queue/host.py` (`hold`, `free`, `run`) and its tests on `claude/host-cmd` from `claude/ledger-cmds`; its status file; draft PR into `claude/work-ledger`, not merged | 12-20 12:00 |
| HOST-CMD-REVIEW | 12-16 01:00 | HOST-CMD done | the same | 12-21 12:00 |
| LINE-DOCS-CLIENT | 12-16 01:00 | — | `claude/line-docs-client` from `claude/release-v0`: `docs/lines/client.md` in N4's order, finished entries out; the map; its status file; draft PR into `claude/release-v0`, not merged | 12-18 20:00 |
| LINE-DOCS-CLIENT-REVIEW | 12-16 01:00 | LINE-DOCS-CLIENT done | the same | 12-19 20:00 |
| LINE-DOCS-CLIENT-FIX-REVIEW | 12-16 02:00 | LINE-DOCS-CLIENT-REVIEW done | a session that wrote none of LINE-DOCS-CLIENT, its review or the fix: PRs 389, 394, 395, 397, 400 back in client.md as open, map l.615 and l.824 corrected, the two minors, nothing else changed; with no blocker, claude/line-docs-client fast-forwarded to abab67a3d (never forced); findings in its status file | 12-17 12:00 |
| SETTINGS-CAP | 12-16 01:00 | — | `"bashOutputMaxChars": 10000` added to `.claude/settings.json` on `claude/settings-cap` from `claude/usage-settings`; its check; its status file; draft PR into `main`, not merged | 12-17 20:00 |
| SETTINGS-CAP-REVIEW | 12-16 01:00 | SETTINGS-CAP done | the same | 12-18 20:00 |
| START-WORKER | 12-16 01:00 | — | `claude/start-worker` from `main`: `ledger-push.yml`, `start-worker.yml`, the fired task's prompt as text for the owner; checks; its status file; draft PR into `main`, not merged | 12-20 12:00 |
| START-WORKER-REVIEW | 12-16 01:00 | START-WORKER done | the same | 12-21 12:00 |
| CMDS-FIX | 12-16 02:00 | — | on `claude/host-cmd` (it carries `claude/ledger-cmds`): LEDGER-CMDS-REVIEW's F1 and F2, HOST-CMD-REVIEW's M1 and M2; each test fails before and passes after, each mutated; its status file; PR 535 updated, not merged | 12-17 12:00 |
| CMDS-FIX-REVIEW | 12-16 02:00 | CMDS-FIX done | blind (a session that wrote none of LEDGER-CMDS, HOST-CMD, their reviews or the fix): the four closed, nothing else changed; with no blocker, `claude/host-cmd` merged into `claude/work-ledger` `--no-ff` (closes PRs 531 and 535); findings in its status file | 12-17 20:00 |
| START-WORKER-FIX | 12-16 02:00 | — | on `claude/start-worker`: START-WORKER-REVIEW's F1 and F2, each mutated; `actionlint`; its status file; PR 532 updated, not merged | 12-17 12:00 |
| START-WORKER-FIX-REVIEW | 12-16 02:00 | START-WORKER-FIX done | blind: F1 and F2 closed, the guard tests re-run, nothing else changed; findings in its status file; no merge (PR 532 goes into `main`, the coordinator's) | 12-17 20:00 |
| LINE-DOCS-PROPOSALS | 12-16 02:00 | — | `claude/line-docs-proposals` from `claude/release-v0`'s tip: `docs/lines/proposals.md` as LINE-DOCS-CLIENT did `client.md`; the map; its status file; draft PR into `claude/release-v0` | 12-17 20:00 |
| LINE-DOCS-PROPOSALS-REVIEW | 12-16 02:00 | LINE-DOCS-PROPOSALS done | blind, as LINE-DOCS-CLIENT-REVIEW; with no blocker, merged into `claude/release-v0` `--no-ff`, the gate green on the merged tree; findings in its status file | 12-18 12:00 |
| LINE-DOCS-RELEASE | 12-16 02:00 | — | `claude/line-docs-release` from `claude/release-v0`'s tip: `release.md`, `plan.md`, `transport.md` and `codecs.md` in `docs/lines/` the same way; one map; its status file; draft PR into `claude/release-v0` | 12-17 20:00 |
| LINE-DOCS-RELEASE-REVIEW | 12-16 02:00 | LINE-DOCS-RELEASE done | the same as LINE-DOCS-PROPOSALS-REVIEW | 12-18 12:00 |
| LINE-DOCS-COORD | 12-16 02:00 | — | `claude/line-docs-coord` from `claude/work-ledger`: `docs/lines/coordination.md` the same way, by its own brief; the map; its status file; draft PR into `claude/work-ledger` | 12-17 20:00 |
| LINE-DOCS-COORD-REVIEW | 12-16 02:00 | LINE-DOCS-COORD done | blind, as LINE-DOCS-CLIENT-REVIEW; with no blocker, merged into `claude/work-ledger` `--no-ff`; findings in its status file | 12-18 12:00 |
| LINE-SIZE-CHECK | 12-16 02:00 | LINE-DOCS-PROPOSALS-REVIEW done, LINE-DOCS-RELEASE-REVIEW done | `claude/line-size-check` from `claude/release-v0`'s tip: N4's size check per line file in `scripts/gate.sh`; mutated; its status file; draft PR into `claude/release-v0` | 12-18 20:00 |
| LINE-SIZE-CHECK-REVIEW | 12-16 02:00 | LINE-SIZE-CHECK done | the same as LINE-DOCS-PROPOSALS-REVIEW | 12-19 12:00 |
| WORKER-PROMPT | 12-16 02:00 | CMDS-FIX-REVIEW done | `claude/worker-prompt` from `claude/work-ledger`: the worker's procedure names the commands for the steps they replace; the worker prompt as text; its status file; draft PR into `claude/work-ledger` | 12-18 12:00 |
| WORKER-PROMPT-REVIEW | 12-16 02:00 | WORKER-PROMPT done | blind: every changed step read against its command and tests, nothing else changed; with no blocker, merged into `claude/work-ledger` `--no-ff`; findings in its status file | 12-18 20:00 |
| WORKER-PROMPT-FIX | 12-16 03:00 | WORKER-PROMPT-REVIEW done | on `claude/worker-prompt`: WORKER-PROMPT-REVIEW's B1 (and m1 if cheap), a test failing on 3418e7b2d first, mutated; its status file; PR 541 updated, not merged | 12-18 12:00 |
| WORKER-PROMPT-FIX-REVIEW | 12-16 03:00 | WORKER-PROMPT-FIX done | blind (a session that wrote none of WORKER-PROMPT, its review or the fix): B1 closed, its test failing without the fix, nothing else changed; with no blocker, `claude/worker-prompt` merged into `claude/work-ledger` `--no-ff`; findings in its status file | 12-18 20:00 |

"The same" for a review: findings in its status file; fixes only for a blocker it states; blind, by a session that
wrote none of what it reads.

## Briefs

Each opens with its plan (N2): what is decided, the options, what rules each out, how it is checked.

### WEEK-REPORT

N1's report. *Decided:* the report of N1, with the baseline's commands (`docs/queue/usage/week-2026-12-21.md`).
*Measured 12-15/16:* the allowance is only in the sessions' `rate_limit_event`s, read with `list_events` by a session on
the Max account, one call per record's `remote_session` (N1, *Checked 12-15 on the Max account*), so the script reads
them from a file that session writes; it calls no API itself. *Options:* one script over the ledger, the `claude/usage`
records (`account: "max"` only) and that file. *Rules out:* a number without its command. *Check:* run on the baseline
period, it reproduces the baseline column exactly; a record with `account: "pro"` or none is left out, and named.
**Review:** the baseline column reproduced; one mutant that keeps a `pro` record.

### LEDGER-CMDS

N6. *Decided:* the commands do what the procedure's steps 1 to 5 and 7 and a heartbeat do today, the same writes in one
step, and the three of N6's added table: times and `by:` from the clock and the session, the status file's header, a
stalled row's Resume. *Measured 12-15:* no duplicate claim in the baseline; the gain is steps, not races. *Options:* one
script with subcommands, using `due.py` for the pick. *Rules out:* any write the procedure does not make. *Check:* on a
throwaway origin, a lost race (two `take` of one row) leaves one claim and moves the loser to the next row once; the
replay: at the parent of each of the 522 claim commits since 12-06 00:00 UTC, `take ROW` writes the status file the real
claim wrote, field by field, the time and the session aside; `done` writes one `DONE.log` line, never two. Each conflict
check mutated. **Review:** the replay re-run; two mutants of its own on the rebase and retry path.

### GATE-BRIEF

N7. *Decided:* N7, with `--log <path>` writing the log where the row keeps it. *Options:* `--brief` prints
`GATE OK in N s` and the skipped list on success, today's output plus the log's path on failure. *Rules out:* a failure
that reads differently. *Check:* the gate run with and without `--brief` on one tip, its output bytes both ways; a
failing step forced, both outputs identical up to the path line. **Review:** the forced failure re-run; one mutant that
drops a line of the failing step's output.

### HOST-CMD

N6. *Decided:* `hold` and `free` take and free `HOST-LOCK.md` as `queue-2026-12-09.md` §The host is one at a time does;
`run` blocks at most 9 minutes per call and prints one line. *Options:* one script beside `ledger.py`, reusing its push
and retry; `run` polls `lab-host/results` with `git fetch` every 30 s. *Rules out:* anything naming the host. *Check:* a
throwaway origin with fake `lab-host/jobs` and `lab-host/results` branches: a job answered, a job still running at 9
minutes, a stale hold, two holders racing. Each mutated. **Review:** the tests re-run; the output read for anything that
names the host.

### LINE-DOCS-CLIENT

N4. *Decided:* N4's order (§Plan under about 4 KB, Goal, One view, In flight, PRs, Owed runs, Waits for the owner,
Pointers), finished entries out, left to git (no dated archive: the simpler of §7's two). *Measured:* 111 963 bytes at
`600b96832`. *Rules out:* an open item lost. *Check:* the map, one line per removed entry, "done at <commit or PR>" or
"moved to <file>"; the new file's size. No gate size check in this row: `proposals.md`, `release.md` and
`coordination.md` would fail it today. **Review:** every removed entry found in the map and at its commit; every open
item, owed run and wait still in the file.

### SETTINGS-CAP

N5, the output cap only (the owner, 12-16: no usage credits, so no `promptCacheTtl`). *Decided:* the hook and status
line are in (see the head of this file). *Rules out:* any key a cloud session refuses. *Check:* one session started on
the branch in the workers' environment: a Bash call printing more than 10 000 characters returns a preview and a path;
its record on `claude/usage` (`account: "max"`). The same line on `claude/work-ledger` is the owner's to add after the
merge. **Review:** the key read against the settings reference; the check re-run.

### START-WORKER

N3. *Decided:* N3 as written, with its two guards. *Measured 12-15 on Pro and 12-16 on Max (N3):* the fired text
arrives as a second turn, so the fired task gets its own prompt (no payload: reply `waiting` and end), and the backup
timer stays a separate task with today's prompt; Max ran three fired sessions at once. *Options:* as in
`docs/design/plans-and-starts.md` §2 (on this branch). *Rules out:* a token reachable from the work branch. *Check:*
`actionlint` on both files; the three conditions of guard 1 and the row-name pattern each mutated and shown to block;
guard 2 read against the start job's script (one POST per row, at most one re-fire, after 10 minutes without a claim).
After the owner merges and makes the token: `docs/queue/usage/start_check.sh` (on `claude/worker-usage`), then one real
push starts `ledger-push`, and `start-worker` fires one row. **Review:** a fork's pull request carrying a workflow named
`ledger-push`: shown not to reach `start` (by reading the conditions, and on a scratch repository if one is available).
The fired prompt read against the second-turn finding.

## The adoption rows (appended 2026-12-16 about 03:00 UTC)

Appended by the local coordinating session at the owner's word ("proceed with the plan u proposed. U do the merges",
12-16 about 02:55 UTC). The first run's rows built the tools; none saves anything until it is merged and the workers use
it. These rows fix what the reviews found, shorten the remaining line docs, and change the worker's procedure to use the
commands. Merged by the coordinator before these rows: PRs 528 and 534 into `main`, 529 into `claude/worker-usage`, 530
and 533 into `claude/release-v0`. A review row that merges does so under this word: `--no-ff`, never forced, never
`main`. Nothing here changes what a session decides (the brief's §4 stays later).

### CMDS-FIX

*Decided:* the four findings, verbatim in `docs/queue/LEDGER-CMDS-REVIEW.md` and `docs/queue/HOST-CMD-REVIEW/findings.md`.
F1: `take` refuses a row whose state is `blocked` (step 4 never picks one). F2: a test in `ledger_test.py` that two
finishes at once keep both `DONE.log` lines, killing the review's `stale-log-on-rebuild` mutant. M1: a hold whose
heartbeat line is empty counts from its `since`, not taken at once. M2: tests for a repeated job id within one minute and
for `wait` on a job never asked. *Rules out:* any other change. *Check:* each new test fails on `1b91d9d73` and passes
on the fix; the replay and every earlier test re-run; the reviews' surviving mutants re-run. Push to `claude/host-cmd`
(fast-forward only); `claude/ledger-cmds` is left where it is. **Review:** the same, re-run blind.

### START-WORKER-FIX

*Decided:* START-WORKER-REVIEW's F1 (`ready` lists only rows whose not-before has passed and whose needs are met, as the
procedure's step 4 reads them) and F2 (a failed fetch of a row's status file counts as claimed: nothing fired, the
failure printed). *Rules out:* a change to the guards. *Check:* a test per finding failing before and passing after;
the guard test re-run; `actionlint`. The owner's steps in `docs/worker-start.md` stay as written. **Review:** the same.

### LINE-DOCS-PROPOSALS, LINE-DOCS-RELEASE, LINE-DOCS-COORD

N4, as LINE-DOCS-CLIENT's brief above, read with LINE-DOCS-CLIENT-REVIEW's blocker in mind: an open draft PR, owed run
or wait is never "done"; check each against GitHub and git before removing it. Sizes at the row's start in its status
file, and after. LINE-DOCS-COORD keeps whole §Queue files, §How the coordinator works (every standing rule) and the
newest §Resume; older §Resume sections leave the file, mapped. A conflict when its review merges into the live ledger is
resolved by keeping the new order and any section written after the branch was cut. **Review:** as
LINE-DOCS-CLIENT-REVIEW; it merges only with no blocker.

### LINE-SIZE-CHECK

N4's gate check: `scripts/gate.sh` fails when a file in `docs/lines/` is over 12 288 bytes, naming it and its size.
*Check:* the gate on the tip passes; one oversize file makes it fail with that line (mutated: the check removed, the
limit raised). **Review:** the same, re-run.

### WORKER-PROMPT

N6 and N7 in the worker's procedure (`docs/queue-2026-11-24.md`, The worker's procedure and No work lost): each step a
command now does names the command (`ledger.py take`, `beat`, `done`; `host.py hold`, `free`, `run`, `wait`), and a code
row runs `scripts/gate.sh --brief --log <its folder>/gate.log` where the branch's gate has `--brief`. The worker
prompt: `docs/queue/usage/worker-prompt.txt` on this branch holds the queue worker's prompt as it runs today (copied
from the task 12-16); change it only where a command replaces a step. *Rules out:* any change to what a worker
reads before deciding, its model, effort or checks (§4, later). *Check:* one past row's claim, heartbeat and finish done
with the commands on a throwaway origin, following the new text word for word. The coordinator applies the prompt to the
worker task after the review. **Review:** every changed step against its command and tests; nothing else changed.

### WORKER-PROMPT-FIX (appended by WORKER-PROMPT-REVIEW, 12-16: blocker B1; m1)

`docs/queue/WORKER-PROMPT-REVIEW/findings.md`. B1: the prompt's `HOST_WAIT_SECONDS=1800` lets a waiting row's hold on
the lab host pass `host.py`'s `STALE_SECONDS` between two waits. Close it either in the prompt (a wait no longer than
`STALE_SECONDS - BEAT_SECONDS` less a turn's margin) or in `host.py` (`wait_for` beats the hold while it waits); a
test that fails on 3418e7b2d, mutated. m1 (the gate log needs a ledger checkout no command provides) if cheap.
*Rules out:* anything else in the procedure or prompt. **Review:** WORKER-PROMPT-FIX-REVIEW.

### WORKER-PROMPT-FIX-REVIEW (appended by WORKER-PROMPT-REVIEW, 12-16)

Blind: B1 closed (its test fails without the fix), m1 as decided, nothing else changed; with no blocker, merge
`claude/worker-prompt` into `claude/work-ledger` `--no-ff` under the adoption rows' word, gate green.
