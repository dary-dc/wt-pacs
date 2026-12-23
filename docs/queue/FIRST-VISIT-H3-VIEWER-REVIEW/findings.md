# FIRST-VISIT-H3-VIEWER-REVIEW: PR 704, `claude/first-visit-h3-viewer` at `d0f8aa8bb` (base `claude/first-visit-h3-fair` `c061fe6f8`)

Blind (this session wrote none of the work), §Reviews of `docs/queue-measure-2026-12-22.md`, read against the brief and its plan.

## Checks

1. **Pushed before counting: yes.** GitHub's push events for the branch: `9b0d9f798` (the cell pre-registered) 02:41:47 UTC,
   `d83294345` (the preloads' size) 02:41:58, the rows `c07791da8` 02:51:20. The rows carry no per-visit time, so "before the
   first counted visit" rests on the status file's Resume (02:41: "protocol pushed at d83294345 before counting; counted run
   started") and on 84 visits fitting the 9 minutes to the rows' push. The three bring-up runs seen before the predictions are disclosed.
2. **Rows are what the page says: yes.** 83 rows, 7 per arm and delay, `viewer-h3-record` at 80 ms 6 (the VOID one, in the
   report's stderr); `proto` h2 for every `today`, h3 for every `h3-record`; no `reader-*` row fetched `/lab/` (`readerOpen` throws if one does).
3. **Recomputed from the rows** (`recompute.py`, output `recompute.txt`; **derived**): every slope in the table, every paired
   median and win count, the 160 ms clusters (today 2921–2969 / 3154–3178, h3 2728–2746 / 2990–3038), the losses (+24, +50),
   the largest wins (−448, −430), the hook's gap (3.03 / 3.06), the 474 ms spread: all as written. The queue's overflow per
   visit from the stderr tallies: 0/7 at 40 ms in every arm but `reader-today` (1/7), 7/7 at 80 and 160 ms; medians 1 290 to 2 578, as written.
4. **The verdict by the rule: right row.** `reader` frame slope −1.16 (past −0.75) but 5/7 at 160 ms: row 1 fails on wins,
   row 2 on its band, row 3 holds ("or fewer wins").
5. **Inside the fixtures: yes.** Scope stated on the verdict (TUN plane, 20 Mbit, 300-packet queue, synthetic 12-frame series,
   one container); `docs/transport/design.md` and `docs/ARCHITECTURE.md` move one clause each, no further than the verdict.
6. **Arms at their best: yes.** Same nginx, same plane, the reader arm with no lab parameter; the hook's three serial fetches
   found, disclosed and kept out of the decision. The reader's frame mark is set by `status()` on the view worker's `shown`
   message (`client/viewer/viewer.js` 402–412), not by a later network event, so it is not what makes the 160 ms clusters.
7. **The crossorigin fix: rerun.** A scratch static server and Playwright's Chromium on `lab/page-open/downloader.html` as
   committed and with the attribute removed (`preload-count.js`, two visits each, **measured**, loopback, HTTP/1.1): with
   `crossorigin` the page asks `/wt/dev-transport.json` once, without it twice. Same result as the PR's net log at 160 ms.
8. **Code:** `run.mjs`'s VIEWER plane is the smallest that gives both pairs; `node --check` ok; comment budget ok; nothing in
   `server/`, `client/`, `deploy/` changed. **Line docs:** merged onto `claude/release-v0` (merge-tree, clean) both within 12 288
   bytes; on the PR's base `docs/lines/release.md` is already 12 676 (the base's, not this PR's). The gate's other steps were not run here.

## Blockers

None.

## Minors (for the row that gathers them)

* m1. The verdict calls row 3 "narrowed to the page and the config"; the pre-registered row reads "narrowed to the page alone:
  the reader's first picture does not move on this plane". The config's −1.01 (7/7) is a held prediction, not the decision's
  outcome: name the outcome as registered, the config's gain beside it.
* m2. The Result says the drops are "the plane's link"; they are the fill's sender overrunning the 300-packet queue (at 160 ms
  2 650 overflowed against 3 941 forwarded in `reader-h3-record` round 0), the overflow `docs/transport/transport-conclusions.md` already
  prices for BBR: a pointer there would say why frame 0 spreads.
* m3. "The 42 hooked visits' frames are bit-exact": the hooked arms have 41 counted visits (one VOID); neither the digests nor the
  crossorigin net logs are in the committed rows, so those two checks cannot be recomputed from them.
* m4. "55 KB gzipped": that is the 18 preloads concatenated and gzipped (54 646 B at -9); per file, as served, 61 819 B at
  gzip -6 and 70 008 B at -1 (**derived**, at `4e85ab1d3`). Prediction 3 held either way.
* m5. (**theory**, not measured) The same file's decoder WASM preload (`downloader.html:28`, `first-byte.html:12`) is `as="fetch"`
  without `crossorigin` while `wasm-glue.js` fetches it CORS-mode, and the fetch may run in a worker, which a document's preload
  cannot serve. The fair re-run's rows show one document entry for it, so whether it crosses the wire twice is unknown. It bears
  on the fair re-run's "preloading the decoder file early costs about two round trips", repeated in the owner's section; not on
  the product viewer, which preloads no WASM.

ready to merge: claude/first-visit-h3-viewer, d0f8aa8bb307e7fc5726ba8eb465ad2d148c9331 (not merged here: the row says so).
