# SAFARI-BITMAP-HANDOFF-REVIEW: findings

2026-12-24, blind (this session wrote none of the work; the row's status file names `h45S5hXB`, this one `7CgWVWRF`).
Read: `claude/safari-bitmap-handoff` at `6468c938e` (draft PR 796 into `claude/release-v0`), the row's own commits
`7f041450b..6468c938e` on top of `33c04eab5` (its merges of `claude/safari-hold-source` and `claude/safari-draws-release`),
against the brief in `docs/queue-measure-2026-12-22.md` and §Reviews there. `claude/release-v0`'s tip `8d8f81d40` is
already in the branch: the merged tree is the branch.

**No blocker.** Not merged (the brief: the owner chooses, form A `82eddc317` or form B at the tip).

## What was checked, and how

* **Pre-registration before each counted run** (*measured*, git and `gh api actions/runs`): §1–§4 at `7f041450b`
  (committed 02:34:00) before setup run 51492605436 (created 02:34:11, at `bd50164bd`, not counted); counted run
  51497424167 created 03:06:49 at `9ff9ffed7` (the harness fix); §6 at `6661f596d` 03:36:08, its run 51501814180
  03:36:12 on that commit; §7 at `15d33bb84` 03:47:06, its run 51503392105 03:47:11 on that commit. Each run was started
  by the push of its own pre-registering commit. §2's removal of the two clears (`718c03b3f`) lands after the setup
  run and before the counted one, and the page says so in place.
* **The after trees are what the page says** (*measured*): `paint-worker.js` is identical at `718c03b3f` and
  `9ff9ffed7` (counted run), at `82eddc317` and `6661f596d` (§6, form A), at `15d33bb84` and the tip (§7, form B);
  each run's `where.txt` names that commit.
* **Every number of §5–§7 recomputed** from the committed rows with `lab/safari-draws/handoff_summary.py`, every cell
  equal: e.g. Safari reader over 10 s before 8+8+6+6 = 28 of 72 (§5) and 9+8+7+6 = 30 of 72 (§7), lost-context
  points 55 of 84 in both, longest 17.36 s and 16.55 s; after 0 of 72, longest 1.42 s and 1.53 s; Chrome's cost
  medians to the hundredth (12.71 → 11.94 … 28.12 → 31.26 ms).
* **The paint check and its mutants rerun** here (Chromium on SwiftShader, `node client/paint/check.mjs --zoom1` and
  `mutants`): the check passes on both paths and the engine probe holds; all five new mutants caught as the README
  says (the canvas not cleared on the transferred path; the cleared canvas not handed off and the paint not handed off
  on the hand-off path; the hand-off for every engine and Chromium taken for WebKit by the engine probe). The one
  survivor, "the viewport's bound dropped", is the base's, documented.
* **Nothing outside the brief changed**: no file under `server/`, `deploy/`, `client/view/` or `client/viewer/`; the
  workflow is new, on a push to its branch alone, `permissions: contents: read`, no secret, actions pinned as
  `gate.yml` pins them. Comment budget ok; every line doc within 12 288 bytes on the tree.
* **The gate** stops here at its prerequisites (the WASM client is not built in this container), as the row's own log
  did; no CI gate runs on this branch (none on `6468c938e`). Not run: the rest of the gate.

## Findings

**M1. The hand-off path's shown picture is checked at one 4 × 4 size only.** The 1:1 cell check (`check` in
`check.html`) runs only on Chromium's default path, the transferred canvas, and reads the drawing buffer; the hand-off
path is reached only by the 4 × 4 `tables`, `limits` and `restore` probes, which never change the canvas's size. In
Safari the check's readbacks read the drawing buffer before the hand-off, and its screenshot shows no canvas, so no
run reads what WebKit's path puts on screen. Shown by a mutant run here (*measured*, Chromium, a scratch page beside
`check.html`): with `paint`'s resize loop narrowed to `[canvas]`, so the transferred canvas is never resized on the
hand-off path, every probe still passes, and after a paint at 16 × 8 the transferred canvas stays 4 × 4 while its
bitmap is 16 × 8. The page's and the owner's "every picture exact" is the drawing buffer's, not the screen's.
*Action:* SAFARI-BITMAP-HANDOFF-FIX (appended): the cell check run on both paths, each paint read from the shown canvas;
one probe paint at a second size; the resize mutant added and caught; §8–§9's "exact" worded as what was read.

**m1. Form A's Chrome cost is resolved better than the page says** (*derived* here, `docs/queue/SAFARI-BITMAP-HANDOFF-REVIEW/rounds.py`
on the committed rows: a permutation test of the median of each round's median, 20 000 shuffles, seed 1). §6's
10 rounds a tree: cine `macos-15` +6.5 ms p = 0.036, `macos-26` +2.8 ms p = 0.010; step `macos-15` +2.5 ms p = 0.026,
`macos-26` +1.9 ms p = 0.14. §7's +10.9 ms cine with Chrome's code unchanged: p = 0.40, §5's 3-round arms p 0.20–1.0.
So §6's rise is the hand-off's at the round level and §7's is the runners' spread, which supports form B's reason; §7
and §8's "at the edge of what these runners resolve" can say so.

**m2. §7's pre-registered refutation was met and explained by derivation.** "Refuted … by Chrome's after cost over the
bound (then Chrome took the hand-off)": the cine bound broke (+2.76, +10.91 ms). The page argues from the code that
Chrome cannot take the hand-off, and the engine probe tests the decision on Chrome's user agent, but no row records the
path the runner's Chrome took. A field in the cost rows (the path `start` chose) would make it measured.

**m3. Code comments.** `paint-worker.js`'s `holdsAtRead` comment holds a number ("about 15 s", CLAUDE.md §Comments:
numbers in `docs/`), and `show`'s pointer is `bitmap-hand-off.md §6`, the cost re-check, where the form's reason and
verdict are §7–§8.

m1–m3 are wording or a row field: by the file's rules gathered at the end with other minors, no fix row for them alone
(the fix row takes them since it is open).

## For the owner

The change does what it was built for on GitHub's test Macs: with it Safari never froze, where without it about one
reader point in three waited 13 to 17 seconds; every number on the page comes back the same when recomputed from its
saved rows, and each measurement was written down before it ran. The Chrome cost that made it Safari-only (about 2 ms
a step and 3 ms a picture in a cine) is real at the level of whole rounds, not noise. One gap: our tests check what the
Safari path puts on screen only for a tiny 4-pixel picture of one size, and nothing on Safari can read the screen, so a
mistake in resizing the shown picture would pass every test (shown by breaking it on purpose). A small fix row adds
that test before you merge. Your choice stays: form B (the tip) or form A (`82eddc317`), and whether the restore stays.
