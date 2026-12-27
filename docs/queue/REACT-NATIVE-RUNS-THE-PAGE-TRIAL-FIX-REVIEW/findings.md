# REACT-NATIVE-RUNS-THE-PAGE-TRIAL-FIX-REVIEW: findings

Blind review (this session wrote none of the trial or its fix) of `claude/react-native-runs-the-page` at `e92dc2966`
(PR 1011, draft into `claude/app-docs-gather`), 2026-12-27, against the fix row's brief and
`REACT-NATIVE-RUNS-THE-PAGE-TRIAL-REVIEW/findings.md` B1 to B3, by §Reviews of `docs/queue-measure-2026-12-22.md`.

## What was checked, and how

* **Nothing else in the app changed** (*read*, `git diff 4fcf98491 e92dc2966`): `unchanged.sh`, `metro.config.js`
  (comment and a non-enumerable `SWAPPED` export), `transformer.js` (a `REWRITES` export), `android/run.sh` (`received()`
  and its two calls), `verdict.mjs` (C2's bytes), one workflow line (the rewrite mutant); the page, the README row, the
  line doc and run 52060426233's rows. No other file of the app, no `client/` file.
* **B1, rerun here** (Node 22.24.0, `npm ci --ignore-scripts`, `client/` checked out at `2c2fc1849` as the workflow
  does; *measured*, this container, behaviour only): `unchanged.sh 2c2fc1849` holds (8 files, swapped
  `paint-worker.js` and `wasm-glue.js`, rewritten `view-worker.js`); `MUTATE=1` fails (`changed: [controller.js]`);
  `MUTATE=rewrite` fails (`touched: [controller.js]`). **A mutant of my own**: `client/view/store.js` added to
  `SWAPPED`, pointed at a byte-equal copy in the app's folder: C1 **fails** (`touched` and `absent`: `store.js`),
  row in `c1-swapped-mutant.json`. The work tree was clean after each.
* **B2, the page against §11** (*derived*, recounted from §1's line counts): 810 ran = controller 409 + store 95 +
  clock 35 + depth-cut 2 + consumer 213 + voi 56; form B's 951 = those less nothing ran-only plus presets 29, pair and
  slider 61, dial-link 51; form A's 767 = 951 − consumer 213 + wire 29; form B's 415 = view-worker 121 + view 141 +
  telemetry 153. §1's `consumer.js` and `view-worker.js` rows, The answer and `docs/app/README.md`'s row say what §11
  lists (ran unchanged, ran changed, a stand-in for `wasm-glue.js`, written anew with the 7 small lines), each change
  labelled *corrected* or *measured* with its scope.
* **B3, each launch's two readings** (*read*, `run-52060426233-fdc289a94/android/<n>/received.jsonl` and
  `netstats-*.txt`): launch 1 before `unread` (36 uids listed, this uid not among them), hold 70 757 018; launch 2
  before 283 043 879 (launch 1's five runs), hold 353 782 580, difference 70 738 701. Each `rb` equals the one
  `rb=` row of its `netstats-*.txt`. The verdicts recomputed with the branch's `verdict.mjs` from the rows are byte for
  byte the committed ones, both systems. The parser run on the committed dump, on it with the uid changed and with
  a near uid (102160): `unread` both times, not 0; two sets summed. **Mutants of the verdict**: a launch's hold
  made `unread` turns C2 false, in either launch.
* **Merge** onto `claude/app-docs-gather` (`e089fcb70`, scratch, not pushed): no conflict, every line doc within
  12 288 bytes (`app.md` 12 284), `scripts/comment_budget.sh` ok. `scripts/gate.sh --quick --no-browser` stops at its
  prerequisites (`client/transport/wasm/pkg` not built; no wasm32 target here; `gate.log`). CI ran no gate: the PR is
  into `claude/app-docs-gather`, not `claude/release-v0`.

## Blockers

None.

## Minors (for the gathering row)

* m1. B3's retry was not exercised: each hold was listed at its first reading, two launches against the review's one
  failure in six; the page says so. What the fix makes sure of is that a missing reading fails C2 as `unread`, not 0.
* m2. `verdict.mjs` takes launch 1's `unread` before as 0 without asking that the dump listed any uid (`listed` > 0);
  it did here (36).
* m3. `netstats-*.txt` keeps three lines after each header (`grep -A3`): a reading across two 7 200 s buckets would
  leave a row out of the file, though `received.jsonl`'s `rb` sums the whole dump.
* m4. `unchanged.sh`'s list of the seven unchanged files is a second copy of §11's, kept in step by hand.
* m5. §10's corrected C1 and C2 were pushed at `3a2478996` (05:07) after run 52060426233 began on `fdc289a94`
  (05:04:36); the forms stood in the fix row's brief beforehand and the code that ran is `fdc289a94`'s.
* m6. `docs/lines/app.md` still says "Owed: that review"; 4 bytes under its size, so the merge's edit trims as it changes it.

## Verdict

Ready to merge: `claude/react-native-runs-the-page`, `e92dc2966` (into `claude/app-docs-gather`). B1, B2 and B3 closed
as the review asked; nothing else in the app changed.
