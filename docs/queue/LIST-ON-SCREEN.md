state: done
started: 2026-12-04 10:06 UTC
heartbeat: 2026-12-04 10:09 UTC
by: kpwHxwL1
outputs: a design in this file; docs/queue/LIST-ON-SCREEN/sizes.mjs and sizes.out (a synthetic index's bytes); nothing built
## Resume
Done. Nothing owed by this row. Owed to a row that builds it: I (section 4, item 1), tests first, mutated; and the phone cell named under *What would refute this*.

## Result

1. Today the list reads every series' metadata, frame digests included, to draw four columns: 1 + N requests, about 3 to 44 KB gz a row (derived).
2. Describing only the rows on screen (V) cannot group views under their exact series, order or search: a row's place is unknown until its file is read (theory).
3. Recommended for today's hosts: `index.json` carries the rows themselves (`rowsOf`'s output, links with R3's dial fields), written where the pairs are checked; the list fetches one file and no metadata. 31 B gz a row, 98 B with study identifiers (derived, synthetic, `sizes.out`). No new process; the server container stays `sh` only.
4. The same file to about a thousand rows; past about 10 000, a name search or a second host, the study index of `docs/adr/study-index.md` (proposed, not built), a page at a time, rows of the same shape.
5. Not V. Not measured: parse and draw time on a phone; the cell is named.

## Design

**The question** (the owner's idea): only the rows on the screen are described. Today the list fetches every series' metadata
to draw itself. Read at `claude/release-2026-12-03` `1d02a7188`, with `claude/pair-check-place` `5a35c53ac` (unmerged) and
`docs/queue/OPEN-FROM-LIST.md` (R3, being built by OPEN-DIAL-FIRST). Labels: **read** (code or a document named), **derived**
(arithmetic, or a synthetic file built here), **theory**, **source**. Nothing timed; no browser, no phone, no host run.

### 1. What the list does today (read)

* `scripts/series-root.sh` (run by `deploy/server-start.sh` with `EVERY_SERIES`, the server container: `sh` and `openssl`, no
  node) copies each `<id>.metadata.json` and writes `index.json`, the ids only. nginx serves both `no-cache` (revalidated each open).
* `client/viewer/list.js` fetches `/series/index.json`, then **every** id's metadata at once (`Promise.all`), then `rowsOf`: an exact
  series that AV1 views name is one row, its views, exact and level deliveries its links; a level series is never a row.
* What a row needs of each metadata file: `frameCount`, `width`, `height`, `modality`, `codec`, `lossy.q`, `lossy.g`, `exactSeries`,
  `resolutionPreview`, and for `checkPair` the exact series' digests (one 16-hex digest a frame), which are most of the file's bytes.
  So the list downloads every frame digest of every series to show four short columns.
* Cost (derived, OPEN-FROM-LIST §3's synthetic metadata): 0.8 KB gz a series at 50 frames, 3.3 KB at 280, 10.9 KB at 1 000. A row of
  one exact series, two views and its level series is four files: about 3 to 44 KB gz and four requests a row.

### 2. What decides the shape (theory)

* **Grouping, order and search need every row's fields at once.** A view is put under its exact series, and a level series is
  hidden, only by reading the view's and the level's own fields; a list sorted by date or filtered by a name needs that field of
  every row, on screen or not. A description fetched as its row nears the screen cannot do any of the three: the row's place in
  the list is not known before its file is read.
* **So the list's fields must come together, from one place, before the list is drawn**; the per-frame data must not. That place
  is an index: one record a row with what the row and a click need, and nothing per frame.
* **What a click needs** is the row's links. With R3 (OPEN-DIAL-FIRST) a link carries the dial's fields (frame count, codec, group
  length, matrix, bits, under 60 B); the index carries the links built, so the list needs no knowledge of them.
* **On screen**: a phone shows about 10 to 25 rows (derived from `list.html`'s 15 px font, 1.6 line height and cell padding, 30 px a
  one-line row, 54 to 78 px when the links wrap on a 360 px screen, a 640 to 800 px tall viewport). Drawing only those matters only when
  the rows themselves are too many to send.

### 3. The candidates

| | what is sent | tens of rows | thousands | grouping, order, search | who writes it | how it goes stale |
| --- | --- | --- | --- | --- | --- | --- |
| **today** | ids, then every metadata file | 1 + N requests, about 30 to 440 KB gz at 10 rows (derived) | 1 + 4 000 requests, 3 to 44 MB gz at 1 000 rows (derived) | in the page, from every file | `series-root.sh` | no-cache: as fresh as the files |
| **V: a metadata file asked as its row nears the screen** (the idea as stated) | ids, then about 10 to 25 rows' files, more on scroll | 1 + up to 4 x 25 requests | the same per screen; a scroll waits a round trip a screen | **none**: no grouping, order or search beyond the ids' order without every file | `series-root.sh` | as today |
| **I: one index file of rows** | one file: each row's list fields and its links | 1 request, 0.6 to 1.4 KB gz at 10 rows | 1 request, **31 KB gz at 1 000 rows, 98 KB with study identifiers; 0.3 MB and 1.0 MB at 10 000** (derived, `sizes.out`) | in the page, over every row; the writer's order | the step that already reads every metadata file and checks the pairs (`scripts/demo-series.sh` with PAIR-CHECK-PLACE's `pair-check.mjs`, node) | written whole, atomically, beside the files it reads; no-cache, so a rewrite is seen at the next open |
| **P: the study index, a page at a time** (`docs/adr/study-index.md`, proposed 2026-10-25, not built) | one page of rows (`GET /studies?limit=&offset=`), a study's series when it is opened | a database and an API for 10 rows | 25 to 50 rows a page, 10 to 20 KB of JSON (its §8); query p95 2.8 ms at 10^6 studies (*measured*, its §6.4, #165, MySQL) | in the database: order, prefix search on names, accent-insensitive (§4, §5) | the receiver's publisher, from each study DB, by revision (§7) | the revision: an upsert replaces a study's rows only when its revision is higher; a daily reconcile |

`sizes.out`: `node sizes.mjs [ids]`, a synthetic row of an exact series with two views and a level series, list fields and four links
with their dial fields, 486 B raw; with `ids` it adds a patient name, ID, birth date, study date, accession and description of random text,
the case that compresses worst (655 B raw). Real identifiers compress better than random text; real descriptions repeat. Fixture limit:
one synthetic shape, gzip -6, no browser parse or render time.

### 4. Recommendation (theory)

1. **Now, for today's hosts: I.** `index.json` carries the rows themselves, `rowsOf`'s output written by the step that already reads
   every metadata file and checks each pair (PAIR-CHECK-PLACE moves the check there; until it is merged, `rowsOf` with `checkPair` runs
   there as it runs in the page today). `list.js` draws from one file and fetches no metadata; `exactOf`, `waysOf` and `rowsOf` leave
   the page. The idea's aim, nothing fetched that the screen does not show, is met better than by V: one request in place of 1 + 4N, and
   no per-frame byte reaches the list (about 30 to 1 400 times fewer bytes a row, derived from §1 and `sizes.out`).
   **Cost on today's small hosts:** no new process and no new service; one file of about 0.1 KB gz a row; the server container keeps
   `sh` only (`series-root.sh` copies the file and refuses to start if a row names an id it skipped, rather than parse JSON).
   **Stale:** the file and the metadata files are written by the same step; a series rewritten without that step leaves its row stale
   until it runs again. What a stale row can do: a link whose dial fields disagree with the metadata is refused with its reason when the
   metadata lands (R3's rule), a re-ingested exact frame fails its digest; a series gone answers 404 at the click.
2. **Up to about a thousand rows: the same file, no paging.** 31 to 98 KB gz is under one tenth of a second at 10 Mbit/s (derived);
   order is the writer's (by id today; newest first once a study date exists); a filter over the rows in the page is a search for this
   size. Rendering only the rows on screen is not needed here (a table of a thousand rows is not measured on a phone; that is the cell
   to run before claiming otherwise).
3. **Thousands, several hosts, or identifiers in the list: P**, the study index as `docs/adr/study-index.md` proposes, a page at a time,
   search and order in the database. The row's shape is I's, so the list code changes its URL, not its drawing. Not built now: no host
   has that many series and the ADR's questions (§10) are open. The point where I stops being enough: about 10 000 rows (0.3 to 1.0 MB gz,
   derived), or the first list that must search names, or the second host (the ADR's T1), whichever comes first.
4. **Not V.** It costs a round trip a screen on scroll, and it cannot group, order or search. It would be worth having only if a row
   needed per-series data the index cannot carry, and none does.

**What would refute this:** a phone that parses and draws I's file of a thousand rows slower than today's list of ten (not measured;
the cell: `list.html` from a file of 10, 100 and 1 000 synthetic rows, time to the table drawn, 10 loads each, on one phone); or a row
field that must be fresher than the index's writer (none known).

**Not decided here:** the index's name (`index.json` already names it on the host; the ADR's *study index* is the database, a
different thing; the glossary should hold one name for each once both exist); identifiers in the list (none today; the ADR's `no-store`
question §10 Q7).

**For the owner, in plain words.** Today, to draw the list, the browser downloads the full description of every series on the host,
including a fingerprint of every frame, just to show a name, a modality, a frame count and a size. Your idea, describing only the rows on
the screen, would cut that, but it breaks three things the list needs: putting each study's views under one row, sorting, and searching. All
three need some fields of every row, not only the visible ones, because the browser cannot know where a row belongs before reading it. The
better shape keeps your aim (nothing downloaded that the screen does not need) by moving the work to the host: when the series are prepared,
the same step that already reads every description and checks each pair writes one small list file with exactly what each row and each click
need. The browser then asks for one file instead of one per series. By arithmetic on a synthetic list, that file is about 31 bytes compressed
per row, or about 98 with patient fields, so a thousand rows is 31 to 98 KB, against megabytes today. That holds to about a thousand rows with
no paging. Past about ten thousand rows, or once the list must search patient names or the studies sit on several hosts, the list should come
a page at a time from the study index the October design proposed (a small database with an API); its rows have the same shape, so the list
page only changes where it asks. Nothing is built, and nothing was timed on a phone; the one check that could change this is named above.

