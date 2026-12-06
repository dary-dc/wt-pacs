state: done
started: 2026-12-06 06:36 UTC
heartbeat: 2026-12-06 06:40 UTC
by: 6R5wqAZr
outputs: findings in this file (read at claude/exact-race-run e0483bf5e); EXACT-RACE-RUN-FIX and EXACT-RACE-RUN-FIX-REVIEW appended; nothing merged, nothing pushed to the run's branch
## Resume

Done. Every check of the brief made; one blocker, so the fix loop is appended. Nothing left for this row.

## Findings (blind: this session wrote neither the race, C, nor the run)

**Checks that hold** (*measured* by this review unless said):
- `python3 race.py` over the six race files (`race-{18m-46-20,18m-46-800,103m-46-20,103m-92-20,103m-46-360,103m-46-5}-1206.jsonl`)
  regenerates `rows/race-1206.race.md` **byte for byte** (720 rows, 0 failed).
- Pre-registration `78f36efff` (03:13:20) is an ancestor of the first race row `316fd1ec4` (03:46:36); `race.py` landed at `e055cbf05`
  (03:22) and is unchanged since; `git diff 78f36efff e0483bf5e -- lab/exact-race/README.md` removes no line, so §The race stands as
  registered. The only pre-row change, `74b3809fd`, labels a lossy link in `summary.mjs`.
- Counted stages: A at its best 0.92-1.33, C at its best 0.97-1.33 times the floor (`race.py`), none over 1.5: no counted cell owes
  an explanation.
- 103 Mbit/s 92 ms: A at its best's first press during is bimodal as written (wire 725-741 ms in rounds 0, 2, 4, 5, 9; 2204-2703 in
  1, 3, 6, 7, 8); `base` 973-1069 in nine of ten. Not order-driven: rounds with the same Williams sequence (0/6, 1/7, 2/8, 3/9) split
  across the modes. Unexplained, uncounted, as written.
- Loss cell, the downloader: a session silent 3 s while frames are owed is re-dialled (`downloader.js` `watch`, `lost(true)`,
  `resume`), and `retire()` closes it through `Owner.close()`, which is the relay's "closed by peer: 0". Verified in code.
- Nothing unexplained rules either option out: the verdict is *not decided*, provisional under reading B, with its scope.

**B1 (blocker): the owner's plain words say the view was never delayed by C; the rows say once it was.** README §The race in plain
words: "The view's other slices were not delayed by C"; the status file's plain words: "it was never slower for the view's other
slices". `rows/race-1206.race.md`, 103 Mbit/s 46 ms 360 ms, press 2 during: view done C - A **+37 [+28, +68] ms**, resolved; the
addendum (`e0483bf5e`) corrected the Verdict and the Result's list but not these two sentences. A measured cost stated as absent in
the only text the owner reads. Fix: say it (once later by 37 ms on the deepest 103 Mbit/s queue, the second press; earlier by
0.2-1.0 s on three cells), in both places.

**M1: the host check's correction decides which cells count, and the README does not say so.** As registered ("within 1.2 times F / R")
the check cannot pass at 103 Mbit/s 46 ms for any arm: its floor RTT + F / R = 0.046 + 0.167 = 0.213 s is already 1.28 times F / R
(*derived*). Read literally, cells 4, 7 and 8 (103 Mbit/s at 46 ms) are "not carried" and count for nothing; corrected, they are three
of the five counted cells. The check at 04:36 (`race-103m-check-1206`, wire 252 ms, 1.18 times RTT + F / R) went on to cell 4 under
the corrected reading, written down only after the rows. The correction matches EXACT-LEVERS' practice ("its floor 1.00 s" at
18 Mbit/s is RTT + F / R) and is labelled, and **the verdict is the same under either reading** (18 Mbit/s 800 ms, press 2 during,
fails the rule on its own: -54 [-616, -4] against a -389 ms bar). Not a blocker; the correction should say both.

**M2: the second session's 30 s is not shown to be idle, and fits a second lab fault.** The diagnostic log has the re-dialled session
ending "connection timed out" 30.06 s after the first closed (04:32:22.319 to 04:32:52.381). The view's re-dial carries its fill in
the URL (`connect()` takes `nextRun()` over `wanted`, which keeps the unfilled frames) and the relay forwards that query to the view's
server (`main.rs` `session`), so the view's half need not be idle. The relay's exact backend is: with no guest re-attached, nothing is
asked there, and quinn's default idle timeout (30 s; `TransportTuning` leaves `max_idle_timeout_ms` at `None`, `tuning.rs`) ends that
connection, which ends the browser's whole session through `select!` (`media(.., &sides[1], ..)`'s `accept_uni` erroring). *Theory from
the code, not run.* So a lab C session whose exact series is idle 30 s dies whatever the re-dial does; no counted row is affected
(none failed), but EXACT-RACE-C-REDIAL must cover it or its loss load can fail the same way. Also: the `BroadcastChannel` page errors
are `Owner.gone` running twice (`transport.closed` and `pumpUni`'s `finally`), the second `postMessage` on the closed channel: noise,
not the cause. And "neither ... re-attaches the guest's `BroadcastChannel`": a new `Guest.connect` opens a channel of the same name
and a new `Owner` answers its `open`, so re-attaching is possible if the exact downloader re-dials; whether it does is not shown.

**m1**: "C failed every load, 10 of 10": 6 of 6 real C loads (rounds 0-2) timed out; the other 4 C rows (rounds 3-4) are the runner
stopped (`browser.newContext: ... closed`), as is `base` round 2 at rest, so "the A arms' rows of the three rounds stand" is 11 of 12.
**m2**: "at 103 Mbit/s and 46 ms the host carries it (1.01-1.18 times, both arms, every queue)": C on the 5 ms queue is 1.30.
**m3**: "1.42-1.44 times in all three arms, `base` included" at 92 ms: `base` is 1.40 (wire 362.6 ms against 0.259 s).
**m4**: `race.py`'s *rule* column omits the rule's third clause (the view's download within its spread); checked by hand, no row it
marks *pass* has a view-done interval wholly above 0, so no verdict moves.

## Result

EXACT-RACE-RUN reviewed blind at `e0483bf5e`: the race table regenerates byte for byte; the protocol was registered before the first
row and not edited after; no counted stage is over 1.5 times its floor; the verdict *not decided* (provisional, reading B) stands and
nothing unexplained rules an option out. **One blocker, B1**: the owner's plain words say C never delayed the view, but one resolved cell
has it 37 ms later; the fix loop (EXACT-RACE-RUN-FIX, -FIX-REVIEW) is appended. M1: the after-the-rows correction of the host check
decides whether the three 103 Mbit/s cells count; the verdict is the same either way, and the README should say so. M2: the loss cell's
second session most likely died of the relay's idle exact backend (30 s), a second lab fault for EXACT-RACE-C-REDIAL to cover. Four
minor counts (m1-m4). Fixtures as the run's: one 4-core cloud host, headless Chromium, the userspace link, `dbts_b1` with its view at Q 8
G 1; this review ran no load.

In plain words, for the owner: the race was run as it was written down beforehand, and its table can be rebuilt exactly from its raw
rows. Its conclusion, that the shared line (C) shows the lossless frame about twice as fast on a first press during a download but the
rule cannot call it yet, holds. One sentence meant for you is wrong: it says C never slowed the rest of the series, while on one link
it did, by 0.04 s; that gets corrected before anything else. The broken loss test probably has a second cause besides the reconnect:
the test relay closes everything when the lossless side has been unused for 30 s. That is a test-rig fault, not a property of C, and
the next row fixing the reconnect is told to fix it too. No decision is asked of you.
