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
