state: done
started: 2026-12-04 14:06 UTC
heartbeat: 2026-12-04 14:54 UTC
by: LPj4PH31
outputs: findings here (no blocker; M1; m1-m2; n1-n2); probes in LIST-PRELOAD-REVIEW/ (probe.mjs, run from lab/page-open/ of the branch; rows probe-A to probe-D). Read: claude/list-preload 95ae66867 against claude/release-2026-12-03 1d02a7188. No FIX row (no blocker). Nothing merged; PR 492 stays a draft for the next release
## Resume

Done 2026-12-04 14:54 UTC. Nothing left for this row. M1, m1 and m2 are text and one test, for the row that brings `claude/list-preload` into a release.

Claimed 2026-12-04 14:06 UTC. Next: read docs/client/evidence/list-preload.md and claude/list-preload 95ae66867 against its base 1d02a7188; check by the brief.
Since (2026-12-04 14:08 UTC): read the evidence, the diff (1d02a7188..95ae66867) and the harness; list.test.mjs passes; codeOf's 37 files all in deploy/web-files.sh's set (ts/dist built by the image). Running: ingest/tools.sh into /home/user/ibuild and cargo (series-server, pack-series), nginx installed. Next: a probe on the harness's setup with nginx's access log on: what a cold viewer fetches (workers included) against codeOf; a one-series cold direct open with and without the two preloads; a list visit's bytes; mutants of list.test.mjs.
Since (2026-12-04 14:11 UTC): the cell's rows re-derived from the jsonl by an independent script: every slope, paired median and sign count of §4 reproduced, both files. list.test.mjs mutated: 9 dropped-file mutants killed; 3 survive (the fetch loop emptied; strip.js or painter.js added to VIEWER_CODE). Probe written (LIST-PRELOAD-REVIEW/probe.mjs here; copy it to lab/page-open/ of claude/list-preload to run): nginx access log per arm; A: list visit bytes, the click's requests, cold direct opens; B: one-series cold direct open, release index.html against the branch's. Running: ingest build, wasm client build (gate --quick stopped on the missing WASM client). Next: run probe A, then B (8 rounds, 4 and 100 Mbit/s, 40 and 160 ms), then gate --quick.
Since (2026-12-04 14:15 UTC): probe A ran (probe-A.txt, .json: nginx's access log, no link delay): a cold AV1-view page fetches exactly codeOf's 37 files, workers' imports included; after the warm list, the click's viewer took 0 /client/ files from the server; a list visit with nothing clicked: 421 441 B of /client/ bodies against the release's 3 588. Running: probe B (one-series cold direct open, PART=B ROWS_B=... in lab/page-open/ of the branch). Next: gate --quick, then the findings.
Since (2026-12-04 14:21 UTC): probe B ran (probe-B.txt, .jsonl, 8 rounds, 15 of 64 visits VOID): on a one-series host's cold direct open the branch's index.html (no static preloads) was later than the release's in every paired round (0 of 19 earlier to frame 0's last byte; paired medians 34-171 ms). Fewer than 8 paired rounds a cell, so a second batch runs (probe-B2.*). Next: B2, gate --quick, the findings (likely blocker B1: restore the preloads).
Since (2026-12-04 14:27 UTC): B2 ran (probe-B2.*). B and B2 pooled (9-14 paired rounds a cell): the branch's index.html costs the one-series cold open 1.04 rt at 4 Mbit/s (slope 7.93 -> 8.97 to frame 0's last byte; the metadata exactly 1 rt later, 2.01 -> 3.01) and 28-42 ms at 100 Mbit/s 40 ms (release earlier 14 of 14). Running: probe C (PART=C: no lab parameter, nothing warmed; the page's fill seen from navigation by a MutationObserver), rows to probe-C.*. Next: gate --quick, findings.
Since (2026-12-04 14:34 UTC): C ran (probe-C.*: no hook, nothing warmed, 18 of 80 VOID): the fill's end ties or leans to the branch (4 Mbit/s 40 ms: branch earlier 9 of 10 by 14 ms); the fill's end is not frame 0. Running: the same with the first picture seen too (#quality shown), 12 rounds, rows probe-D.*. Next: gate --quick, findings.

## Result

Verdict: **no blocker.** Scope of every check below: one 4-core cloud container, headless Chromium, the deploy's nginx template (TLS, HTTP/2), the harness's synthetic
study (24 frames of 512x512, `s1` HTJ2K exact and `s1-q8-g8` AV1 Q 8 G 8), `link_impair.py` without loss; no phone, no real study. Gate `--quick` green at `95ae66867`
(665 s; skipped as printed: the ingest-dependent steps, the decoders' rebuild and absence checks, native, Firefox).

**Confirmed.**
* **The rows** (*measured*, re-derived): an independent script over both `.jsonl` files gives every slope, paired median and sign count of §4 and of the mutant.
* **The file set against what the viewer really fetches** (*measured*, probe A, nginx's access log, so workers' imports included): a cold AV1-view page fetches exactly
  `codeOf`'s 37 `/client/` files, none outside it, none missing; an HTJ2K exact page 29 of them. After the warm list the clicked viewer took **0** `/client/` files from
  the server (4 JSON requests: two transport files, two metadata 304). §4's "25 files from the wire" checks out: 37 less the hook's 6 viewer modules, `pair.js` (the
  list's own import) and the 5 files only workers load, which the page's Resource Timing does not see.
* **The hook's warming** is in both arms and gives the release's first visit 6 of the 37 files: "a lower bound" holds (*derived*).
* **A list visit, nothing clicked** (*measured*): 421 441 B of `/client/` bodies (gzip) against the release list's 3 588; §4's 434 383 B is Resource Timing's
  `transferSize`, headers included. Both codecs listed; one codec fetches one decoder.
* **The removed preloads, one-series host, cold direct open** (§2 said *not measured*). Probe D, the product's condition (no lab parameter, nothing warmed; first picture
  seen by `#quality` appearing, fill end by the status line; 4 and 100 Mbit/s at 40 and 160 ms, 12 rounds Williams-ordered, 20 of 96 visits VOID, 5 to 9 paired a cell):
  **a tie** (medians within 18 ms, signs mixed; slopes 12.87 against 12.84 rt at 4 Mbit/s, 13.30 against 13.26 at 100). Theory's "no loss" holds; fewer than 8 paired
  rounds at 4 Mbit/s 40 ms (5), so that cell alone claims nothing.

**M1. The preloads' removal moves the lab's own one-series timings by a round trip (*measured*).** With a lab parameter, `head.js` asks the metadata only once
`levers.js` has loaded; the static preload had hidden that. Probe B and B2 (the hook's 14 modules warm, `head.js` cold, 9 to 14 paired rounds a cell): the metadata
lands exactly one round trip later (slope 2.01 to 3.01 rt at 4 Mbit/s, 2.04 to 2.97 at 100), frame 0 **1.04 rt later at 4 Mbit/s** (7.93 to 8.97 rt; 160-171 ms at
160 ms) and 28-42 ms later at 100 Mbit/s 40 ms (the release earlier in 14 of 14). D shows the product does not pay it, so it blocks nothing; but any lab timing of a
one-series open taken across this change reads that round trip as the change's. Fix: §2's "*Not measured*" replaced by D's tie and B's lab cost, and one line in
`lab/page-open/README.md` where it warns about harness conditions.

**Minors.**
* m1. `list.test.mjs` (mutated here): 9 mutants dropping a file are killed; 3 survive: the fetch loop emptied (only the harness's `MUTANT` shows the fetch), and
  `strip.js` or `painter.js` added to `VIEWER_CODE`: "nothing it does not serve" is checked, "nothing the viewer does not load" only for decoders. Fix: assert
  `codeOf` within the import graph, `head.js`'s links and the manifest.
* m2. Freshness (*theory*): the web image's files carry the image build's time (`web-files.sh`'s `cp -R` in a `RUN`; no `Cache-Control` on `/client/`), so they
  are fresh for a tenth of their age. A reader who stays on the list longer than that (an image an hour old: 6 minutes) revalidates each file at the click, a 304 a level
  of the graph: the round trips come back, only the bytes are saved. The verdict's scope should carry the harness's two-hour ageing as a condition, not only §3.

**Nits.** n1: a host whose transport file names `"wasm"` gets its three files from `head.js`'s preloads, not from the list; §1 could say so. n2: the second
visit's lean was not reopened here; nothing found adds to §4's "mechanism not shown".

**In plain words, for the owner.** The change makes the list page quietly download the viewer's program while you read the list, so that the first click opens faster.
I checked it three ways. The numbers in the write-up recompute exactly from its raw data. Watching the server's log, the list downloads exactly the 37 files a viewer
needs, no more and no less, and after the click the viewer asked the server for none of them. Reading the list without clicking costs about 0.42 MB. The change also
removed two hints from the viewer page that, opened from the list, fetched the wrong series' files. I timed whether removing them slows a server that shows only one
series and opens straight on the viewer: for a real first visit it does not (a tie). It does slow our own test setup by one round trip, because the test hooks delay
the page's first request, so future timings of that case must not be compared across this change without saying so. Two small gaps: the unit test would not notice an
unneeded file added to the download, and the speed-up needs the program files to be "fresh" in the browser, which on a newly built server lasts only minutes.
No owner decision is asked.
