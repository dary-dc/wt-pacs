state: done
started: 2026-12-04 12:46 UTC
heartbeat: 2026-12-04 12:50 UTC
by: ArYF9yjY
outputs: findings here (one blocker B1; M1; m1-m5); LIST-ON-SCREEN-FIX and -FIX-REVIEW appended to docs/queue-2026-11-30.md; harness LIST-ON-SCREEN-REVIEW/realrows.mjs and realrows.out. Read: docs/queue/LIST-ON-SCREEN.md, sizes.mjs, sizes.out at the ledger's 3ea85c91b; client/viewer/list.js, pair.js, scripts/series-root.sh, deploy/ at claude/release-2026-12-03 1d02a7188; claude/pair-check-place 99623a40e; claude/open-dial-first fefcdee25. Nothing built, nothing merged.
## Resume
Done. LIST-ON-SCREEN-FIX is due (the design's text only; no build, no run asked). To re-run the check here: git worktree add the two branches, then node docs/queue/LIST-ON-SCREEN-REVIEW/realrows.mjs <tree>/client/viewer/list.js [port] (node 22).

## Result

Verdict: **one blocker (B1)**. The recommendation, one file of rows in place of every metadata file, stands; the writer it names cannot write it.

**B1. The named writer cannot build R3's links and covers only the demo's folder (read).** §4 item 1 has `scripts/demo-series.sh` with `pair-check.mjs` write
`index.json` with "the links built, so the list needs no knowledge of them". Three facts at the read commits say otherwise:
* R3's link carries `port` (`claude/open-dial-first` `dial-link.js` `dialFields`), and the list sets it only where `trustedPort` finds the transport on the page's own
  host with no pinned certificate (`list.js`, `location.hostname`, `cert_sha256`). The ingest runs before any host, `WT_URL` or certificate exists; `series-root.sh`
  knows them at start but is `sh` only (the server image is `debian:bookworm-slim` plus `openssl`, `deploy/Containerfile` line 46-47).
* `deploy/README.md` (line 152): "`STUDIES` holds what the DICOM ingest writes" (`FIXTURES.md` §From DICOM). `pair-check.mjs` runs only at the end of
  `demo-series.sh`, over its own `OUT`. A series ingested any other way, or two `OUT`s copied into one `STUDIES`, has no row, or a row file that lists part of what is served.
* So the stale case the design states ("a series rewritten without that step") misses the silent one: a series added to `STUDIES` is served and **not listed**, with nothing said.
Fix (design text only): the file is written over the folder that is served, by one node step that reads every `<id>.metadata.json` there, applies `series-root.sh`'s id
rule and the pair check, and writes the rows **without** `port`; `demo-series.sh` runs it at its end and `deploy/README.md` names it for any other ingest; the page keeps
`trustedPort` (one 0.1 KB fetch, as R3 already has) and adds the port to each view's link. `series-root.sh` refuses to start, by name, when the file is missing while
`EVERY_SERIES` is set, or older than any metadata file beside it (`[ meta -nt rows ]`; dash's `test` has `-nt`, checked here on dash).

**M1. The study index is cited without the scope of what it measured (read).** The design's "query p95 2.8 ms at 10^6 studies (*measured*, its §6.4, #165, MySQL)" is
§6.4's `db` time (3.6 ms `app`) for the tuned shape's worst of §11's cells, warm, concurrency 1, local. The same section: "The added `name_family` @ 1000 cell misses the
query budget already at 0 ms (17–20 ms)". §4 item 3 sends "the first list that must search names" to P, so the name cell's miss belongs beside it. The ADR's own header
reads "theory only: nothing built, nothing timed": the numbers are #165's, not the ADR's, and should be cited so.

**Minors (folded into the fix).**
* m1. §1's "what a row needs" omits what `checkPair` and `pairOf` read beyond the digests: `bitsStored`, `signed`, `photometric`, `rescale`, `perFrame`,
  `sourceFingerprint`, `lossy.depth` (`pair.js`). It matters for B1's writer, which must read them.
* m2. The synthetic row is not the real shape: `rowsOf` gives `{name, about: [modality, "N frames", "W×H"], ways: [{text, href}]}` with URL strings, and R3's fields are
  `port n size bits lossy fp` (16-hex `fp`), not "frame count, codec, group length, matrix, bits". **The bytes hold**: the real `rowsOf` over synthetic metadata of the
  same study shape gives **18.4 B gz a row at 1 000 rows without R3's fields, 26.2 B with them**, against `sizes.out`'s 30.9 (*derived*, `realrows.out`; one shape, random
  digests and fingerprints, gzip -6). `sizes.mjs` re-derives `sizes.out` byte for byte here (node 22.23).
* m3. Rows on a phone screen: the design's own numbers (640 to 800 px, 30 to 78 px a row) give about 8 to 26, not 10 to 25.
* m4. §4 item 2 stops the single file at "about a thousand rows", item 3 at "about 10 000": say what holds between (the bytes are derived to 10 000; the phone's draw of 1 000
  is the unmeasured cell), so the limit is one number with its label.
* m5. "refuses to start if a row names an id it skipped, rather than parse JSON" has no mechanism in `sh`; B1's writer applying the id rule itself makes it unneeded.

**Confirmed (read, derived).** §1 reads `list.js` and `series-root.sh` correctly: `index.json` holds ids only; every id's metadata is fetched at once (`Promise.all`); a
level series is never a row; nginx revalidates JSON (`Cache-Control: no-cache`, `deploy/README.md`). Every series carries one 16-hex digest a frame (`ingest.py`
`metadata()`, views included), so 3 to 44 KB gz a row holds (`realrows.out`: 7.0 KB at a mean 160 frames). §2's claim holds: rows asked as they near the screen cannot
group, order or search, because a view joins its exact series only through its own `exactSeries` and a level series hides only by its own `resolutionPreview`; ids are
free text, so no naming rule stands in. The shapes the design did not name reduce to its own: a thin index of grouping keys with each row's file fetched near the screen is I
plus V, and V adds nothing while a row's fields fit in 30 B; drawing only the rows on screen from I is item 2's unmeasured cell. One file of rows is the simplest shape that
meets the idea on today's hosts, once B1's writer is placed. Gate: not run (nothing built; the row's output is a design).

**For the owner, in plain words.** The design is right about what to do: today the list downloads every series' full description, including a fingerprint of every frame,
just to show four short columns, and the fix is one small file that lists the rows. I re-ran its arithmetic and also ran the list's real code over made-up studies of the same
shape: the real rows are a little smaller than the design said, about 26 bytes compressed per row, so a thousand rows is about 26 KB instead of several megabytes. What needs
fixing is who writes that file. The design has the demo's preparation script write it, but that script runs before the host exists, so it cannot know the port the links
need, and a host can also be filled by other tools that never run it. Then a new series would be served but silently missing from the list. The fix is small and on paper
only: one step that reads every series in the folder the host serves writes the file, the page adds the port as it already does, and the host refuses to start when the file
is missing or older than the series beside it. The study database the design proposes for very large lists is also cited a little too generously: its fast numbers are for
simple lists, and its name search was measured slower than its own budget.
