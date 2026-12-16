# LEDGER-CMDS: `ledger.py take`, `beat`, `done`

Brief: `docs/queue-usage-2026-12-16.md` §LEDGER-CMDS; design `docs/design/worker-usage.md` N6 and its added table
(on `claude/worker-usage`). Built 2026-12-16 on `claude/ledger-cmds` from `claude/work-ledger` `b6d9a5451`.

## What it does

| command | writes (one commit on `claude/work-ledger`, pushed) | refuses |
| --- | --- | --- |
| `take [ROW] [--fable]` | `docs/queue/<ROW>.md`: a new header (`state`, `started`, `heartbeat`, `by`, `outputs: (none yet)`, `## Resume`, `## Result`), or for a stalled row: `state`, `heartbeat`, `by` and a line on top of the Resume, `started`, `outputs` and the old Resume kept. Prints the row's table line, its brief, and for a resume the old Resume and the output branch's tip | a row running, done, blocked, or in any other written state; with no ROW, rows `due.py` does not list as `none` or `stalled`, Fable rows unless `--fable` (and only those with it), a review of a row whose `by:` is this session |
| `beat ROW ["line"] [--outputs T]` | `heartbeat`, the line on top of the Resume, `outputs` | a row not started, or held by another `by:` |
| `done ROW --state done\|blocked --result F [--outputs T]` | `state`, `heartbeat`, `outputs`, the Result section, and one `DONE.log` line `<UTC> ROW state` in the same commit | the same as `beat`; a result over 15 lines. Run again on a row already in that state: writes nothing |

Times are the clock's (`YYYY-MM-DD HH:MM UTC`), `by:` the last 8 characters of `CLAUDE_CODE_REMOTE_SESSION_ID` (else
`CLAUDE_CODE_SESSION_ID`; neither: refuses). Commits are dary-dc's. The work tree is not touched: the commit is built on
the fetched tip in a temporary index and pushed by hash.

**Conflict checks**, the procedure's step 5 made exact: a rejected push fetches and builds again on the new tip, up to 4
times. For `take`, if the row's status file at the new tip differs from what it first read, the claim is dropped
(`lost:`); with no ROW named it moves to the next due row once, and stops on a second loss. `beat` and `done` re-check
the holder on every rebuild, so they never write over another session's claim.

**Not done by `take`** (the procedure's, left to the session): the 20-minute rule on moved inputs, the "one Fable row
running at a time" count, the busy limit of step 3. `changed` and `fix` (N6's table) are not in this row.

## Checks

* **Tests** (`docs/queue/ledger_test.py`, 11, about 6 s; *measured*): a throwaway bare origin with two clones; a git
  `pre-push` hook in one clone runs the other's command between fetch and push, so the race is real, not simulated.
  Two `take` of one row leave one claim and move the loser to the next row once; a second loss stops; a named row
  that loses stops; an unrelated push is rebuilt over; running and done rows refused; a stalled resume keeps its
  history; Fable rows; `beat` and `done` only by the holder; `done` writes one `DONE.log` line, twice-run writes none.
* **Mutants** (`mutants.sh`, `mutants.txt`; *measured*): each conflict check broken on purpose (the lost-race
  check, the takeable check, move-once, the holder check, done-twice, the stall threshold, rebuild-on-reject, the
  Fable check): **8 of 8 killed**. The Fable mutant first survived; the test was made to tell.
* **Replay** (`replay.py`, `replay.txt` on `da543e44f` the design's ref, `replay-tip.txt` on `b6d9a5451`; *measured*):
  at the parent of every claim since 2026-12-06 00:00 UTC, `ledger.claimed()` against what the commit wrote, field by
  field, times and `by:` aside; and at every commit adding a `DONE.log` line, `ledger.finished()` and `with_line()`.

## Replay, on `da543e44f` (3 012 commits since 12-06 00:00 UTC)

A claim is found by its effect, not its subject: a status file that says `started` after the commit and was absent,
not started, or stalled before it. That finds 653 commits; 517 subjects read `ROW: claim…` (N6 says 522; its
definition differs and is not restated there). 68 more commits rewrite `by:` under a running claim without a new
`started` (token corrections, N6's added table): not claims, not counted.

| kind | n | take's decision | fields as the real claim wrote them |
| --- | --- | --- | --- |
| new | 631 | claims, 631 of 631 | `state` 631/631. Header: 9 real files lacked a field (hand-made by the coordinator); take writes all five. `## Resume` missing in 7 real. `## Result` written at claim time by 204 real, 427 added it later; take writes it (the schema, N6's table). `outputs`: 107 wrote "(none yet)"; **524 wrote a planned output in free text**, which take cannot know: it writes "(none yet)" and the session sets it with `beat --outputs` |
| stalled resume | 10 | claims, 10 of 10 | `started`, `outputs` and the old Resume kept: 10 of 10 as the real resume did |
| blocked, re-taken | 3 | refuses, 3 of 3 | not worker claims: the coordinator's re-queues (`c7a9635d7`, `fcf321547`, `bdf599b9e`), each later taken as a stalled resume (LEDGER-CMDS-REVIEW F1; refused since CMDS-FIX) |
| **duplicate** | **4** | **refuses, 4 of 4** | a second session overwrote a running claim (12-06 12:29 EXACT-SWAP-DESIGN-FIX-2-REVIEW, 12-06 15:23 SURVIVAL-KIT-REVIEW, 12-07 00:11 DBT-HW-TRY-REVIEW, 12-07 16:17 NET-CLIENT-ACTIONS); each repaired by hand in a later commit (4 repairs, not counted as claims) |
| other written state | 1 | refuses | TCP-IDLE-CHECK 12-11 19:04, from `state: rule committed, nothing run` |

**The baseline said no duplicate claim; that holds for its period** (12-10 14:30 to 12-12 20:31). Over the whole
period since 12-06 there were 4, all before 12-08, and `take` refuses each.

**`done`**: 197 commits add `DONE.log` lines (195 one line, one the coordinator's three, one the file's creation).
Of 196 lines read (2 written without a time: H3-OUTAGE, H2-ARM-RUN), `done` writes exactly one line where the real
commit did, 196/196; run again at the commit it writes nothing, 196/196; the status file's state is written in the same
commit, 196/196. In **9** the finishing commit changed `by:` (a hand-typed token that differed from the claim's, or
another session): `done` refuses there, since `by:` would not match. With `take` writing `by:` from the session, the
first cause does not arise; a different session must claim the row as a resume first.

## Fixtures and their limits

* The throwaway origin is local (a bare repository on disk); GitHub's own rejection message and latency are not
  exercised. The rejection path is git's non-fast-forward, the same one GitHub returns.
* The replay calls `ledger.claimed()`, `finished()` and `with_line()` directly on historical files with the commit's
  time; it does not push. The pushing path is covered by the tests, not the replay.
* `due.py`'s pick is used as is; the replay does not re-check which row `take` with no ROW would have picked (the
  QUEUE-LEAN replays did that for `due.py`).
* `scripts/gate.sh --quick --no-browser` stopped at its prerequisites on this ledger branch (no built client wasm);
  the change touches only `docs/queue/`. `scripts/comment_budget.sh`: these files are within budget.
* Used for real once: this row's own heartbeats were written with `ledger.py beat`.
