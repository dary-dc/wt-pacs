# The viewer's code fetched while the list is read

**The question.** On a host of several series, `/` is the list and a click opens the viewer as a new document. On a
first visit the viewer's code is not in the HTTP cache: the page's blocking `head.js`, its modules, its workers and
the decoder's WASM are fetched after the click. If the list fetches them once its rows are drawn, what does the click
win on a first visit and on a second? And `index.html` preloads `/series/metadata` and `/wt/dev-transport.json`, which
under `?series=<id>` name the host's own series, not the one opened: two unused requests on every open from the list.
Proposed by the study of the open from the list (`claude/work-ledger:docs/queue/OPEN-FROM-LIST.md` §3, candidate W,
*theory*, 2026-12-04); built and timed here.

## 1. What is built (2026-12-04, `claude/list-preload`)

* **The list fetches the viewer's code** (`client/viewer/list.js` `codeOf`): once the rows are drawn, never before,
  each file with `fetch(url, { priority: "low" })`, its body read so that it lands in the HTTP cache. The files are
  everything the viewer's scripts load before a first picture (25 files: `head.js`, the modules, the view, downloader,
  decoder and paint workers, the TS client, the decoder manifest) and the decoders of the codecs the listed series
  name, as `head.js` preloads them for one series (AV1: six modules, dav1d's glue and WASM; HTJ2K: one module,
  OpenJPH's glue and WASM; the hasher's WASM where a series has digests). Left out: the strip (a lab setting) and the
  probe's reference (loaded on a request).
* **`list.test.mjs` keeps the list true**: every file reached from `head.js` and `viewer.js` by an import, a dynamic
  import or a worker or asset URL is in it; every preload of `index.html` is in it; and per codec it fetches no decoder
  file `head.js` would not preload, and misses none. Each claim killed by a mutant (a module, the dav1d WASM, the TS
  client removed; the hasher's WASM for every series).
* **The two static preloads are removed** from `index.html`. `head.js` fetches the page's own two files as its first
  act, as before.
* **Freshness** is today's: the code carries no `Cache-Control` and is heuristically fresh
  (`stale-client-code.md`); a stale file revalidates (a 304, one round trip, no body).

## 2. Theory (*derived* from the study's §2, before any run)

A first visit from the list today, in round trips R from the click: the page 0→1; `head.js` 1→2 (it blocks the
parser; the metadata and transport file are fetched only once it runs, 2→3); the modules preloaded beside it 1→2 and
their own imports (`clock.js`, `depth-cut.js`, the workers' modules) one level later; the decoder's WASM preloaded once
the metadata names the codec, 3→4 or later, beside the dial. With the code cached, `head.js` runs at 1, the metadata
lands at 2 and the dial starts there: **about one R saved on a first visit**, plus the decoder's bytes (dav1d 243 KB
gzipped: about 0.5 s at 4 Mbit/s, *derived*) off the path where the link is slow. **None on a second visit**: the code
is already cached by the first. Cost: about 0.4 MB gzipped per first visit to a list with both codecs, fetched whether
a row is clicked or not; on a second visit, a revalidation at most.

The static preloads: under `?series=` they fetch another series' files, beside the right ones, so removing them saves
bytes, not time. On a host of **one** series (no list) they named the right files and started them while `head.js`
downloaded; without them a cold direct open asks the metadata a round trip later (2→3), but the dial already waited
for the module graph's second level at about 3, so theory predicts **no loss** there. *Not measured* (this cell opens
from a list).

## 3. The cell, pre-registered 2026-12-04 11:33 UTC (`58ac7fd96`), before any timed run

`lab/page-open/list-warm.mjs` (this branch):

```bash
BUILD=<ingest/tools.sh build> PYTHON=<interpreter with ingest/requirements.txt> RELAY_CPU=3 RTTS=40,80,160 \
  RATES=100000,4000 DWELL=3000 ROWS=rows.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/page-open/list-warm.mjs 10
```

* **Arms.** *release*: `claude/release-2026-12-03` `1d02a7188`'s `list.js` and `index.html`; *warm*: this branch's.
  Every other file is the same copy, aged two hours (`README.md`: a file written seconds before revalidates). Each arm
  its own `server` block of the deploy's nginx template (TLS, HTTP/2, `no-cache` on HTML and JSON); one `series-server
  --root` behind both. Williams-ordered in each round.
* **Fixtures.** One synthetic 12-bit set, 24 frames of 512×512 (made by the script), through the product's ingest as
  its exact series `s1` (HTJ2K, with digests) and its AV1 view `s1-q8-g8` (Q 8, groups of 8): a list of one study row
  whose codecs are both. No real study, no DBT or ultrasound frame sizes.
* **The link.** Both planes through one `lab/scripts/link_impair.py` per visit at 40, 80 and 160 ms, queue 1 000
  packets, at **100 Mbit/s** and at **4 Mbit/s** (the slow link the brief asks for above all).
* **A visit.** A fresh Chromium profile (an empty HTTP cache), the certificate trusted. The list is opened; once its
  AV1 view's link is drawn the harness fetches the lab hook's 14 modules in both arms (the hook is the lab's, and
  six of them are the viewer's own: the release arm's first visit is that much warmer than a real one, so the
  measured saving is a lower bound); then a **3 s dwell** on the list; then the link, given the lab hook, is clicked:
  **first**. Back to the list, 1 s, the same click: **second**. The downloader's cache is off (`opts={"cache":false}`),
  so frame 0 comes from the wire.
* **Milestones**, ms from the viewer document's navigation start: frame 0's last byte at the page (`lastByte`) and
  frame 0 painted (`shown`). Beside them, not judged: the bytes of `/client/` the list had fetched by the click, and
  the count of `/client/` files the viewer page took from the wire.
* **The rule** (`lab/page-open/README.md`'s), per rate, visit and milestone: the warm list **saves round trips**
  when its slope over the three delays is lower by 0.5 or more; **a fixed time** when its paired difference has one
  sign in 80 % of at least 8 kept rounds at 40 ms; otherwise it **ties**. The same the other way is a cost, and a cost
  on the second visit blocks it.
* **Where the host saturates.** A visit whose relay could not keep time is `VOID` and dropped (`docs/rig-limits.md`
  §6); nothing is claimed for a delay with fewer than 8 paired rounds.
* **The mutant.** `MUTANT=1` serves the warm arm's list with no fetch (the static preloads still removed), 10 rounds at
  4 Mbit/s: it must tie the release on the first visit, or the saving is not the list's fetches.
* **What is not claimed**: a phone, a lossy link, a dwell shorter than the code's download, a cold direct open of a
  host of one series, the downloader's cache on, a CA-issued chain, a list of thousands.

## 4. Results

*Not yet run.*
