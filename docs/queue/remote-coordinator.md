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

1. LINKS-AND-NEEDS, CONTROLLERS-BY-THEIR-SPEC-REVIEW, CONTROLLERS-BY-THEIR-CODE-REVIEW, SERVER-QUIC-STACK-REVIEW,
   ORDER-CLAIMS-CHECK-REVIEW, LIST-EVERY-GESTURE-THEORY, then their fixes, CONTROLLER-DECISION and its review,
   LIST-BOUNDED-TRIAL-REVIEW, LIST-GESTURES-TRIAL, LIST-PROPOSAL; then CONTROLLER-RELEASE-DEFAULT, REORDERING-ON-QUINN,
   LINKS-FROM-RECORDINGS, CONTROLLER-CANDIDATE-IN-LAB, CONTROLLER-TESTS, PHONE-SITTING-C-RESTATED, RELEASE-GATHER-11,
   LIST-IN-THE-PRODUCT-BRANCH, CONTROLLER-AND-LIST-PAGE, each with its review and fixes. A `-FIX` of a study that
   CONTROLLER-DECISION or LIST-PROPOSAL reads: add its review to that row's needs (`X-FIX-REVIEW done`, one `done` a name).
2. The page kept whole over a native transport: ASKED-FRAME-STEPS, IPHONE-MEMORY-DOORS, RECONNECT-KEEPS-DEAD-WIFI-REVIEW,
   RECONNECT-MOVE-BY-CASE, PAGE-WHOLE-*, LINKS-PHONE-KIT, RAW-QUIC-NAMES-SERIES, their reviews and fixes, and
   APP-PAGE-AFTER-THE-NIGHT when its needs are met.
3. Other fixes, then other reviews, then the rest in `due.py`'s order.

## Leave alone

* KEEP-ALIVE-IDLE-CELL-REVIEW: not started, KEEP-ALIVE-IDLE-CELL-FIX-REVIEW replaces it.
* The briefs of LIST-*, CONTROLLER*, LINKS-AND-NEEDS and SERVER-REFILL-WHEN-BUSY are not reworded; `-FIX` and
  `-FIX-REVIEW` rows may be appended.

## Never in a run

A merge of any kind, into any branch; a change of a default (the congestion controller, the list of wanted frames); a
phone; a deployment; a force-push; a deleted branch or file; a new schedule. A result that ends on one of these goes
into the log as the owner's to decide.
