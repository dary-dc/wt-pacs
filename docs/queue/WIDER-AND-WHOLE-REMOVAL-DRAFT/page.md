# What goes, truly, if *wider* and *whole series* go

Written 2026-12-30 by WIDER-AND-WHOLE-REMOVAL-DRAFT. The removal is done, on `claude/wider-and-whole-removal`
`88cd87ac9` from `claude/release-v0` `8f4e57e66`, draft PR 1102 into `claude/release-v0`. **It will never be merged
or marked ready.** It decides nothing by itself: the owner decides on this diff. Labels: **counted** (from
`git diff --numstat 8f4e57e66 88cd87ac9`), **read** (in code), **estimated** (read, not done).

## 1 · What was removed (counted, read)

I followed each name to its last use, and then removed whatever only those uses kept alive. I did not reuse the
earlier table.

* **The presets** (`client/view/presets.js`): the two rows and the `keepMs` field. A preset is now a single number,
  `decode`. A device whose saved choice is *wider* or *whole series* opens *nearby*. A link `?preset=wider` is refused
  as an unknown preset, by the same refusal as any other unknown name.
* **The downloader** (`client/transport/downloader.js`, −78 +9): `keepOrder`, `unkept`, `keepStopped`, `refetched`,
  `serveKeep`, `keptAhead`, `keepAhead`, `unkeep`, the `"keep"` cases in `fail`, `landed` and `isQuiet`;
  `uncached()`, the refetch of a kept keyframe whose decode failed (it acted only under `keepMs`); and `goodput`
  with the first-to-last timing in `fillHandlers`, which only `serveKeep` read. `toCache` loses its `ahead`
  argument. The `"uncached"` message from `read()` stays: a refused cache read still sends it.
* **The want's decode count** (missed by the earlier table): it mattered only when a keep part ran. Without one,
  the controller always sent a count equal to the whole want. Removed: `decodeFirst` and `#keepAhead` in the
  controller, which simplifies `want()` and `#parts()` (now `#order()`); the store's `decodeFirst`, `askedDecoded`
  and `#owedDecoded`; `decodeFirst` in `consumer.want` and in the worker's `want` message; `setWant`'s second
  argument; `openingWant`'s early return; `keepMs` in `view.js`, `view-worker.js` and `viewer.js`.
* **The cache**: `room()`, which only `serveKeep` read.
* **Telemetry**: the consumer's `cached.ahead` (its count becomes `cached.frames`), the screen's sum of the two
  counts, and the report's `view.cachedAhead`. Removing a field moves the report to **schema 8**, so the server's
  `reports.rs` now keeps schemas 1 to 8. That is the server's only change: 2 product lines and 4 test lines. The
  ADR's table says which fields a schema-7 line has that a schema-8 line lacks.
* **The level series' refusal** of a keep preset (`viewer.js`, `level-check.mjs`), and its README paragraph.
* **The server** has no code of the keep part's own (**read**). The keep part asked for its frames as ordinary fill
  runs, through the same `stream_frames` path *nearby* uses. The "everything about K, on the server" the owner
  expected is none, apart from the report's schema range.

## 2 · The count (counted), and where the earlier one was wrong

| area | files | removed | added | net |
| --- | --- | --- | --- | --- |
| product, client | 11 | 151 | 50 | −101 |
| product, server | `reports.rs` | 2 | 2 | 0 |
| tests | 8 `*.test.mjs` and `reports.rs`'s test | 266 | 30 | −236 |
| page checks | `series-check`, `level-check`, `crafted`, `check`, `run_check.sh` | 11 | 9 | −2 |
| lab | 10 | 37 | 18 | −19 |
| docs | 5 current-design files and the client line doc | 26 | 26 | 0 |

In the product files (with `reports.rs`'s own tests), code lines are −121 / +44 and comment lines −30 / +12. The added lines are
rewritten lines (a shorter `want()`, `setWant`, `#order()`), not new behaviour. Three comments were cut to keep the
three files inside the comment budget.

Where §1 of WIDER-AND-WHOLE-WORTH was wrong. It counted **≈ 80 product lines**; the true figure is **101 net, 151
removed**. The gaps:

1. It missed the want's decode count: the store (−9 net), `consumer.want`, the worker message, `view.js` and
   `view-worker.js`. It counted the controller at 5 lines; the controller is −12 net (−26 / +14).
2. It counted the `uncached` message as keep-only. It is not: a refused cache read sends it under every preset, and
   it stays. Only `uncached()`, the keyframe refetch, was keep-only.
3. It missed the report: `cachedAhead` goes, so the schema moves to 8, the server's accepted range moves, and the
   ADR's tables change.
4. It missed `screen.js`'s cache line, `cache.test.mjs`'s `room()` check, and `consumer.test`, `screen.test`,
   `telemetry.test`, which read `cached.ahead`.
5. Tests: it estimated ≈ 230 lines; the count is −262 / +26.
6. Page checks: it estimated ≈ 6; the count is 11 removed, 9 rewritten. `series-check`'s test that a link wins over
   the saved choice is kept, on *nearby*.
7. It did not count `lab/` at all.

What stays and why. *Nearby*, *on demand* and the cache of frames already decoded behave as before. These tests
pass on the branch (node 22, this container) and cover them:

* `downloader.test.mjs`, everything but the keep-ahead section: the cache's kept frame, keyframe and want not
  asked; a read refused; a restarted group read from the cache; the opening run; and the rest.
* `controller.test.mjs` 85/85; `presets.test.mjs` ("every preset cuts the one order", on both); `window.test.mjs`;
  `ask-order.test.mjs`; `cache.test.mjs`; `consumer.test.mjs`; `telemetry.test.mjs`; `screen.test.mjs`;
  `view*.test.mjs`; `list`, `dial-link`, `pair` and `one-port`.
* `crafted.mjs` in headless Chromium; the server's `reports` tests; the comment budget; the settings guard; the doc
  links (3 unresolved, the same 3 as on the base).

**Not run here.** The gate stops at its prerequisite step: this container has no WASM client build and no decoder
vendor, and the worker installs nothing. So `run_check.sh` (the page check, the strip under both presets),
`run_browser.sh` (the downloader in Chromium), `series-check`, `level-check` and the rest of the gate are left to
CI's gate on PR 1102, which passed whole at `88cd87ac9` (product, lab, native, deploy; run 52843922110). `gate.log` here holds this container's refused prerequisite.

Lab: I edited only the tools that run against today's client:

* `rn-app`, `redial-fill-once`, `ask-order/trace`, `view-dk/trace` (the decode count);
* `page-open/order-trace` (its wider arm);
* `release-on-android/visits.py` (its two scenarios);
* `server-restart/page.mjs` (its fill state, now on *nearby*);
* `visit-report/cost.mjs`;
* the mutant lists `window-v0/mut.sh` and `demo-metrics/mut.sh`.

I left unchanged the harnesses that rerun a recorded measurement on trees named by path, since they still rerun at
their commits: `keep-ahead-depth/` (run.mjs and four patches), `read-ahead/`, `return-seen-wait/`'s W and DW arms,
and `ranked-deep-cause/`'s K cell. They would go only if those reruns are given up. The evidence pages and their raw
rows are records, and are unchanged.

## 3 · On `claude/ordered-list` `36a13101a`, reading only: what more goes if the list is the only way (estimated)

The list's switch excludes the keep part (`listed()`: `!(cfg.keepMs > 0)`). With both presets gone the list never
has to carry a keep range, so it could become the only way *nearby* fetches, and *on demand* would keep its asks.
Then the fill and its stop go as well:

* **Server, product, ≈ 75 lines.** In `planner.rs` (≈ 50): `Command::Fill`, `Command::EndStream`, `struct Fill`
  with its impl, `fill_step`, `fill_range`, and the fill's cases in `decide`. In `server.rs` (≈ 10):
  `parse_opening_ask`'s and `forward`'s mapping of `stream_frames` and `end_stream`. In `common/fod` (≈ 15): the two
  variants, their encoding, and `ask=fill:` in the address.
* **Server, tests, ≈ 150 removed and ≈ 10 rewritten.** Removed: `planner.rs`'s ten fill tests (`a_fill_recites…`,
  `end_stream_stops…`, `a_bad_range…`, `an_empty_series…`, `a_fill_counts_once…`, `upcoming_reads_past_an_end_stream`
  and the like), `server.rs`'s `stream_frames_range_arrives_whole_and_alone` and
  `end_stream_stops_a_fill_on_the_wire`, and fod's round-trip. Rewritten to drive a list, not removed: the server
  tests that use a fill only to test something else, such as an ask during a fill, a goodbye or a close mid-fill,
  or the send window (≈ 500 lines touched).
* **Client, ≈ 165 lines.** In `downloader.js` (≈ 90): `nextRun`, `runEnd`, `owes`, `fillHandlers`, `issueFill`,
  `addToFill`, `forgetEnded`, `ended`, `runs`, the run branch of `serveWant` and the `?list=` switch. The TS
  session's `fillFrames`, `armFill` and `endStream` (≈ 25). The WASM session's `fill_frames` and `end_stream` (≈ 40)
  and the WS mapping's `stream_frames`. The opening ask in the address would become a list, a change rather than a
  removal.
* **Docs.** WIRE.md §An ask during a fill (120 lines) and the fill's rows in §FoD messages.

**Both figures.** Removing the two presets is −101 product lines, done and counted. Making the list the only way on
top of that is about −240 more product lines (estimated), with about −150 test lines and about 500 test lines
rewritten. That second step is a separate change, possible only once the keep part is gone, and nothing here does it.

## 4 · What stops working, for whom (from WIDER-AND-WHOLE-WORTH, corrected 12-30)

* **A reader of a series larger than its memory window**: among the fixtures only `dbts_b1`, W 15 of 50. Measured on
  one series and one link:
  * a 49-step scroll at 20 Mbit/s waits 960 ms more;
  * a 1.7 s or 3 s link silence costs 364 or 1 244 ms more;
  * a jump to frame 20 at 2 s, inside the keep part's reach, takes ×1.37 on LTE (772 → 1 060 ms) and ×1.74 on LOSS
    (2 043 → 3 558 ms).
  
  The other way, the far jump no longer pays the keep part's +80 to +98 ms, nor its ×3.5 on LTE and ×4.6 on LOSS just
  after the window fills.
* **A reader through a long loss**: only *whole series* kept reading the whole series offline. Nobody has asked for
  it.
* **A second visit**: the frames already seen stay on disk under every preset. Only frames never seen, fetched ahead
  on the first visit, are fetched again (derived: 0.19 s of link each at 20 Mbit/s).
* **A playback loop, or a return to a place left**: nothing changes. The cache serves them under *nearby*.
* **The proposal of a short one-way keep part in the default** (keep-ahead-depth §9.2.1, "remove both, one-way K"
  in WIDER-AND-WHOLE-WORTH §5): this branch removes the code it would reuse. Choosing that option means keeping most
  of the keep part under one number, not this diff.
* **Device settings and links**: a saved *wider* or *whole series* opens *nearby*. A link with `?preset=wider` or
  `?preset=whole-series` is refused by name. Reports become schema 8, without `view.cachedAhead`.
* **Lab rows and tools** (§2): the *wider* arms of `page-open`, `release-on-android` and `server-restart`'s
  whole-series fill (now *nearby*), on today's tree. `keep-ahead-depth`, `read-ahead`, `return-seen-wait` W/DW and
  `ranked-deep-cause` K rerun only on their pinned trees. The ledger's KEEP-AHEAD-* and STOP-KEEP-REACH lines and
  MODES-ONE-WINDOW's block rest on the keep part.

**Fixtures and limits.** All counts are counted from the diff. Every figure in §4 is someone else's measurement,
quoted: one series (`dbts_b1-q8-g8`), the 20 Mbit/s and relay links, a 4-vCPU cloud container, headless Chromium,
no phone. Nothing was measured here. §3 is read and estimated, not done.

## 5 · In plain words, for the owner

You asked what really goes if *wider* and *whole series* go. I removed them for real, on a branch that will never be
merged, so you can look at the diff.

* **The product** loses about 100 lines, not the 80 the earlier page said. Most of it is in the downloader's
  fetch-ahead logic. The rest is bookkeeping that existed only for it: a count of how many of the wanted frames to
  decode, which the page carried through five files.
* **The server** loses nothing of its own. It served the fetch-ahead as ordinary downloads. The only server line
  that moves accepts the visit report's new version number, because one field of the report goes.
* **Tests** lose about 240 lines. The page checks, the lab tools and the docs only shift.
* **The two settings that stay** (*nearby*, *on demand*) and the copy of every frame already seen on the device
  behave as before. Every unit test that covers them passes here. The browser checks could not run in this container;
  CI ran the whole gate on the draft PR and it passed.

There is a second, bigger step this removal makes possible. The new ordered list could become the only way the page
downloads, and the server's separate "download a range" path and its "stop" message could then go too: about 240
more product lines and 150 test lines, by reading, not by doing it.

What readers lose is what the earlier page found. On the one test series bigger than the phone's memory, scrolling
and a short network drop get about a second slower, and a far jump gets about a tenth of a second faster. Nobody can
read offline through a long outage any more. If you might want a small look-ahead in the default later, this diff
removes the code it would reuse.
