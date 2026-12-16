# LEDGER-CMDS-REVIEW: findings

Blind review of LEDGER-CMDS: `docs/queue/ledger.py`, `ledger_test.py` and `docs/queue/LEDGER-CMDS/` on
`claude/ledger-cmds` at `002c7477a` (draft PR 531 into `claude/work-ledger`), against the brief in
`docs/queue-usage-2026-12-16.md` §LEDGER-CMDS and `docs/design/worker-usage.md` N6 on `claude/worker-usage`.
Read 2026-12-16 01:47 to 01:52 UTC. Nothing in the reviewed branch was changed.

The brief, verbatim: "Blind. The replay re-run; two mutants of your own on the rebase and retry path."

## 1. Re-runs (measured)

* `python3 -I ledger_test.py`: `ok`, 11 tests, 6.1 s.
* `sh LEDGER-CMDS/mutants.sh`: 8 of 8 killed, as `LEDGER-CMDS/mutants.txt` says.
* The replay, `python3 docs/queue/LEDGER-CMDS/replay.py` from the repository root at its default
  (`da543e44f`, since `2026-12-06 00:00 +0000`): output identical byte for byte to `LEDGER-CMDS/replay.txt`
  (`cmp`), 906 lines, 35.6 s. It needs the ledger's history back to 12-06: on a shallow clone it stops with
  `ValueError: not enough values to unpack` at the first commit with no parent in view, which says nothing about
  the cause (`git fetch --shallow-since=2026-12-04 origin claude/work-ledger` fixed it here).

## 2. The four refused "duplicate claims" (measured, from `git log` and `git show` on `claude/work-ledger`)

The replay's claim, verbatim from `docs/queue/LEDGER-CMDS.md` §Result: "4 real duplicate claims (12-06, 12-07, each
repaired by hand) refused." The baseline (`docs/queue/usage/week-2026-12-21.md` on `claude/worker-usage`), verbatim:
"duplicate claims (two sessions on one row at once) | 0. Rows claimed more than once: 2, each claim after a `blocked`
or a stall", over its "Baseline period: 2026-12-10 14:30 to 12-12 20:30 UTC".

| row | first claim (by) | second claim (by) | gap | repair commit, 1st claim restored |
| --- | --- | --- | --- | --- |
| EXACT-SWAP-DESIGN-FIX-2-REVIEW | `6e53bd40e` 12-06 12:28:16 (NHi1Bxps) | `fa6664fb6` 12:29:01 (1FqhMjss) | 45 s | `ddba79571` 12:29:17 |
| SURVIVAL-KIT-REVIEW | `daa3fcb19` 12-06 15:22:26 (BREavs2G) | `28b491375` 15:23:16 (DGbGdywF) | 50 s | `2b2ce8a93` 15:23:25 |
| DBT-HW-TRY-REVIEW | `61ca33502` 12-07 00:10:33 (Nqw7NY7R) | `2973b5625` 00:11:25 (2mAy2XeT) | 52 s | `1044af08d` 00:11:36 |
| NET-CLIENT-ACTIONS | `d47928cf8` 12-07 16:16:59 (814rmZG3) | `0c139dcb7` 16:17:10 (VJ5mz1t1) | 11 s | `8e1a2e657` 16:17:25 |

Each of the four is a **true duplicate**: at the second claim's parent the row was `state: started` with a heartbeat
of the minute before, by another session (running, not stalled, not blocked), and the second session overwrote it.
None is a resume after `blocked` or a stall. All four fall on 12-06 and 12-07, **before the baseline period**, so the
baseline's 0 stands for its period and the replay's 4 stand for its wider one: the two do not contradict each
other. What does not carry over is the brief's line "no duplicate claim in the baseline; the gain is steps, not races"
read as a property of the ledger: over 12-06 to 12-15 there were four races, each caught by its first claimant within
16 s (*derived*, from the commit times). The baseline's own method (a `ROW: claim` subject counted twice) would list
these four rows; the classification as a race comes from the `by:` and heartbeat at the parent, as above.

## 3. Findings

**F1, the replay's "3 blocked re-takes claimed as history did" are not worker claims** (measured). The three commits
it counts as claims of a blocked row are the coordinator's: `c7a9635d7` "HOST-OUTAGE unblocked: …", `fcf321547`
"H2-ARM-RUN re-queued as a stalled resume: the host is free", `bdf599b9e` "Coordinator: … SMALL-XFER-CAUSE re-queued
as a stalled resume (host free)". A re-queue writes `state: started` with an *old* heartbeat so the row reads
stalled (`fcf321547` wrote heartbeat 18:07 at 19:57), and a worker then claims it as a stalled resume (`2b9166b3c`,
`10580f3c8`, both in the replay as "stalled ok"). `claimed()` writes the heartbeat *now* and `by:` the caller, so the
same command used for a re-queue would leave the row running under the coordinator's token and no worker would take
it. The replay passes these because it compares fields "times and `by:` aside", the two fields that make a re-queue
what it is. And `take ROW` accepts a blocked row (`if st not in ("none", "stalled", "blocked")`), which the
procedure's step 4 never picks (stalled, or no status file): a write the procedure does not make, which the brief
rules out. Suggested: refuse `blocked` in `take`, or name the re-queue as the coordinator's own command; relabel the
three in the README.

**F2, a racing finish can lose another row's `DONE.log` line, and no test would see it** (mutant, measured).
`done` rebuilds on the new tip after a rejected push; the only race test (`test_done_one_line`) races it against a
`beat`, which does not touch `DONE.log`. Mutant `stale-log-on-rebuild` (the log read once, kept across rebuilds)
survives `ledger_test.py`; with it, two finishes at once keep only the second line
(`['… EARLIER done', '… ONE done']`, TWO's lost). `ledger.py` itself is right: `race_test.py` here passes on it and
kills the mutant. Suggested: move that test into `ledger_test.py`. `DONE.log` is what fires the next worker
(procedure step 7), so a lost line is a missed start, not a cosmetic loss.

**F3, a lost race re-reads `due.py` on a fresh fetch, and no test tells it from a stale one** (mutant, measured;
consequence *theory*). Mutant `stale-due-on-move` (the move picks from the tip read before the race) survives. It is
near-equivalent: `claim` reads the status file again at the tip it pushes onto, so a stale pick at worst spends the
one move on a row someone else has just taken, and the take ends with `lost:` where it could have claimed. Not worth
a test on its own; listed so the next reader knows it was tried.

**F4, minor** (read). `publish` treats any failed push as a lost race and retries four times; a refused push for
another cause (auth, a protected ref) is reported as "push rejected 4 times", without git's message. The README's
Limits name the local origin; this is where that limit would show first.

Mutant `stale-base-on-retry` (one fetch before the retry loop, so every retry pushes onto the old tip) is killed by
`test_unrelated_push_is_rebuilt` and the race tests.

## 4. Verdict

The commands do what the brief asks, and the replay re-runs exactly. Two corrections before the procedure names
them: F1 (blocked rows, and the replay's label for the coordinator's re-queues) and F2 (the missing test of two
finishes at once). F3 and F4 need nothing now.

## Fixtures and limits

* The reviewed code at `002c7477a`; the ledger at `da543e44f` for the replay; `claude/work-ledger` history fetched
  back to 12-04 (shallow before that).
* Mutants and `race_test.py` run on the worker's own throwaway local origin (`ledger_test.Origin`: a bare repository
  and two clones in a temporary directory, races made by a pre-push hook). Not GitHub: its rejection messages, rate
  limits and latency are untested here, as in the reviewed row.
* The four races are classified from commit times, `by:` and heartbeat fields; the sessions' transcripts were not read.
* `gate.sh` not run (nothing under `server/` or the client changed); `scripts/comment_budget.sh` lists no file of this
  review over budget.

Files: `mutants.sh` (usage `mutants.sh DIR`, DIR the reviewed `docs/queue`), `mutants.txt`, `race_test.py` (usage
`race_test.py DIR`).
