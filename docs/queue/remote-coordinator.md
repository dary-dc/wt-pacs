# The remote coordinator's run

One run is one fresh cloud session, started on a schedule. It reads what ended since the last run, adds the rows those
results ask for, puts the ready rows in order, writes one log entry and ends. **It dispatches and forgets:** it never waits
for a row, watches no row, session or PR, and asks no worker to report back. The next run reads the ledger instead.

## Each run

1. `date -u`; `git fetch origin --prune`; work on `claude/work-ledger`, pulled. Read the last entry of
   `docs/queue/remote-coordinator-log.md`: its time is where this run starts reading.
2. The rows in `docs/queue/DONE.log` since that time. Of each, only its `## Result` (`awk '/^## Result/{f=1} f'`), and
   a review's findings page only where the result names a blocker. No other history.
3. For each result, ask what it leaves open, and act on it:
   * a blocker with no `-FIX` row: append the row and its `-REVIEW`;
   * a decision the result says it cannot settle, and one more run can: append that row and its `-REVIEW`, once
     `grep` shows that no row, done or waiting, already asks it;
   * two rows on one defect: say in both briefs which review chooses;
   * a waiting row whose need ended `blocked`, or whose premise a result removed: a dated line in its brief, or a new
     need. Never reword a brief under "Leave alone".
   A row asks one question, names what each answer leads to, the simplest way first, its branch, and its limits. At most
   six new questions a run; none to fill capacity. Commit and push the queue file (`git pull --rebase` and try again when refused).
4. Blocked rows (`grep -l '^state: blocked' docs/queue/*.md`) that ended since the last run: name the cause; append a
   row only if a cloud session can remove it.
5. Put the ready rows in the order below: move their lines, unchanged, to the top of the Rows table of
   `docs/queue-measure-2026-12-22.md`. The repository's starter takes ready rows in the table's order, up to eight
   running at once, at each push of a queue file or of `DONE.log` and on its own schedule. **A run starts no row
   itself:** the trial of 12-26 found no tool for it in a cloud session; do not look for one. Push the queue file at
   every run, even when only the order changed; with nothing to change, push only the log.
6. Write the log entry and push it: the time; what ended, one plain sentence each with its number, its label (measured,
   derived, theory) and its limits; what was appended and why; how many rows run and how many are ready; what waits for
   the owner; which branches are ready to merge.
7. End. If anything wakes the session later, end again without reading.

## Order

*From 2026-12-26 18:30 UTC; the order before it is in git.*

0. **The deploy, before everything, also before running rows of item 2 are followed up:** DEPLOY-CANDIDATE, DEPLOY-LAB-HOST, DEPLOY-BY-HAND-PROOF,
   DEPLOY-BROWSERS, DEPLOY-CANDIDATE-REVIEW, the fixes and reviews they append, DEPLOY-READY. Then the list for the same deploy, in the table's order: LIST-OPENING-REDIALS-CAUSE to DEPLOY-WITH-LIST. Their briefs are not reworded. `docs/queue/DEPLOY-READY/notice.md` is written by DEPLOY-READY, then by DEPLOY-WITH-LIST, and by no one else.
1. The release: RELEASE-GATHER-13-FIX-REVIEW, RELEASE-NEXT-WHOLE, DEFECT-HUNT-SERVER-2, DEFECT-HUNT-PAGE-2, their reviews and
   the fixes these append, then TEST-GAPS-2 and OPEN-PRS-AFTER-GATHER-13. Then the list and the controller:
   CUBIC-ON-A-DEEP-QUEUE,
   their reviews and fixes.
2. The app's routes, beside them and not behind: one row of item 1, then one of these, in the order their session gave them.
3. Other fixes, then other reviews, then the rest in `due.py`'s order.

## Leave alone

* KEEP-ALIVE-IDLE-CELL-REVIEW: not started, KEEP-ALIVE-IDLE-CELL-FIX-REVIEW replaces it.
* The briefs of LIST-*, CONTROLLER*, LINKS-AND-NEEDS and SERVER-REFILL-WHEN-BUSY are not reworded; `-FIX` and
  `-FIX-REVIEW` rows may be appended.

## Never in a run

A merge of any kind, into any branch; a change of a default (the congestion controller, the list of wanted frames); a
phone; a deployment; a force-push; a deleted branch or file; a new schedule. A result that ends on one of these goes
into the log as the owner's to decide.
