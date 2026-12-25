# WKWEBVIEW-PAINT-STEPS-REVIEW: findings (2026-12-25)

Blind (this session wrote none of the work). Read at `claude/app-features-by-route` `435097354` (PR 838, into
`claude/app-options`): `probe.md` Protocol 4, its amendment, Results 4 and 5, Verdict 4, the owner's paragraph;
`lab/devices/features-probe/paint-steps.js`, `ios-paint-steps.sh`, `steps_table.py`; the raw rows in
`probe/51711966549/` and `probe/51716190582/`.

## What was checked, and how

1. **Pushed before the first counted run.** Protocol 4 is in `acec1ac56`, an ancestor of `87f72df21`, the commit of run
   51711966549 (created 2026-12-25T02:47:35Z). The amendment is in `9403291a0`, an ancestor of `1124b0f6c`, the commit of
   run 51716190582 (created 03:20:50Z). Protocol 4's text at `acec1ac56` is unchanged at `435097354`. The workflow has
   these two runs only (`gh api …/actions/runs`): no uncounted run hidden. **Holds.**
2. **The rows are what the page says.** 18 rows a run, orders 0–17, each round's six loads in the order
   `random.Random(1224 + round).shuffle` gives (recomputed: 36 of 36 match). Run 51716190582: the server's log has 18
   sessions, each `hits=0 misses=8|9 fill_misses=1`, and asks for frames 1–7 (`500ms`) or 1–8 (`after-restore`) inside
   each row's window (frame 0 comes by the fill): every round network-fed, as the amendment asks. Run 51711966549: 5
   sessions, as Results 4 says. **Holds.**
3. **The numbers recomputed** by this review's own reader, [`recompute.py`](recompute.py) (not `steps_table.py`): a step
   is shown when the page's number drops its ` · …` for that slice before the next step; the view worker's silence is
   the longest gap between its 100 ms beats, on the page's clock (`got`) and on the worker's (`at`), from the steps and,
   for `after-restore`, also from the first step (the 45 s wait included). Output: [`recomputed.txt`](recomputed.txt).
   *Measured*, every figure in Results 4's and 5's tables agrees to 0.01 s: run 1 I-app 0.11–0.18 s, 0.61 (order 6),
   1.87 (order 2); run 2 I-app 0.12–0.45, I-net 0.11–0.21, Safari 0.11–0.39, Safari order 0 6/7. From the first step
   (the 45 s wait included) no view-worker silence exceeds 1.87 s in either run, and the other workers' longest is
   0.44 s: no hold hides in the wait. No page shows a lost context. Verdict 4's **pass for I-app and I-net** stands.
4. **Inside the fixtures.** Verdict 4 and the owner's paragraph keep to behaviour on one simulator; the "Safari for
   macOS's, not WebKit's" sentence is labelled *derived* and scoped to one runner image. **Holds.**
5. **No arm below its best.** The three routes run the same page, the same server, interleaved; the store-fed first
   run was found by the row and rerun with storage cleared. **Holds.**
6. **Gate** (`--quick` in a fresh tree stops at its prerequisites: no WASM build here, not run). `check_links.py`: the 4
   unresolved links the row named, none of its own files. `comment_budget.sh` on the row's three lab files: ok. The
   branch merged onto `claude/app-options` (`4cea5b864`, scratch): clean, every line doc within 12 288 bytes.

## Blocker

**B1. One of Results 4's "unshown steps" is a key the page never took, and Verdict 4's "nothing to be done" does not
hold for it.** Run 51711966549, order 6 (I-app, `500ms`, round 2, frames from the store, "first picture 454 ms"): the
first key at +0 ms left the number at `1 / 80`; the next, at +503 ms, moved it to `2 / 80`; seven keys moved six
slices, and the row's `owed` is `7 / 80`, not `8 / 80` (*measured*, the row). Results 4 says both of order 6's unshown
steps were "the next step's frame shown instead"; only slice 6's was (order 2's two were). *Derived* from the code
(`client/viewer/viewer.js` at `435097354`, the same at `claude/release-v0`): every reader control (keys at :168, wheel
and drags at :176–:210, resize at :211) is registered after `await connectView()` (:108) and `await pairing` (:110),
while the first picture can be painted before they resolve, as it is from the store. So a reader who presses a key
on a picture shown early gets nothing, on any browser; the network-fed rounds never showed it because their first
picture came after the awaits. It is not a simulator time, so the verdict's reason ("a simulator's times are not a
phone's") does not cover it, and `design.md` has the pairing hold the lossless button only, not the first picture
(2026-12-03). Fix row appended: WKWEBVIEW-PAINT-STEPS-FIX and its review.

## Minor (no row of its own)

* m1. Results 5 says `cleared.log` shows "Safari's and the app's `WebsiteData/Default` removed before each load": each
  line removes the one directory the previous load left (none before the first load). The server's 18 sessions with
  no hit are what shows each round network-fed; the sentence could say so.

## Verdict

Verdict 4's measurement stands: pre-registered, the rows as described, every number recomputed. Not ready to merge
until B1: **fix rows WKWEBVIEW-PAINT-STEPS-FIX, WKWEBVIEW-PAINT-STEPS-FIX-REVIEW.**
