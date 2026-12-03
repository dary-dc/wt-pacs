The list at `/` of a host of several series: **one row a study**, not one row a file.

Row LIST-ONE-ROW of `claude/work-ledger:docs/queue-2026-11-30.md`. Branched from `claude/eval-release` `c5b811b9b` (what PR 450 brings to `main`), so this PR's diff against `main` shows PR 450 as well until PR 450 merges; this row's own commits are the five on `claude/list-one-row` after `c5b811b9b`. Not merged by a row: the owner's word.

## Why

Seen 2026-12-03 with `scripts/demo-series.sh`'s whole output: 40 rows of ids, four for each DBT volume, and each `<id>-level` beside the rest as if it were a study of its own. A person opening the page could not tell which to press.

## What changed

* `client/viewer/list.js`: `rowsOf(ids, metas)` groups the host's ids **by their metadata**: an exact series that one or more AV1 views name (`exactSeries`) is one row, named by the exact series' id, with its modality, frames and size, and a link for each way the host opens it, in words:
  * each AV1 view: `AV1 view` when there is one; `AV1 view, single frames` and `AV1 view, groups of 8` where the host has both (a view's Q is added only when two views share their groups);
  * `exact series`: `/?series=<first view>&delivery=exact`;
  * `resolution preview`: `/?series=<first view>&delivery=level`, offered only where the level series is served. It is found by the viewer's own rule (`deliveryOf` in `pair.js`, `<exact>-level`) **and** its metadata's `resolutionPreview`, so a series named `-level` without that field is not taken for one.
  * A level series never has a row. Any other id keeps its row and opens as today, its id the link: a lone series, a view whose exact series is not served, a view whose `exactSeries` is not an exact series, and a malformed view (one `pairOf` refuses; the viewer still refuses it by name when opened).
* `client/viewer/list.test.mjs` (new, in the gate): every case above.
* `client/viewer/series-check.mjs`: the host also serves a study `fam` (an exact series of the contract's grey frame, its level series made by `scripts/level-series.mjs`, and two views of it). `/` must show it as one row with the four links, beside the two lone series as before; its `exact series` link must fill 4 of 4 exact, and its `resolution preview` link, on a 70 px canvas, must deliver the level series and end on 4 exact wholes.
* `client/README.md` §The viewer, *Several series*: the list's paragraph. `docs/lines/client.md`: the line.

No change to the ingest, the metadata, the server or the viewer.

## The page, a study of each kind

A host serving 17 ids by metadata (`dev-server.py --series-dir`, headless Chromium; sizes and frame counts of `dbts_a1`, `dbts_b1`, `dbts_c1` as in `client/README.md`, the rest made up for the picture): three DBT studies each served as exact, level and two views, an ultrasound clip with one view and its level, a lone exact series and a view whose exact series is not served. The page shows six rows:

```
dbts_a1      | MG | 64 frames  | 1142×1785 | AV1 view, single frames · AV1 view, groups of 8 · exact series · resolution preview
dbts_b1      | MG | 50 frames  | 2560×3328 | AV1 view, single frames · AV1 view, groups of 8 · exact series · resolution preview
dbts_c1      | MG | 60 frames  | 976×2513  | AV1 view, single frames · AV1 view, groups of 8 · exact series · resolution preview
lone_exact   | US | 30 frames  | 640×480   |
orphan-q8-g8 | US | 30 frames  | 640×480   | AV1 view of orphan
us_clip      | US | 120 frames | 800×600   | AV1 view · exact series · resolution preview
```

Before this change the same host showed 17 rows. The study's name is plain text; each way to open it is a link. `lone_exact` and `orphan-q8-g8` are links on their ids, as before.

## Checked

* `node client/viewer/list.test.mjs`: passes. **Mutated**: 16 mutants of `list.js` (the single-view name, the groups' and Q's words, the exact and level links, the level series' detection by metadata, a level series' row, a study's view kept as its own row, a lone row's link and its note, a malformed view, the size cell, the delivery in the link); each fails the test. The first run left one alive (a view naming a level series as its exact series); a test was added and it now fails too.
* `series-check.mjs` in headless Chromium: passes. **Mutated**: with the parent's `list.js` it fails (`/ links`: 6 rows of ids, the level series and the views each a row); with the resolution-preview link's delivery misspelt it fails.
* The gate: see the result below.

## Limits

* The AV1 view links are checked by their `href` only. In `series-check` the views are metadata over HTJ2K bytes, never dialled; a real AV1 view opened from the list is LIST-ONE-ROW-REVIEW's browser check (opening `?series=<view>` itself is unchanged and covered by `demo-check.mjs`).
* Fixtures: the contract's grey frame (160×160, 16-bit), 4 to 5 frames a series, one `series-server --root`, loopback, headless Chromium on SwiftShader. Not run: a phone, a GPU, a real link, the demo's 40 real series.
* Not timed: the list is not on a frame's path, and a page opened from it runs exactly as before.

## In plain words

The list page used to show every file the host serves, so one breast volume appeared four times: its exact frames, its preview copy, and its two AV1 views. The page now reads each series' metadata, which already says which exact series a view was made from and which series is a resolution preview, and folds them into one row per study. That row names the study and offers each way to open it in words (the AV1 view, by single frames or groups where both exist; the exact series; the resolution preview), each a link to the same viewer with the right setting. Anything that does not belong to such a study keeps its own row, as before. Only the list page changed; how a series opens and is shown did not.
