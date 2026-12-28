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
  (`stale-client-code.md`); a stale file revalidates (a 304, one round trip, no body). *Since 2026-12-27* the image's
  code is under its build key, `max-age` ten years, so it never revalidates; the list's prefetch names it under the same
  key (`stale-client-code.md` §2026-12-27).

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

**Run, 2026-12-04 11:34–11:58 UTC, `58ac7fd96`**, a 4-core cloud container, the relay on core 3, Chromium on 0–2,
nothing else running; 10 rounds as registered. 9 of 120 visits `VOID`, 0 failed. *Measured*, ms from the viewer
document's navigation start, medians:

| rate, visit | milestone | slope release | slope warm | release − warm, paired median at 40 / 80 / 160 ms | warm earlier |
| --- | --- | --- | --- | --- | --- |
| 100 Mbit/s, first | frame 0's last byte | 9.26 rt | 6.18 rt | 119 / 248 / 488 | 25 of 25 paired rounds |
| 100 Mbit/s, first | frame 0 painted | 9.04 rt | 6.19 rt | 135 / 243 / 495 | 25 of 25 |
| 4 Mbit/s, first | frame 0's last byte | 9.03 rt | 5.92 rt | 720 / 848 / 1 090 | 27 of 27 |
| 4 Mbit/s, first | frame 0 painted | 8.87 rt | 6.05 rt | 731 / 862 / 1 066 | 27 of 27 |
| 100 Mbit/s, second | frame 0's last byte | 6.27 rt | 6.31 rt | −9 / −22 / 1 | 8 of 25 |
| 100 Mbit/s, second | frame 0 painted | 6.32 rt | 6.16 rt | −8 / −30 / 2 | 9 of 25 |
| 4 Mbit/s, second | frame 0's last byte | 5.99 rt | 6.09 rt | −5 / −12 / −18 | 8 of 27 |
| 4 Mbit/s, second | frame 0 painted | 5.96 rt | 6.12 rt | −12 / 8 / −19 | 9 of 27 |

Paired rounds at 40, 80 and 160 ms: 8, 7 and 10 at 100 Mbit/s, 10, 8 and 9 at 4 Mbit/s; so at 100 Mbit/s and 80 ms the
rule claims nothing for that delay alone. By the click the warm list had fetched 434 383 B of `/client/` (the release's
list 20 098 B, the hook's six viewer modules); the viewer page then took 25 files of its code from the wire in the
release arm, none in the warm arm. With the warm list a first visit's frame 0 lands where a second visit's does (at
4 Mbit/s and 40 ms: 415 ms against the second visit's 389–398, the release's first visit 1 135; *measured*, medians).

**The mutant, 2026-12-04 11:59–12:13 UTC** (`MUTANT=1`, the list without its fetches, the static preloads still
removed; 4 Mbit/s, 10 rounds, 3 of 60 visits `VOID`, 10, 8 and 10 paired): it **ties** the release on the first
visit (slopes 9.04 against 9.07 to the last byte, 9.06 against 9.04 to the paint; warm earlier in 4 to 7 of 8–10
rounds) and on the second (5.93 against 5.97, 5.83 against 6.00). The saving is the list's fetches; removing the two
preloads alone moves nothing measured here.

Rows: [`list-warm-1204.jsonl`](../../../lab/page-open/rows/list-warm-1204.jsonl) and its summary
[`.txt`](../../../lab/page-open/rows/list-warm-1204.txt); the mutant's
[`list-warm-1204-mutant.jsonl`](../../../lab/page-open/rows/list-warm-1204-mutant.jsonl),
[`.txt`](../../../lab/page-open/rows/list-warm-1204-mutant.txt).

**Verdict, by the rule.** On a first visit the warm list **saves round trips**: about 3 to frame 0's last byte and 2.8
to its paint (threshold 0.5), at both rates, and a fixed time at 40 ms (one sign in 8 of 8 and 10 of 10 rounds): about
0.12 s at 100 Mbit/s and 0.72 s at 4 Mbit/s at a 40 ms round trip. Theory said one round trip plus the decoder's bytes
(§2); the measured three are the module graph's levels (`head.js`, `viewer.js`, its imports, the workers' scripts
and their imports), each a round trip after the one before on a cold cache, which the study counted as one. On a
second visit it **ties** by the rule (slopes within 0.16; the paired sign under 80 % at 40 ms: the release earlier in
6 of 8 and 7 of 10 rounds), **but it leans to the release** by 5 to 30 ms in most rounds at both rates, and the
mutant, which leans to neither, places that lean in the list's fetches; its mechanism is not shown here (the second
list re-reads its 37 files from the HTTP cache while the reader dwells for 1 s). **Scope**: headless Chromium in a
4-core cloud container; one synthetic study, 24 frames of 512×512, a list of one row with both codecs; the deploy's
nginx, TLS and HTTP/2, a certificate trusted by key; 100 and 4 Mbit/s with no loss at 40–160 ms; a 3 s dwell; the
downloader's cache off; the release arm warmed by the hook's six viewer modules (a lower bound on the saving). Not
measured: a phone (its CPU parses 0.4 MB of code it may not run), a lossy link, a dwell shorter than the download, a
cold direct open of a host of one series, a CA-issued chain, a list of thousands.

**Cost.** 434 KB on a list visit with an empty cache, whether a row is clicked or not (*measured*, one list of both
codecs; a list of one codec fetches one decoder); nothing more on a visit whose cache holds the code, but a
revalidation of each stale file.

**On a cellular link** (kept, the owner, 2026-12-15). The 434 383 B are 3.5 Mbit: about 35 ms of transfer at a
phone's ~100 Mbit/s median on cellular and about 0.19 s at its p10 of 18 Mbit/s, round trips aside
([`../../transport/transport-conclusions.md`](../../transport/transport-conclusions.md)), and 434 KB off a metered
plan on each list visit with an empty cache, a row clicked or not (*derived* from the measured bytes; nothing run on a
radio, T10 of the V0 inventory). The fetches are low priority, but on a loaded cellular link a round trip is
0.7–0.8 s median, so whether they delay the list's own requests is not measured.
