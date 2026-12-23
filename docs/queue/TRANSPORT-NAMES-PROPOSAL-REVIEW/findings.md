# TRANSPORT-NAMES-PROPOSAL-REVIEW: findings

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`) of PR 688, `claude/transport-names-proposal` at `4aee96371`
(base `claude/release-v0` `524e57ed0`), reviewed 2026-12-23. The work is a page, nothing built; this review **read** it,
re-read every cited file:line at `524e57ed0` and recounted by `git grep`. Nothing was measured.

## What was checked

* **Diff:** three files: the page `docs/client/evidence/transport-and-decode-names.md` (new), one *Open* entry in
  `docs/client/design.md`, two lines of `docs/lines/client.md`. No code, no lab script, no other doc: inside the brief.
* **Item 1 (transport file's URL and contents):** `head.js:9-10,30`, `pair.js:17,50`, `viewer.js:76,278,310-316,323,333,339,363`,
  `consumer.js:16`, `list.js:106` all read as the page says. The five page spellings plus `list.js` are right; the census'
  "four" and its "4 → 1" are correctly refuted (`head.js` is a classic script, `index.html:26`). No lab file reads
  `viewerSeries` (grep empty). The ~14-line count is plausible: `pair.test.mjs:15,82` are the two test lines.
* **Item 2 (module key):** `consumer.js:15`, `downloader.js:834`, `viewer.js:293,362`, `boot.mjs:19,25,27,34` as cited.
* **Item 3 (`levels`):** `viewer.js:285-288,298`, `downloader.js:265-278,333,768`, `decoder.js:22`, `htj2k.js:40` as cited;
  `level.test.mjs:13` is the only direct `htj2k.init` with `levels`; no test asserts the decoder's `init` message shape.
  The `?opts` behaviour change (a replaced `decoder` keeps `levels`) is right (`viewer.js:286`).
* **Item 4 (`decode`):** `presets.js:8-11`, `controller.js:35,69,104,149,157-158,300,316`, `consumer.js:33`,
  `downloader.js:306,403,802,813` as cited; `decodeFirst` is a different number (D cut to the memory window and whole
  groups), and `held` is taken: both refusals hold. `heldFrames` appears nowhere today.
* **Deployment:** no option touches the transport file's name, path or keys (`wt_url`, `ws_url`, `cert_sha256`,
  `client`); item 2 is a documented start key (`PRODUCT_KEYS`), as the page says.
* **Links:** `scripts/check_links.py` on the branch: 3 unresolved, the same three as at the base, none new.
* **Gate:** `scripts/gate.sh --quick --no-browser` stops at prerequisites in this container (the WASM client is not
  built: `client/transport/wasm/pkg/transport_wasm_bg.wasm` missing), as the proposer's did; no CI runs on the PR's commit
  (CI's gate runs on `claude/release-*` pushes). The change is documentation only. Log: `gate.log` beside this file.
* **Simpler form:** looked for; none. The smallest set (items 1 and 3) is the minimum that removes the overwrite and the
  double route.

## Blockers

None.

## Minor (none changes the recommendation)

* **m1. Item 2's cost is undercounted.** `client/transport/downloader.test.mjs` carries the module key on 19 lines
  (`:63,91,118,147,184,217,291,326,337,475,521,592,780,816,973,1078,1529,1775,1809`), not 14, and
  `lab/page-open/run.mjs:82` sets it through `?opts` (`transport: "/client/transport/wasm/session-adapter.js"`): a ninth lab
  file the page does not list. Item 2 is the one left, so the correction only strengthens leaving it.
* **m2. Item 4 (a) misses a third name for D.** The glossary's *keep-ahead* row calls the same frames the **decode part**,
  and `downloader.js:72,350,365,380` and `downloader.test.mjs:1339` use it. If (a) is built, one concept, one name
  (CLAUDE.md §Names) wants *decode part* reconciled with `heldFrames` in the glossary in the same change, or the page to
  say why they differ.
* **m3. The census' other candidate name is not weighed.** Census C8 suggests `sessionModule` for the module key (the
  module exports `TransportSession`); the page weighs only `clientModule`. Same cost either way; it does not change "leave".

## Nits

* **n1.** The line doc's edit also drops "(minor)" from an unrelated telemetry-check line (`docs/lines/client.md`), apparently
  to stay at its size; harmless, but outside the row.

ready to merge: claude/transport-names-proposal, 4aee96371
