# DEFECT-HUNT-PAGE-2-REVIEW: findings

Blind review, 2026-12-26, of `claude/defect-hunt-page-2` `ec0c3786c` (draft PR 1020 into `claude/release-gather-13`
`f85ee6319`) against its brief and `docs/queue/DEFECT-HUNT-PAGE-2/page.md`. The reviewer wrote none of it.

## What was rerun (measured, this container, Node 22.24)

* The diff against `f85ee6319`: three commits, four files: `downloader.test.mjs` (+99, four tests), `screen.test.mjs`
  (+6) and `paint-worker.test.mjs` (+5 −2), each run only under `DEFECTS`; `docs/lines/client.md`. No product file
  changed. Nothing outside the brief.
* Each suite without `DEFECTS`: exit 0. Under `DEFECTS=1`: `downloader.test.mjs` fails 7 checks with the page's messages
  (T1 `one dial at a time: 2 were under way at once (3 dials)`, `sessions 2,3 are open`; T2 `3 dials, sessions 2,3 left
  open`; T3 `failed to the consumer (undefined), its decoder kept (terminated: true)`; T4 `answered ([])`, `dead:10,11`);
  `screen.test.mjs` and `paint-worker.test.mjs` each fail on the page's assertion.
* Mutants redone (the fix applied alone, its suite run under `DEFECTS=1`, reverted), all in `fixes.diff` beside this file:
  * T1, `dialling = null` dropped in `resume`: T1's three checks pass; T2-T4's still fail.
  * T2, `if (session && !session.stats().closed) return;` atop `connect()`: T2's check passes, the rest still fail.
  * T3, `d !== exact?.decoder &&` before the chain test: T3's checks pass, the rest still fail.
  * T4, the reviewer's form (9 lines): `exact` keeps its `init` and a `held` set of the indices posted to it, emptied
    on each answer; `replace` of the exact decoder respawns it from `init` and fails each held index `lost`. T4's checks
    pass, the rest still fail.
  * T1 to T4 together (11 lines added, 3 removed): the whole suite green with and without `DEFECTS=1`.
  * P1 (`/^worker: paint(er)?: /.test(e)`) and P2 (`rendererName()` taken out of `start` and passed to `onRestored`):
    each suite green with and without `DEFECTS=1`. P2's view-worker half (emit `renderer` before `restored`) not done.
* The 12-22 closures read: C1 (`fail()` ends in `wakeIfQuiet()`, `downloader.js:116`), read and agreed.
* Line doc: 12 272 bytes, under 12 288; `release-gather-13` has not moved, so the merged tree is the branch.
  `scripts/comment_budget.sh` ok.
* Fixtures and limits: as the page's, Node unit and module suites with stand-in transport, decoders and WebGL2. No
  browser, network or phone; no time measured. The gate was not run here (no wasm `pkg/` in this container, as the
  hunt's); CI did not run (the PR is not into `claude/release-v0`).

## Findings

**F1, should, for T1's fix row (derived from the code, not measured).** The page's fix makes a network `change` join a
dial that started on the old network. Before it, the change dialled at once on the new one (and leaked the old dial's
session). Joined, the reader waits for the old dial to settle: up to `dialMs` (5 s, doubled on each timeout up to
`MAX_DIAL_MS`) if the old path is dark, and only then does `resume` dial again, `redialMs` later. The `networkArrived`
wake ends only sleeps, not a dial. The other form keeps the second dial: a dial whose session lands after `resume`
started a newer one closes that session instead of adopting it, and its waiters join the newer dial. That form breaks
the hunt's "one dial at a time" check, which then must state the rule kept instead ("no session but the one in use left
open"). The fix row picks one, simplest first, and adds the test that decides it: a dial hanging on the old network
when the change comes; the page dials the new network within `redialMs`, or the row says why the wait is accepted.

**F2, for T4's fix (derived).** `held` must be emptied on a `failed` answer as well as `done`, or a T3 failure then a
crash fails the frame twice; the reviewer's form empties on any message carrying an index, before T3's branch.

**F3, for T3's fix (read, not tested).** An exact frame's kept copy that fails its decode is never dropped: `uncached`
reads `records`, which holds no exact frame, so the next ask reads the same bad copy. Low (a copy is kept only after
an exact decode passed), but the fix row's test should ask the same failed exact frame twice.

**m1, minor (line doc).** `docs/lines/client.md`'s new line names the ledger row (`DEFECT-HUNT-PAGE-2/page.md`), a
queue-row name in `docs/` against CLAUDE.md §Names. For the gathering row, no fix row.

**Severity.** Agreed as the page gives it: T1 and T3 must-fix, T2 and T4 should-fix, P1 and P2 low. Suspicions: none
read here as a defect that needs a test now; `downloader.js:637` (a slow command dial moving the page to the WebSocket)
goes with T1's fix row, which reads it.

## Verdict

ready to merge: `claude/defect-hunt-page-2`, `ec0c3786c` (tests under `DEFECTS` and a line doc only; the gate green as
it was).
Fix rows appended, each with its review: DIAL-ONE-SESSION (T1 with F1, T2), EXACT-DECODER-KEPT (T3 with F3, T4 with
F2), PAINT-RESTORE-STATUS (P1, P2).

## For the owner, in plain words

The six defects the hunt found are real: each of its tests fails today, and small fixes I tried make them pass without
breaking anything else in those suites. One proposed fix needs a choice before it is built: the simple way to stop the
page opening two connections at a network switch makes it finish its old, perhaps dead, connection attempt first, which
can add up to about five seconds before it tries the new network. The fix row decides between that and closing the old
attempt when it lands, with a test. Nothing is asked of you.
