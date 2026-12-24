# SIMPLIFY-SEARCH-12-24-FIX-REVIEW: findings

*2026-12-24, a blind review (this session wrote none of the page, its fix or its first review).* Reviewed:
`docs/proposals/next-simplifications.md` and `docs/lines/release.md` on `claude/simplify-search-1224` `90f00f177` (page
`413fb5533`, draft PR 794 into `claude/release-gather-5`), against the first review's
`docs/queue/SIMPLIFY-SEARCH-12-24-REVIEW/findings.md` and the code at `a4172890d` (still `claude/release-gather-5`'s tip).
**Read** = taken from the tree with `git show`/`git grep`; **derived** = worked out from the read. Nothing was run but
`scripts/check_links.py` and the gate's line-doc size step on the branch merged onto `claude/release-gather-5`
(`834bb82e9`, scratch). Fixtures and limits: one commit, docs only, no build, no browser, no measurement; a design is
judged on whether its build would hold.

## Verdict

B1 and m1–m6 are closed; no blocker. Form (a) holds, and every citation the fix added says what the page says. Three
readers of item 3 are still missing from the page (n1–n3); none of them rules (a) out, and each is a change of a few lines
in the build. By this file's rule, a page's missing readers are minors, not a fix row of their own: they are carried into
item 3's build row, appended with its review (ONE-SERVER-PAIR). Not merged (the row's line).

## Closed (read)

* **B1.** Item 3 is one whole form, (a) no pair route; (b) is named and left undesigned, as only needed if (a) fails. Each
  reader B1 listed is named with its change: `check_equivalence.sh` (lines 5, 60, 62, 78, 85-86, 97-99, 105, 108-111, 172,
  each read), `server_start_test.sh` (kept, with the single-series branch), `deploy/README.md:284,383-391,403,416,421-422,625-626`,
  `BY-HAND.md:63,67`, `NEW-MACHINE.md:272`, `compose_test.py` (42 lines; `--profile pair` at line 12;
  `test_exact_publishes_its_tcp` at 34), `runner_test.py:380,393,396-421,429-436`. Added and read: `compose.host.yml:2,14-19`,
  `entrypoint.sh:2,4,8-14`, the template's `2,89-97` and `98-106`, `lab/host/deploy.sh:2-4,7,14-19,37-42`,
  `ARCHITECTURE.md:55,403`, `lab-host.md:173,199,201,318`, `ceiling.sh:3,7`, `h3.py:199`, `README.md:569`, `viewer.js:368`.
  The single-series branch (`server-start.sh:29-35`) is out of item 3 and is its own table row. The ruling-out test is
  answered: the lab host's `.env` sets `EVERY_SERIES=1` (`lab-host.md:318`) and the template's regex locations answer every
  id written by `series-root.sh`. `--remove-orphans` (derived): with `exact` gone from the file, an earlier pair's
  container is an orphan of project `wt-pacs`, which `up --remove-orphans` removes. The line count, recomputed from the ranges read: product 51 (compose
  25+2+1+1, compose.host 6, entrypoint 7, template 9), lab 38 (deploy.sh 4+5, runner_test 26 and its blanks, one case), with
  the page's checks 26 and docs 12, 127 against the page's "about 125" (derived).
* **m1.** The table says D1 is already fixed (`compose.yml:51` `command: ["--websocket"]`). Read.
* **m2.** `boot` rides the first frame only (`downloader.js:225-226`); about 21 stamp sites, corrected in place. Read.
* **m3.** Item 1 names `controller.js:530-538`, `view-worker.js:134`, `levers.js:57`, `downloader-cost/page.js:88`, and the
  existing `telemetry` call as the door until D2. Read.
* **m4.** The mapping is one word per outcome (`lib.rs:153-170`: a first refusal to `refused/`, a second or a conflict to
  `quarantine/`); the module's crate is `common/from-disk` (its only dependency is `libc`; the receiver already depends on
  it); `write_verdict` goes to a test helper. The two `write_durably` (`handoff.rs:136`, `disk.rs:37`) made one is an
  addition past m4, derived from the crate choice, not a change of scope.
* **m5.** The new test is said to guard the behaviour only; the helper carries the dual-stack flag
  (`server/src/transport/server.rs:284-310`; the page cites it as `server.rs`, as it does elsewhere). Read.
* **m6.** The non-existent overlay path is gone: `check_links.py` gives 3 unresolved on the merged tree, the parent's 3.
* **Nothing else changed:** the diff `f065a7d01..90f00f177` touches the page's table, items 1, 3, 4, 5 and §6, and one line
  of `docs/lines/release.md`. `release.md` is 12 285 bytes on the merged tree; every line doc within 12 288.

## Minors (carried into ONE-SERVER-PAIR)

* **n1. R5's nginx arm reads the template's exact locations.** `lab/proposals/r5_cells.mjs:69-74` (run by
  `lab/proposals/r5.sh:16`, `--static nginx`) renders the product template with `${EXACT_SERIES}` set to the exact id and
  `/srv/wt-pacs/exact-wt/` mapped to its own `exact-wt` directory, two servers on 4433 and 4434 (lines 53-57). With lines
  89-97 gone, `/series/<exact id>/metadata` and `/wt/<exact id>/dev-transport.json` fall to the regex locations, which look
  in `${T}/wt/<exact id>/`, which R5 never writes: its nginx arm would load the view and 404 its exact frames, B1's failure
  in a lab instrument (derived, not run). It does not rule (a) out: R5 needs two servers, not two nginx routes, and writing
  the exact's `metadata.json` and `dev-transport.json` into `${T}/wt/<exact id>/` keeps its arm whole (derived). The page's
  "None does" holds only once this reader is changed; R5's result is in (`docs/client/evidence/dav1d-fetched-on-need.md`),
  so its rerun is what is at stake.
* **n2. Template renderers left with a dead substitution.** `lab/page-open/run.mjs:253`, `list-click.mjs:112`,
  `list-warm.mjs:118`, `manifest-preload.mjs:111` and `lab/visit-report/check.mjs:65` substitute `${EXACT_SERIES}`; with the
  variable gone from the template these replacements do nothing and go (read; they do not break).
* **n3. Words the page's list misses:** `docs/defaults.md:88` (the `EXACT_*` row), `docs/surface-census/server.md:74`,
  `docs/paths-inventory.md:68` (D8, "`pair`: lab"), `docs/design/deploy-from-zero.md:279` (it asks this very question: "move
  to the lab's compose file?") and `deploy-from-zero/inventory.md:63,198-206`, and `lab/net-client/exact.mjs:1-2` ("the
  `pair` profile"). The many `lab/*/run.mjs` that pass dev-server's `--exact-*` are the local two-server route the page
  keeps; they need nothing.

The simpler form was looked for: (a) is already the form with nothing added; the one simpler still, also dropping the
single-series branch, is rightly a question of its own.

## For the owner, in plain words

The rewrite of the fifth idea, keeping one server for the lossless pair, is now a whole design, and I checked every file
and line it points to against the code: they all say what it claims, and the six small corrections from the first review
are made. I found three more places that use the second server's routes and are not on its list. One matters: an older
lab test that compares the two web servers would lose its lossless frames unless it puts two files where the one server
keeps them. The other two are leftover text and doc lines. None of them changes the design, so I queued the build itself,
with these three added to its list, and a blind review after it. Nothing needs your decision here.
