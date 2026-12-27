# VIEWER-PAGE-CACHE-HOLD-FIX-2-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/viewer-page-cache-hold-fix-2` at `79ff9f7824`, draft PR 1066
into `claude/release-v0`; the fix-2's own change is `82a68ffc00..79ff9f7824` (six commits, nine files), on top of PR 1065.

**Verdict: no blocker, no minor that needs a row. Ready to merge: `claude/viewer-page-cache-hold-fix-2`, `79ff9f7824`.**

## 1. The rows, reread from the artifact

Run 52076957224 (head `eee3f15d6c`, conclusion success), artifact 17963661783 `page-cache-hold-fix-2-rows`, downloaded
2026-12-27 08:35 UTC: `rows.tsv` and `touch.tsv` are byte-identical (`cmp`) to the committed
`lab/page-cache-hold/rows-52076957224.tsv` and `touch-52076957224.tsv`.

* 60 rows: `unchanged` (the fix `da2e3de60c`) 30, `fix` (`69dcea3762`) 30; every row `rc 0`, `restored yes`,
  `next_page filled`, `failures` empty. Recomputed: 0 of 30 refused in each arm, 30 of 30 restored, as admission.md's table says.
* The order in the rows, `ufufuuufufuuuff…`, is the one `random.Random(20261229).shuffle(['unchanged','fix']*30)` gives
  (recomputed here): interleaved and seeded as the protocol says.
* `touch.tsv`: Chromium 141.0.7390.37, the injected listener `addEventListener("beforeunload", () => view.close());`;
  without 30/30 tap, 30/30 key; viewer 30/30 tap, 30/30 key. As quoted.
* Protocol commit `a24f2921b5` (07:45:48 UTC) precedes the workflow commit `eee3f15d6c` (07:45:50) and the first counted
  row (07:48:33): pushed before the first counted run.

## 2. The removed listeners' mutant, redone

`client/viewer/viewer.js` restored from `da2e3de60c` (the two `pointerdown`/`keydown` reload listeners back), all else at
`79ff9f7824`; this container, Chromium 159.0.8154.112 under the installed Playwright, loopback, the ts client:

| check | fix-2 | listeners put back |
| --- | --- | --- |
| `check.mjs --leave` on the product viewer (run_check.sh's series) | green, 3 of 3 runs | **red**: "a page left for a slow next page and tapped while it waits: it is at http://127.0.0.1:34281/, not the next page" (`leave-mutant.log`) |
| `touch-during-leave.mjs 5`, viewer arm, tap / key | 5 of 5 / 5 of 5 | **0 of 5 / 0 of 5** |

A tap during a slow leave reloads the viewer again with the listeners back, and both checks catch it.

## 3. Nothing else changed

`git diff --stat 82a68ffc00 79ff9f7824`: the workflow `page-cache-hold-fix-2.yml` (push to its own branch only,
`contents: read`, no secret, actions pinned), `viewer.js` (−4 lines: the listeners and their comment), `check.mjs` (+11:
the slow-leave step and its doc line), `touch-during-leave.mjs` (now reads the listener from `viewer.js`), the two row
files, admission.md (corrected in place with strike-through and a new dated section), client design's leave line, release
line. Nothing outside the brief. The simpler form: a one-line `beforeunload` close, nothing simpler gives the behaviour.

The claim that removing the listeners loses nothing rests on the viewer starting no navigation that does not unload. Read
here: the list link `/`, the credit link (a page), and the report's `telemetry.js` `download()` (a blob `a.download`).
Checked here: a blob `a.download` click fired no `beforeunload` on Chromium 159 (0 events), so the close never runs for it.

## 4. Gate

CI gate run 52078817156 on PR 1066 at `79ff9f7824` (`pull_request`, the merged tree): product, lab, native, parts,
deploy, gate-passed all success. PR 1066 `mergeable_state: clean`; `claude/release-v0` is still at `2c2fc1849e`, the
merge base. The local full gate was not run here (the fix-2's worker found no `wasm-pack` in this container; nothing was
installed); CI's run is read instead.

## Note for the coordinator (not a finding)

PR 1066 carries PR 1065's commits (its base is `claude/release-v0`, 398 commits ahead): merging 1066 merges 1065 with it,
which is the intended order, since 1065 alone holds the reload this row removes. Close 1065 when 1066 is merged.

## For the owner, in plain words

The second fix only removes the "reload when touched" net that sent a reader back to the viewer when they tapped while the
next page was loading. Re-checked from GitHub's own files: the early hang-up still gives the place back every time (30 of
30), and a tap now lands on the next page (30 of 30). Putting the net back on purpose makes the gate's viewer test fail,
so it cannot come back unnoticed. Nothing else changed; it is ready to merge.
