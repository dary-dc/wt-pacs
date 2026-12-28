# PAGE-REDIALS-ON-A-FULL-MEMORY-FIX-REVIEW: findings

Reviewed 2026-12-28 by a session that wrote none of the work: PR 1082, `claude/page-redials-on-a-full-memory` at
`dfb9f72c3` (fix commits `e42a1efe8` carrier, `a31a59b96` page, `dfb9f72c3` evidence), against its brief, its plan
and the queue file's §Reviews. Target `claude/route-a-app-shared-memory` is an ancestor (no merge needed to check it).

## What was checked and held

* **Carrier** (`lab/viewer-shell/android/carrier`, `cargo test`, this container): 20/20. The new test
  `a_writer_tells_full_only_when_the_page_holds_the_place_it_waits_for` fails (line 761) with `on_page` forced true,
  the rule at `36319b366`, and fails (line 770) with `told_whole`'s `notify_waiters` removed: both mutants redone.
* **Contract** (bundles rebuilt by `build.sh`; `dist/session.js` byte-identical to `manifest.sha256`; the WASM
  prerequisite skipped in a scratch copy of `run.mjs`, as the row did): `transport-app-shared` 78/78,
  `transport-app-journal` 82/82. Redone, each failing on both links:
  * the page's `app-session.ts`/`frame-session.ts` at `36319b366`: "a second envelope's landing keeps the page's hold"
    fails (quiet 151 ms), the other three pass;
  * the fake app's old `full` rule (no `waitsOnPage`): "memory full of the app's own unfinished envelope goes quiet"
    fails (0 ms). So "the first two fail on `36319b366`" holds with the page and the fake taken back each in turn;
  * `placeGivenBack` not ending the hold: the two give-back clauses fail (0 ms);
  * `portLink`'s unwanted-frame give-back bypassing `sink.givenBack` (a narrower mutant than the row's): only
    "an unwanted frame given back ends the page's hold" fails.
* **Rerun 52192429911 recounted** by a script of this review's own from `run-52192429911/rows.jsonl` and
  `mutants.jsonl` (ClientHellos `wt-pacs/1`, the sum of `server_udp_bytes_by_s` over 67 815 143, `ringCounts`,
  `exact`): `fill` 1, 1 dial, 1.024, 1.028; `slow` 1000 1, 1, 1.035, 1.025; `slow` 5000 1, 1, 1.025, 1.044, 44 of 56
  exact each; the mutant 12 dials, 2.826; `written` 67 812 891 in every row, no crash line, no page error. Every
  number in the page's dated section matches. Order `order.txt` interleaved as the protocol says; fixture as named
  (API 36 emulator, WebView 162 snapshot, `dbts_a1`, one run, behaviour only).
* Nothing outside the brief changed (15 files, all named by it; the `waits` counter's new meaning is said on the page).
  Type-check, comment budget ok; `docs/lines/app.md` 12 287 bytes.

## B1 (blocker, *derived*; the page's half shown by a clause variant): a `full` that crosses a give-back holds with nothing held

M1's change makes a give-back the only end of the hold. But the carrier's `full` is told on a wake, and it can reach the
page after the page has already given back the place it named:

* In `read_envelope` the reader calls `told_whole` (which now wakes the waiters) **before** it tells the page `at`;
  the woken writer then finds the oldest place whole and sends `full`. The carrier runs `new_multi_thread`, so either
  may go first; the row's own carrier test shows `[at, full]` (current-thread runtime).
* When that oldest frame is one the page does not want, `portLink`'s `placed` gives it back **inside the `at`
  handler** (`sink.placed` false → `giveBack`), so `placeGivenBack` runs while no hold is set (a no-op), and the `full`
  that follows sets `pageHolds` with the page holding nothing. The carrier then reads `read`, frees the place and the
  writer goes on. Landings no longer end the hold, so it lasts until the next give-back; a path that dies inside the
  next envelope is not seen (`heardAt()` is `now`, `expire` too) until QUIC's idle timeout: B1 of the last review,
  back by a narrower door. A wanted frame given back as the writer's wake sends `full` crosses the same way, and is
  cleared only if the page still holds another place.
* Shown on the page's side: in `heldApp`'s last step, `full()` moved to 20 ms **after** the unwanted frame's `tell`
  (the carrier's order) makes "an unwanted frame given back ends the page's hold" fail on both links (quiet 0 ms).
  Not reproduced on the emulator.
* Simplest fix where the defect is (a suggestion): the page knows what it holds; `full` sets the hold only while
  `portLink` holds at least one place it delivered and has not given back, and the give-back of the last such place
  ends it. A clause with `full` after the unwanted frame's `at` fails without it. The page's dated section's sentence
  "Before, a `full` with the page holding nothing could leave a path … unwatched" is then true of this tip as well
  and is corrected in place.

## Verdict

Not ready to merge: B1 goes to PAGE-REDIALS-ON-A-FULL-MEMORY-FIX-2 and its review (appended to the queue file).
The carrier's B1 fix, the rerun and its figures stand as written.
