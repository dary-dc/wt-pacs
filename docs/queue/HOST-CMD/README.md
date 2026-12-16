# HOST-CMD: `host.py hold`, `free`, `run`, `wait`

Brief: `docs/queue-usage-2026-12-16.md` §HOST-CMD; design `docs/design/worker-usage.md` N6 and §10 HOST-CMD (on
`claude/worker-usage`). The rule it makes a command: `docs/queue-2026-12-09.md` §The host is one at a time. The job's
form: `docs/design/lab-host.md` §2 (on `claude/lab-host`). Built 2026-12-16 on `claude/host-cmd` from
`claude/ledger-cmds` `002c7477a` (PR 531, not merged), whose push and retry it reuses.

## What it does

| command | writes | refuses |
| --- | --- | --- |
| `hold ROW` | `docs/queue/HOST-LOCK.md` on `claude/work-ledger`: `held by: ROW`, `since`, `heartbeat`; `last:` kept. Run again by the holder: the heartbeat only. A hold whose heartbeat (its `since` when the heartbeat line is empty) is 60 minutes old or more is taken, with `taken: from X's stale hold (heartbeat ...)` | another row's hold under 60 minutes old (prints who and since when); a hold with neither line readable |
| `free ROW ["note"]` | `held by: (free)`, and `last: ROW, <since> to <now>: note` | a row that does not hold the host |
| `run ROW WORD SCRIPT [ARG...] --commit REV [--timeout S]` | `jobs/<YYYYMMDD-HHMM>-WORD.json` on `lab-host/jobs`, the four keys exactly (`commit` resolved to 40 hex), then waits as `wait` does | a row not holding the host; what the runner would refuse (word or script outside `[a-z0-9-]+`, an argument outside `[A-Za-z0-9._:=/-]{0,128}`, a timeout outside 1 to 3 600, a commit on no fetched remote branch, `lab/host/SCRIPT.sh` absent at the commit); a job id already asked |
| `wait ROW JOB` | polls `lab-host/results` with `git fetch` every 30 s for up to 9 minutes; when `results/JOB/status.json` lands, copies every file under `results/JOB/` to `docs/queue/ROW/JOB/` on `claude/work-ledger` by object name (byte for byte), once | a job not on `lab-host/jobs`; a row not holding the host |

Each prints one line: `JOB answered: exit N[, timed out]; copied to docs/queue/ROW/JOB/` (or `refused (why)`, `the
runner crashed during it`, `withheld by the scrub (kind)`), exit 0; or `JOB still running after 9 min: host.py wait
ROW JOB`, exit 3. `run` and `wait` beat the hold when its heartbeat is 30 minutes old, so a row that waits in 9-minute
calls never lets its hold go stale. Nothing it writes or prints names the host: it handles row names, job ids and what
the runner already scrubbed.

**Changed in `ledger.py`** (three lines' worth): `fetch` and `publish` take a branch (default `claude/work-ledger`), and a
file may be given as `Blob(sha)` to copy an object without decoding it. `ledger_test.py` passes unchanged (11).

**Not done** (left to the session): checking that ROW is the session's own claim (the lock names rows, not sessions,
as the procedure wrote it); `HOST_WAIT_SECONDS` and `HOST_POLL_SECONDS` exist for the tests only.

## Checks

* **Tests** (`docs/queue/host_test.py`, 13, about 20 s; *measured*): a throwaway bare origin with `claude/work-ledger`,
  fake `lab-host/jobs` and `lab-host/results` branches (orphans, as the runner's are) and a product branch carrying
  `lab/host/probe.sh`; the fake runner is the test pushing `results/<job>/`. A job answered (spec checked key by key,
  copies compared byte for byte, a non-ASCII `out.txt`); a job still running at the limit (exit 3, then `wait` copies
  it, a second `wait` writes nothing); a stale hold taken and a 59-minute one refused; two holders racing (a `pre-push`
  hook in one clone runs the other's `hold` between fetch and push, so the race is real): one holds, the loser writes
  nothing; an unrelated push rebuilt over; `run` without the hold; six inputs the runner would refuse; the hold beaten
  by `run` when 40 minutes old; a refused job reported as such. Added by CMDS-FIX: a hold with an empty heartbeat
  line (from its `since`: 59 minutes refused, 61 taken, neither readable refused); a job id repeated in one minute
  refused; `wait` on a job never asked refused (`docs/queue/CMDS-FIX/`).
* **Mutants** (`mutants.sh`, `mutants.txt`; *measured*): each check broken on purpose (the fresh-hold check, the
  stale threshold, the stale note, free's holder check, run's holder check, the hold's beat age, the pushed-commit
  check, the script check, the argument check, the wait limit, copy-once, the byte copy, the refusal's summary, the
  re-read of the lock on a rejected push): **14 of 14 killed**.
