# The remote coordinator's run

*Brought up to date 2027-01-02. The schedule of 12-26 is off; a run starts when the owner opens a session with this page, or on a schedule they ask for.*

**What it is for.** Rows start by themselves once their needs are done, and a review appends its own fixes. What nobody does without a coordinator: join results into one picture, see a question that no row asks, keep the spec true, and say what waits for the owner.

One run is one fresh cloud session. It reads what ended since the last run, adds the rows those
results ask for, puts the ready rows in order, writes one log entry and ends. **It dispatches and forgets:** it never waits
for a row, watches no row, session or PR, and asks no worker to report back. The next run reads the ledger instead.

## Each run

0. Read `docs/lines/coordination.md`: its newest §Resume, and §How the coordinator works.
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
   their own queue file. The repository's starter takes ready rows in the table's order, up to eight
   running at once, at each push of a queue file or of `DONE.log` and on its own schedule. **A run starts no row
   itself:** the trial of 12-26 found no tool for it in a cloud session; do not look for one. Push the queue file at
   every run, even when only the order changed; with nothing to change, push only the log.
6. Write the log entry and push it: the time; what ended, one plain sentence each with its number, its label (measured,
   derived, theory) and its limits; what was appended and why; how many rows run and how many are ready; what waits for
   the owner; which branches are ready to merge.
7. End. If anything wakes the session later, end again without reading.

## Order

*From 2027-01-02; the orders before it are in git.*

1. What the owner's decision on the list waits for: LIST-W-CAUSE, RESEND-FINAL-EVALUATION, LIST-W-ARMS, LIST-DECISION-PAGE, with their reviews and fixes.
2. Beside them, LARGE-SERIES-MAP and LARGE-SERIES-FIXTURES, then LARGE-SERIES-RUN and LARGE-SERIES-PLAN.
3. The list's other rows, then other fixes and reviews, then the rest in `due.py`'s order.

**The spec** is `docs/queue/LIST-DESIGN/page.md`. A run brings a reviewed result into it, labelled, and raises its draft number; only the owner's own words make a line **decided**.

## Leave alone

* The spec's **decided** lines, and the briefs of rows that run. `-FIX` and `-FIX-REVIEW` rows may be appended to any.
* Deployments, phone runs, the app routes: other sessions' work.

## Never in a run

A merge of any kind, into any branch; a change of a default (the congestion controller, the list of wanted frames); a
phone; a deployment; a force-push; a deleted branch or file; a new schedule. A result that ends on one of these goes
into the log as the owner's to decide.
