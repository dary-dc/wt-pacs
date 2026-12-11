state: done
started: 2026-12-11 14:55 UTC
heartbeat: 2026-12-11 14:58 UTC
by: kmxXdgEz
outputs: this file; docs/queue/TERMS-DK-REVIEW/ (recount.sh, a search of my own, and recount-out.txt, its output on claude/release-v0 54d92c0b6); nothing on claude/terms-dk changed; no fix row appended (no blocker)
## Resume
2026-12-11 14:58 UTC: done. No blocker; three majors, four minors, two nits, for the coordinator and the owner's pick.
2026-12-11 14:55 UTC: claimed. Read claude/terms-dk a34933db7 (docs/design/terms-dk.md, docs/lines/client.md) without TERMS-DK's commands; recounted on 54d92c0b6.

## What was checked, and how

A session that wrote none of TERMS-DK. The page `docs/design/terms-dk.md` at `a34933db7` against `claude/release-v0` at
`54d92c0b6`, its fixture. Every count *measured* with `git grep -I -o` by `TERMS-DK-REVIEW/recount.sh` (product code =
client server common carrier ingest scripts, no Markdown, no built WASM glue, as the page defines it); each proposed name
read against `docs/glossary.md` and the standards the code touches. Limits: regex counts, a reading of the lines only where
a finding cites them; one tree; nothing run but `git grep`.

**Reproduced (measured, equal to the page):** C1 43 in 22 and *on demand* 45 in 13; C2 22 in 5; C4 32 in 6; C5 17 in 6;
C6 54 in 13; QUIC flow-control windows 71 in 10; C7 584 in 40; C8 6 in 5; the page's fill regex 1 123 in 70 ("about 1 120").
`chosen()` reads an unknown stored name as unchosen (`client/view/presets.js:26-33`), as the page says.

## Findings

* **M1, the status line's readers are missed.** C4's rename of *fill N ms* to *held in N ms* lists only `check.mjs`; 12 files
  parse `/fill \d+ ms/` off the status line (measured, recount-out.txt): `client/viewer/` check, demo-check, finger-check,
  level-check, series-check; `lab/net-client/exact.mjs` (the lab host's client), `lab/proposals/link_cells.mjs`,
  `r5_cells.mjs`, `lab/resolution-preview/time.mjs`, `lab/viewer/` frame-copy, memory-churn, navigation-memory. A rename
  by the page's touch list leaves them waiting on a line that never comes (finger, level and series checks wait 60 s, then
  fail; the lab's runs stall). The status line is a contract with the lab, and §For the owner's cost ("the reader shim is two
  tokens a reader") leaves it out. Also unlisted for C4: the glossary's *status line* entry (line 90, "the fill's time").
* **M2, *keep-ahead* "dropped from the glossary" drops the only definitions of *keep part* and *decode part*.** Both are
  defined inside the `keep-ahead` entry (glossary line 100; line 98 points to "the **keep part** below"); the page's own C4
  name `decodePart` relies on it. The entry wants renaming to *keep part* (with *decode part*), not dropping.
* **M3, `kept-ahead` brings back the name C2 retires, for one of two presets it fits.** C2 drops *keep-ahead* as "a second
  name for one concept"; C1 then names the read-ahead preset `kept-ahead`, while *whole series* keeps ahead too (`keepMs:
  Infinity`; the glossary: keep-ahead is "the **read-ahead** and **whole series** presets' keep part"). One concept, one
  name (CLAUDE.md §Names) is met by neither: the id does not tell the two K presets apart. A name for what sets it apart
  (ten seconds of the link) does; the page's own alternative *ten seconds ahead* is one.
* **m1, bare `window` is not "mostly the browser global"** (the page's §Fixture and limits): 333 occurrences in 58 product
  files, of which `window.` 22 in 10 (measured). The rest name the concepts the page sorts: DICOM's VOI as a property of the
  view's API and metadata (`controller.js:176-184,220,427`, `meta.window`, the *shown* event's `window: d.voi`); the memory
  window (`?metrics=1`'s line *window: N ahead, N behind*, `controller.js:275`, parsed by `check.mjs:553`; the test file
  `client/view/window.test.mjs`); the native OS window; quinn's congestion window (`loss_bound.rs`, `restart.rs`: a QUIC
  standard's word, RFC 9002's, missing from the "not ours" row beside the flow-control windows). The proposal stands; the
  counts and the limit do not.
* **m2, the visit report saves the preset's id.** `visit-report.js:63` writes `series.preset: page.preset` (test:
  `preset: "window"`), so C1's rename changes a saved value; no saved row holds one yet (measured: none under
  `lab/visit-report/rows/`), so renaming before reports are collected costs nothing; after, readers take both.
* **m3, the fill family's regex undercounts C3** (1 123 of the 1 339 `[Ff]ill` occurrences): `onFill` 44, `fillN` 16,
  `stalledFill` 12, `fill_advice`, `claim_fill`, `abandon_fill` and others fall outside it, besides `.fill(` (36) and
  canvas `fillStyle`/`fillRect`. C3 is kept, so no decision moves.
* **m4, a third client sense of *fill* is not inventoried**: *the fill* as the preset's decode part loading, in
  `controller.js:230,305`, eleven test names of `controller.test.mjs`, `demo-check.mjs`'s `filling` (any preset but on
  demand) and the status line's *filling*. C4's rename leaves these behind unless listed. Also `lab/client-telemetry`'s
  saved `report_mode: "fill" | "ondemand"` (the old fill mode) is not named.
* **n1**: *fill mode* "17 lines of `docs/`": 13 by `fill mode|fill-mode|fillMode`, case-insensitive (measured); the regex is
  not given, so neither is checked.
* **n2**: `held` (C4's `heldMs`) also names, in `client/contract/dispatch-rig.ts` and `fake-decoder.js`, frames a decoder or
  a test holds back; test code only, no clash in the product.

**Names against the glossary and the standards** (derived): `nearby`, `heldMs`, `decodePart`, `wireMs`, *keep part*,
`levelMode` collide with no glossary entry and no DICOM, AV1, JPEG 2000, QUIC or WebTransport term found; *window/level* is
DICOM's own pair, so `levelMode` for the finger's window/level gesture drops half the standard's name (a nit for the owner).
`kept-ahead`: M3. *preset* itself also names the AV1 encoder's speed preset in `ingest/` and `lab/av1/` (SVT-AV1's
`--preset`); the glossary's full term *data usage preset* keeps them apart.

## Result

TERMS-DK-REVIEW, done, no blocker. Fixture: `claude/release-v0` `54d92c0b6`, one tree, regex counts (measured), no run.
The page's counts reproduce exactly. Three majors: twelve scripts read the status line's *fill N ms* and only one is listed
(M1); dropping *keep-ahead* from the glossary would drop the definitions of *keep part* and *decode part* (M2); `kept-ahead`
revives the retired name and fits both K presets (M3). Minors: bare `window` is mostly not the browser global (311 of
333), the visit report saves the preset id, the fill regex undercounts C3, a third client sense of *fill* and
`report_mode` unlisted. No fix row (no blocker); the majors are for whichever row does a rename, or a fix if the
coordinator asks one.

For the owner, in plain words: the page sorts the old words correctly and its direction holds: client code uses *fill* for
both the server's push and the time until a preset's frames are ready, and *window* for four things, and renaming the
preset ids and the measure removes most of the confusion. Three things it misses would bite whoever does the rename: the
words *fill N ms* on the status line are read by twelve test and lab scripts, not one, so changing that text breaks them
unless they learn both; the glossary entry it would delete is where *keep part* is defined, so it should be renamed, not
removed; and *kept ahead* is a poor name for the read-ahead preset because the whole-series preset keeps ahead too: a name
that says "ten seconds ahead" tells them apart.
