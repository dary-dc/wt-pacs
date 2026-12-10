state: done
started: 2026-12-10 15:06 UTC
heartbeat: 2026-12-10 15:05 UTC
by: c9VA8cCv
outputs: this status file (findings); docs/lines/codecs.md (the seam's line, reviewed); nothing built or moved; no PR
## Resume
2026-12-10 15:05 UTC: done. Nothing to resume.
2026-12-10 15:06 UTC: claimed (docs/queue-2026-12-09.md: H3-HOST-BUILD running, HOST-OUTAGE blocked, nothing else due; docs/queue-client-2026-12-09.md: US-PATHS-SEAM done 14:53 by pNDm84KU, this review the first due row).
## Result

**What was read (blind: I wrote none of US-PATHS-SEAM).** `claude/release-v0` `71a3c6d7e` and `claude/us-element-play` `0110af423`,
both extracted to scratch; the merge base `4c07d34da` (element 37 commits ahead, release 100). The view's modules found by my own walk
from `client/viewer/index.html` (static `import`, `import()`, `new Worker(new URL(...))`, `new URL(...)` fetches), then the
branches the walk cannot follow by string (`decoder.js`'s codec choice, `av1.js`'s importer, `cfg.transport`, `head.js`'s
`CLIENTS`); sizes by `wc -l`; the element's own additions by `git diff 4c07d34da..0110af423`, not tip against tip. Fixtures:
none; nothing run, nothing timed. Labels: **read** unless marked.

**Sizes (read): right.** Page 716, paint 422, transport 1 314, carriers' TS 707, decode group 266, AV1 498, element 415, server 8 856
on the release, ingest 372 / 396 (element +33, −9), `view.js`, `view-worker.js`, `controller.js` as stated, dav1d.wasm 623 146 B and
openjph.wasm 259 546 B: all reproduced. The element's ≈ 80 inline lines hold (`view.js` +24, `view-worker.js` +23, `viewer.js` +30,
`controller.js` +5 against the merge base). The fact first (the element takes our WebTransport bytes with `decode: false`, no MP4 at
ingest or deploy, nginx serving no media) holds.

**No blocker.** Three findings the owner's decision should carry, then four small ones.

* **M1, the interface leaves out the opening.** The page ↔ path list starts at `open(meta, start)`, but the worker path dials
  *before* the metadata (`View.boot`, static `View.dial`, `viewer.js` 270: the overlap the client queue's heading makes binding), and
  `connect`/`connectExact` are the page's calls too. A seam built as listed would put every dial after the metadata. On the element
  branch the element already forgoes it: `viewer.js` skips `dialOf` under `?play=element`, because `unplayable(meta)` needs the
  metadata to judge. So the seam needs a path-independent dial (bytes started before the path is chosen), or a path chosen from the
  link, before the metadata (**derived**). Also outside the list, lab only: `tick`, `ledger`, `check` (the D2 probe's door).
* **M2, a fourth carrier.** `head.js`'s `CLIENTS` maps `ts`, `ws` and `wasm`; `wasm` is the product's (a deployment's `CLIENT`,
  `docs/CLIENTS.md` §Choosing the client): `client/transport/wasm/session-adapter.js` 16 lines and 863 lines of Rust over
  `web_sys::WebTransport`, shared and path-unaware. Missing from the table and from "three carriers"; it strengthens, not weakens, the
  claim that the carrier is already a plug-in.
* **M3, `sequenceHeader` is the element's alone, and a lab tool writes it.** The table says the ingest puts the sequence header in the
  metadata, "read by both". At `0110af423` `ingest.py` defines `sequence_obu` but never writes the field; `lab/av1/tools/ingest_coded.py`
  line 64 does (`sequenceHeader=ingest.sequence_obu(unit).hex()`). Only `element.js` reads `meta.sequenceHeader` (`unplayable`,
  `headerOf`); the worker path parses the header from the payload (`av1-payload.js`). So the element path owns that field, and a product
  element path needs the product ingest to write it.
* m1: `client/decode/depth-cut.js` (6, shared: `pair.js`, `controller.js`) is missing from the table.
* m2: the server is 8 742 lines on the element branch, not "same" (the branch is behind; it changes nothing in `server/src`).
* m3: `head.js` +1 on the element branch (the `paths` lab lever) and `av1-webcodecs.js`'s +3 is `acceleration`, a protocol-C lever,
  as stated.
* m4: shipping cost (1) "leave the three files out": `element.js` and `element-page.js` are named in `deploy/web-files.sh`, but
  `fmp4.js` ships through its `decode/*.js` glob, so one more line is needed there.

**Limits.** A reading of two commits, as the row was; my walk is by text patterns, completed by hand where a path is computed, so a
module loaded by a name built at run time elsewhere could still be missed; `lab/` modules reached only under lab levers were not sized.

**For the owner, in plain words**: the inventory is right where it counts: the numbers add up, and the picture (two players sharing the
server, the connection, the buttons and the exact frame, the element living inside our player's code today) is true. Three things it
should also say. First, our page starts connecting before it even knows the series' details, which saves a round trip on every opening;
the "what a player is asked" list starts after those details arrive, and the element branch already gives the head start up, so any
cut between the two players has to keep that early connection outside either player. Second, there is a fourth way to carry the bytes
(a Rust-built client) that the inventory forgot; it changes nothing except to show the connection is already swappable. Third, the
one piece of series data only the element needs is today written by a lab tool, not by the product's importer. Nothing to decide here.
