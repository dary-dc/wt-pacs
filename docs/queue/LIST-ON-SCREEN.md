state: done
started: 2026-12-04 10:06 UTC
heartbeat: 2026-12-04 10:09 UTC
by: kpwHxwL1
outputs: a design in this file; docs/queue/LIST-ON-SCREEN/sizes.mjs and sizes.out (a synthetic index's bytes); nothing built
## Resume
Done. Nothing owed by this row. Owed to a row that builds it: I (section 4, item 1), tests first, mutated; and the phone cell named under *What would refute this*.

## Result

*Corrected 2026-12-04 (LIST-ON-SCREEN-FIX, by `LIST-ON-SCREEN-REVIEW.md`):* the writer moved from the demo's preparation script to one
step over the folder that is served, with the port added by the page and the start refusing a missing or older file (B1, items 3 and
§4.1, which said the demo's script wrote the links built); the study index's numbers cited as #165's with their scope and the name
cell's miss (M1, §3); the fields a pair check reads (m1, §1); the row's real shape and bytes beside the synthetic ones (m2, §2, §3);
8 to 26 rows a phone screen, was 10 to 25 (m3); one limit, 10 000 rows, was "about a thousand" and "about 10 000" (m4, §4.2-3); the
start's check by JSON dropped (m5). The old text is kept struck where a reader may have quoted it.

*Corrected 2026-12-04 (LIST-ON-SCREEN-FIX-2, by `LIST-ON-SCREEN-FIX-REVIEW.md`):* the start's refusal is keyed on content, not file
times: `rsync -a`, the deploy's own route, keeps an older series' times, so `[ meta -nt rows ]` let it be served unlisted
(B1, measured by that review's `routes.out`; items 3, §3's table, §4.1, the owner's paragraph); the refusal's callers named with what each
does (m1, §4.1); a row's bytes 18 to 98 B gz, was "about 0.1 KB" (n1, §4.1); the dial fields apart from the link re-counted, 28.6 B gz a
row against 26.2 inside it (n2, §2, §3, `LIST-ON-SCREEN-FIX-2/apart.out`).

1. Today the list reads every series' metadata, frame digests included, to draw four columns: 1 + N requests, about 3 to 44 KB gz a row (derived).
2. Describing only the rows on screen (V) cannot group views under their exact series, order or search: a row's place is unknown until its file is read (theory).
3. Recommended for today's hosts: `index.json` carries the rows themselves (`rowsOf`'s output, the views' dial fields without `port`), written by one node step over the folder that is served, which applies the id rule and the pair check; the page adds the port as it does today; `series-root.sh` refuses to start, naming the series, when the file is missing or was not written over the folder as it is now (the writer leaves one line a series, its id and the `cksum` of its metadata; the start rebuilds them and compares). ~~or older than a metadata file beside it~~ (corrected 2026-12-04, B1 of the second review: file times lie after `rsync -a`). The list fetches one file and no metadata. 26 B gz a row in the list's real shape with the dial fields inside each link, 28.6 B with them apart as below (`LIST-ON-SCREEN-FIX-2/apart.out`), 18 B without (derived, `LIST-ON-SCREEN-REVIEW/realrows.out`); 31 B and 98 B with random study identifiers in the synthetic shape (derived, `sizes.out`). No new process; the server container stays `sh` only. ~~written where the pairs are checked; links with R3's dial fields~~ (corrected 2026-12-04: that writer runs before the host and its port exist, and over the demo's folder only).
4. One limit, 10 000 rows (bytes derived; the phone's draw of 1 000 rows is the unmeasured cell that could lower it); past it, a name search or a second host, the study index of `docs/adr/study-index.md` (proposed, not built), a page at a time, rows of the same shape. ~~The same file to about a thousand rows; past about 10 000~~ (corrected 2026-12-04: two numbers for one limit).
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
  `resolutionPreview`; for `checkPair` and `pairOf` (`pair.js`) also `bitsStored`, `signed`, `photometric`, `rescale`, `perFrame`,
  `sourceFingerprint`, `lossy.depth` and the exact series' digests (one 16-hex digest a frame), which are most of the file's bytes; R3's
  link adds `lossy.depth`, `lossy.bitsStored` and `sourceFingerprint` (`dial-link.js` `dialFields`). The index's writer reads all of
  them; the page reads none. *(m1, added 2026-12-04.)*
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
* **What a click needs** is the row's links. With R3 (OPEN-DIAL-FIRST) an AV1 view's link carries the dial's fields `port n size bits
  lossy fp` (`dialFields`: frame count, matrix, bits, `q.g.depth[.cut]`, a 16-hex source fingerprint; under 90 B). `port` is known only
  where the page runs: `trustedPort` gives it where the transport file names the page's own host with no pinned certificate. So the index
  carries the links and each view's dial fields **without `port`**, and the page adds `port` to them, or leaves them off, exactly as
  `rowsOf` does today (a link with some dial fields and not all is refused by `dialOf`). ~~(frame count, codec, group length, matrix,
  bits, under 60 B); the index carries the links built, so the list needs no knowledge of them~~ (corrected 2026-12-04, B1 and m2).
* **On screen**: a phone shows about 8 to 26 rows (corrected 2026-12-04 from "10 to 25", m3) (derived from `list.html`'s 15 px font, 1.6 line height and cell padding, 30 px a
  one-line row, 54 to 78 px when the links wrap on a 360 px screen, a 640 to 800 px tall viewport). Drawing only those matters only when
  the rows themselves are too many to send.

### 3. The candidates

| | what is sent | tens of rows | thousands | grouping, order, search | who writes it | how it goes stale |
| --- | --- | --- | --- | --- | --- | --- |
| **today** | ids, then every metadata file | 1 + N requests, about 30 to 440 KB gz at 10 rows (derived) | 1 + 4 000 requests, 3 to 44 MB gz at 1 000 rows (derived) | in the page, from every file | `series-root.sh` | no-cache: as fresh as the files |
| **V: a metadata file asked as its row nears the screen** (the idea as stated) | ids, then about 10 to 25 rows' files, more on scroll | 1 + up to 4 x 25 requests | the same per screen; a scroll waits a round trip a screen | **none**: no grouping, order or search beyond the ids' order without every file | `series-root.sh` | as today |
| **I: one index file of rows** | one file: each row's list fields and its links | 1 request, 0.4 to 0.7 KB gz at 10 rows (real shape) | 1 request, **18 KB gz at 1 000 rows, 26 KB with the dial fields in each link, 29 KB with them apart** (derived, real shape, `realrows.out`, `apart.out`); 31 KB synthetic, 98 KB with random study identifiers; 0.3 MB and 1.0 MB at 10 000 (derived, `sizes.out`) | in the page, over every row; the writer's order | one node step over the folder that is served (`STUDIES`): every `<id>.metadata.json` with its `<id>.sbnd`, `series-root.sh`'s id rule, the pair check; run at the end of `demo-series.sh`, named in `deploy/README.md` for any other ingest (corrected 2026-12-04, B1: was the demo's script over its own `OUT`) | written whole, atomically, beside the files it reads; no-cache, so a rewrite is seen at the next open; `series-root.sh` refuses to start, by name, when it is missing or its sums are not the served folder's (§4.1; corrected 2026-12-04 from "older than a metadata file beside it") |
| **P: the study index, a page at a time** (`docs/adr/study-index.md`, proposed 2026-10-25, not built) | one page of rows (`GET /studies?limit=&offset=`), a study's series when it is opened | a database and an API for 10 rows | 25 to 50 rows a page, 10 to 20 KB of JSON (its §8); one list query p95 2.8 ms `db`, 3.6 ms `app`, the tuned shape's worst of its §11 cells, 10^6 studies, warm, concurrency 1, local (*measured by #165*, MySQL 8.4.6, cited in the ADR's §6.4; the ADR itself is theory, nothing built); its `name_family` cell at 1 000 misses the 10 ms query budget at 17 to 20 ms (the same section) | in the database: order, prefix search on names, accent-insensitive (§4, §5) | the receiver's publisher, from each study DB, by revision (§7) | the revision: an upsert replaces a study's rows only when its revision is higher; a daily reconcile |

**Two shapes, both labelled (corrected 2026-12-04, m2).** `realrows.out` (`LIST-ON-SCREEN-REVIEW/realrows.mjs`): the list's real `rowsOf`
over synthetic metadata of one study shape, `{name, about, ways: [{text, href}]}`, 364 B raw a row, 507 B with the dial fields in its links;
this is the shape meant wherever a real row is. *Added 2026-12-04 (n2):* §4.1 keeps each view's dial fields apart from its link and
without `port`; `LIST-ON-SCREEN-FIX-2/apart.mjs` re-counts that shape from the same rows (the dial fields moved into a `dial` object of
strings, `port` dropped): 545 B raw and **28.6 B gz a row at 1 000 rows**, against 26.2 B with them in the link (`apart.out`, derived; the
object's keys cost more than the query string's). Every byte figure below holds within that 10 %. `sizes.out` is the synthetic shape this design first used, kept for the identifiers' case:
`node sizes.mjs [ids]`, a synthetic row of an exact series with two views and a level series, list fields and four links
with their dial fields, 486 B raw; with `ids` it adds a patient name, ID, birth date, study date, accession and description of random text,
the case that compresses worst (655 B raw). Real identifiers compress better than random text; real descriptions repeat. Fixture limit:
one synthetic shape, gzip -6, no browser parse or render time.

### 4. Recommendation (theory)

1. **Now, for today's hosts: I.** `index.json` carries the rows themselves, `rowsOf`'s output written by the step that already reads
   every metadata file and checks each pair (PAIR-CHECK-PLACE moves the check there; until it is merged, `rowsOf` with `checkPair` runs
   there as it runs in the page today). **Corrected 2026-12-04 (B1):** that step, `demo-series.sh` with `pair-check.mjs`, runs
   before any host, `WT_URL` or certificate exists, and over its own `OUT` only, while `STUDIES` "holds what the DICOM ingest writes"
   (`deploy/README.md`) and may hold several `OUT`s. **The writer is one node step over the folder that is served**: it reads every
   `<id>.metadata.json` beside an `<id>.sbnd`, applies `series-root.sh`'s id rule (1 to 22 of `A-Z a-z 0-9 _ -`) and the pair check,
   and writes `rowsOf`'s rows (theory: importing `rowsOf` and `pair.js` from the client, so the rule lives once) with each view's dial
   fields apart from its link and **without `port`**. `demo-series.sh` runs it at its end; `deploy/README.md` names it for any other
   ingest. The page keeps `trustedPort` (one 0.1 KB fetch, as R3 already has) and adds `port` and the dial fields to each view's link
   where it gives one. `list.js` draws from one file and fetches no metadata; `exactOf`, `waysOf` and `rowsOf` leave
   the page. The idea's aim, nothing fetched that the screen does not show, is met better than by V: one request in place of 1 + 4N, and
   no per-frame byte reaches the list (about 30 to 1 400 times fewer bytes a row, derived from §1 and `sizes.out`).
   **Cost on today's small hosts:** no new process and no new service; one file of 18 to 98 B gz a row (`realrows.out`, `sizes.out`;
   was "about 0.1 KB", corrected 2026-12-04, n1); the server container keeps `sh` only.
   **The start's refusal, by content (corrected 2026-12-04, B1 of `LIST-ON-SCREEN-FIX-REVIEW.md`).** Beside the rows the writer writes
   `index.sums`, one line a series it listed, `<id> <cksum of <id>.metadata.json>`. `series-root.sh`, which already walks every served
   id, builds the same lines, sorts both bytewise (`LC_ALL=C sort`, so neither side depends on a glob's or a directory's order) and
   compares them (`comm -3`): any line on one side only **refuses the start and names its id** (listed and not served, served and not
   listed, or changed since it was listed). A missing `index.sums` refuses too. `cksum`, `sort`, `comm` and `cut` are coreutils, Essential
   in the image's Debian (read, not run in the image). `LIST-ON-SCREEN-FIX-2/named.sh` is the sketch as written here (`named.out`, dash
   0.5.12, coreutils 9.4, toy files: a missing file, a series copied in with older times, one replaced by an earlier-coded copy and one
   removed are each refused naming its id; the fresh folder and the writer run again start; its mutant keyed on ids alone starts on the
   replaced copy). Cost: two more processes a series at each start beside the several `series-root.sh` already runs (`basename`, `grep`, `od`, `tr`, `ln`, `cp`, `mv`),
   and reading each metadata file once more (theory; not timed). ~~refuses ... when it is missing while `EVERY_SERIES` is set, or older
   than any `<id>.metadata.json` beside it (`[ meta -nt rows ]`; dash's `test` has `-nt`, checked on dash)~~ (corrected 2026-12-04:
   `rsync -a`, `deploy/README.md`'s own route into `STUDIES`, keeps each file's time, so a series coded before the rows file and copied in
   is older than it and was served unlisted, measured on dash by `routes.out`, cases 2 and 3; a fresh checkout's times could also refuse
   a start for nothing). ~~refuses to start if a row names an id it skipped, rather than parse JSON~~ (corrected 2026-12-04, m5: no
   mechanism in `sh`, and the writer applying the id rule itself makes it unneeded).
   **Stale:** a series added, removed or whose metadata is rewritten without the step changes a line, and the host does not start until
   the step runs, whatever the files' times. **The silent case** (served, not listed): without that refusal, a series added to `STUDIES`
   by any route, `rsync -a` included, would be served and missing from the list with nothing said; the refusal by content is what closes
   it. **Not caught:** an `.sbnd` replaced under an unchanged metadata file (the sums read the metadata only). The row is then still
   right, since a row is made of the metadata alone; what is wrong is the bundle, which the writer's pair check would have refused. An
   exact frame then fails its digest at the click; a view's frames carry no digest the page checks (theory). Summing each bundle whole
   would close it at the cost of reading every bundle at every start (the largest fixture is 107 MB): not proposed. What a stale row can do: a link whose dial fields disagree with the metadata is refused with its reason when the
   metadata lands (R3's rule), a re-ingested exact frame fails its digest; a series gone answers 404 at the click.
   **Who else runs `series-root.sh` (added 2026-12-04, m1).** The refusal lives in `series-root.sh`, which runs only for several series;
   `server-start.sh` calls it only with `EVERY_SERIES` set, so a one-series start is unchanged. The other callers, and what each does:
   * `deploy/server-start.sh`, `EVERY_SERIES=1`: refused by name until the writer has run over `STUDIES`; `deploy/README.md`'s fill
     (`rsync -a <from>/ "$STUDIES"/`) is followed by the writer's command, so the route the guide gives starts.
   * `deploy/check_equivalence.sh` (`SEVERAL`, two copies of the fixture's metadata as `several-a` and `several_b`): runs the writer
     over `SEVERAL` before `series-root.sh` (it runs on the host, where the gate already has node), and its probes then read
     `/series/index.json` as rows.
   * `deploy/server_start_test.sh` (`a1`, `b2` with `{"frameCount": 1}`, no writer: those files are not a series `rowsOf` can read):
     writes the two lines of `index.sums` itself with `cksum`, and gains three cases, each mutated: `index.sums` missing, refused;
     `b2`'s metadata changed after it, refused naming `b2`; a third series added after it, refused naming it.
   * The image's `/studies` (`COPY fixtures/us_cine_smoke /studies`) and compose's default `STUDIES` (`../fixtures/us_cine_smoke`):
     no rows file today, so `EVERY_SERIES=1` on the defaults, which lists one row today, would refuse. Two options: commit the
     writer's `index.json` and `index.sums` into `fixtures/us_cine_smoke`, with the gate re-running the writer there and failing on any
     difference (the defaults keep listing their one row); or let the defaults refuse, by name, with the writer's command in the
     message (nothing committed; `EVERY_SERIES` on the defaults serves one series, which `EVERY_SERIES` unset already does).
     **Recommended: the second**, the simpler (theory: no case is known that needs a list of the one fixture; the first is one gate
     step and two files to keep true). The owner may say otherwise.
2. **Up to 10 000 rows: the same file, no paging** (one limit, corrected 2026-12-04 from "about a thousand", m4). The bytes are derived
   to 10 000 rows: 0.2 to 0.3 MB gz in the real shape, 1.0 MB with random identifiers; the phone's parse and draw of 1 000 rows is the
   unmeasured cell, and it alone could lower the limit. 18 to 98 KB gz at 1 000 rows is under one tenth of a second at 10 Mbit/s (derived);
   order is the writer's (by id today; newest first once a study date exists); a filter over the rows in the page is a search for this
   size. Rendering only the rows on screen is not needed here (a table of a thousand rows is not measured on a phone; that is the cell
   to run before claiming otherwise).
3. **Thousands, several hosts, or identifiers in the list: P**, the study index as `docs/adr/study-index.md` proposes, a page at a time,
   search and order in the database. The row's shape is I's, so the list code changes its URL, not its drawing. Not built now: no host
   has that many series and the ADR's questions (§10) are open. The point where I stops being enough: 10 000 rows (0.2 to 1.0 MB gz,
   derived), or the first list that must search names, or the second host (the ADR's T1), whichever comes first. A name search is
   where P is weakest as measured: #165's `name_family` cell at 1 000 missed its 10 ms query budget at 17 to 20 ms (M1).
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
need. The browser then asks for one file instead of one per series. Running the list's own code over made-up studies, that file is about 26 bytes compressed
per row, or up to about 98 with patient fields, so a thousand rows is about 26 to 98 KB, against megabytes today, and one file is
enough to about ten thousand rows. *Corrected 2026-12-04:* the step that writes the file is not the demo's preparation script, which runs
before the host exists and so cannot know the port the links need, and which only sees its own folder. It is one step run over the folder
the host serves; the page adds the port as it already does; and the host refuses to start when the file is missing or does not match the
series beside it, so a new series can never be served while silently missing from the list. *Corrected again 2026-12-04:* "does not match" was first
judged by the files' dates, and the copy command our own deploy guide uses keeps a file's original date, so a series prepared last week and
copied in today looked older than the list and was served unlisted. The list's writer now leaves a short fingerprint of each series it
listed, and the host's start, which already walks every series, recomputes them and refuses, naming the series, when any differs. Past about ten thousand rows, or once the list must search patient names or the studies sit on several hosts, the list should come
a page at a time from the study index the October design proposed (a small database with an API); its rows have the same shape, so the list
page only changes where it asks. Nothing is built, and nothing was timed on a phone; the one check that could change this is named above.

