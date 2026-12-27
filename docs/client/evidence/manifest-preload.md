# The decoder manifest preloaded with the page

**The question.** Before the page dials, `viewer.js` describes the decoder (`startOf`), and that description awaits
the decoder manifest, `client/decode/wasm/build/manifest.sha256` (`wasm-glue.js` `manifest()`, one fetch a realm),
whose digests pin the decoder's glue and WASM. The fetch starts only when `viewer.js` runs. If the page preloads the
manifest from its HTML, does the dial, and frame 0 after it, come a round trip sooner? Left open by the dial before
the pair's measurement (`claude/work-ledger:docs/queue/DIAL-BEFORE-PAIR-MEASURE.md`, m1: "the manifest is fetched
with the pair once viewer.js runs […]; it still precedes the dial (~2 round trips on this host). A manifest preload
(theory) would save more"). Asked by the work ledger's queue of 2026-11-30, 2026-12-06.

## 1. Where the manifest sits today (*read from the code*, `claude/release-2026-12-07` `972b5fe3b`)

* `viewer.js` calls `built("dav1d")` and `built("openjph")` at its top, so the manifest is asked once the module graph
  has run, and `startOf` awaits it before `View.dial` (a dialling link) or `view.connect` (any other link).
* `index.html` preloads twelve of `viewer.js`'s modules, not `wasm-glue.js` nor `clock.js`, which `viewer.js` and
  `view.js` import: on an empty cache the graph runs a level after the preloaded modules land.
* The manifest carries no `Cache-Control` (the deploy's nginx sets `no-cache` on HTML and JSON only), so it is
  heuristically fresh like the code (`stale-client-code.md`; *since 2026-12-27* the image's code and manifest are under
  its build key, `max-age` ten years, §2026-12-27 there), and the list fetches it with the viewer's code once its
  rows are drawn (`list-preload.md`).

## 2. Theory (*derived*, before any run)

Round trips R from the viewer's HTML landing, on a direct open (a typed, bookmarked or shared link) with the code not
in the HTTP cache:

| | today | the manifest preloaded |
| --- | --- | --- |
| `head.js` and the twelve preloaded modules | 0→1 | 0→1 |
| the graph's next level (`wasm-glue.js`, `clock.js`), then `viewer.js` runs | 1→2 | 1→2 |
| the manifest | 2→3 | 0→1, beside the modules |
| a dialling link's dial leaves | 3 | 2 |
| any other link: the metadata and transport file (`head.js`'s, 1→2), then the dial | 3 | 2 |

So **one R saved to the dial, and to frame 0's last byte and paint**, on a direct open whose code is fetched or
revalidated (an empty cache, or files gone stale). **None** where the code is fresh in the cache (a second open soon
after, or any open from the list, which fetched the manifest while it was read). What it costs: nothing in bytes,
since every viewer page fetches the manifest anyway; one line of `index.html`. A `<link rel="preload" as="fetch">`
is used by `fetch()` only when its request's mode and credentials match, so it needs `crossorigin` (the mutant
below drops it).

Other shapes, not built: the digests baked into a generated module (no request, a build step added; `viewer.js` would
still run a level late, so no more R saved than the preload); the downloader started before the decoder is described
(the dial off the manifest's path altogether: a change of the downloader's `start`, structural, and on a direct open it
saves the same R as the preload, no more, since the dial still waits for `viewer.js`).

## 3. The cell, pre-registered 2026-12-06, before any timed run

`lab/page-open/manifest-preload.mjs` (this branch):

```bash
BUILD=<ingest/tools.sh build> PYTHON=<interpreter with ingest/requirements.txt> RELAY_CPU=3 RTTS=40,80,160 ROWS=rows.jsonl \
  NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/page-open/manifest-preload.mjs 12
```

* **Arms.** *today*: `index.html` as on `claude/release-2026-12-07`; *preload*: the same with
  a `<link rel="preload" as="fetch" crossorigin>` of the manifest (`client/decode/wasm/build/manifest.sha256`). Each arm its own copy
  of `client/`, aged two hours, its own `server` block of the deploy's nginx template (TLS, HTTP/2, `no-cache` on HTML
  and JSON); one `series-server --root` behind both. Williams-ordered in each round.
* **Fixtures.** `list-warm.mjs`'s: one synthetic 12-bit set, 24 frames of 512×512, through the product's ingest as its
  exact series `s1` (HTJ2K) and its AV1 view `s1-q8-g8` (Q 8, groups of 8). No real study, no DBT or ultrasound sizes.
* **The link.** Both planes through one `lab/scripts/link_impair.py` per visit at 40, 80 and 160 ms, 100 Mbit/s, queue
  1 000 packets.
* **A visit.** A fresh Chromium profile, the certificate trusted. A page of the host that loads no code (a 404) fetches
  the lab hook's 14 modules (as in `list-warm.mjs`; seven are the client's, `wasm-glue.js` among them, so the graph's
  second level is warm in both arms and the saving left to measure is the manifest's alone); then the AV1 view's
  **dialling link**, with the hook, is opened directly: **cold**. Then the same link again: **second** (the code now
  fresh in the cache). The downloader's cache is off, so frame 0 comes from the wire.
* **Milestones**, ms from the viewer document's navigation start: the dial's start (`connect`), frame 0's last byte at
  the page (`lastByte`), frame 0 painted (`shown`).
* **The rule** (`lab/page-open/README.md`'s), per visit and milestone: the preload **saves round trips** when its slope
  over the three delays is lower by 0.5 or more; **a fixed time** when its paired difference has one sign in 80 % of at
  least 8 kept rounds at 40 ms; otherwise it **ties**. The same the other way is a cost, and a cost on the second visit
  blocks it. Predicted: about 1 R saved on the cold visit; a tie on the second.
* **Where the host saturates.** A visit whose relay could not keep time is `VOID` and dropped (`docs/rig-limits.md`
  §6); nothing is claimed for a delay with fewer than 8 paired rounds.
* **The mutant.** `MUTANT=1` serves the preload arm's line without `crossorigin`, 8 rounds: the page's `fetch()` cannot
  use it, so it must tie today, or the saving is not the preload's.
* **What is not claimed**: a phone, a lossy or slow link, a link that is not a dialling link (theory says the same R,
  not timed), an open from the list (theory says a tie), a CA-issued chain, the downloader's cache on.

## 4. Results

**Run 1, 2026-12-06 14:27–14:33 UTC, `f02a92a84`**, a 4-core cloud container, the relay on core 3, Chromium on 0–2,
nothing else running; 12 rounds as registered. 6 of 72 visits `VOID`, 0 failed; 10, 9 and 11 rounds paired at 40, 80
and 160 ms. *Measured*, ms from the viewer document's navigation start:

| visit | milestone | slope today | slope preload | today − preload, paired median at 40 / 80 / 160 ms | preload earlier |
| --- | --- | --- | --- | --- | --- |
| cold | the dial's start | 2.98 rt | 2.02 rt | 55.5 / 94.8 / 174.1 | 30 of 30 paired rounds |
| cold | frame 0's last byte | 9.15 rt | 8.18 rt | 49.8 / 93.3 / 180.1 | 29 of 30 |
| cold | frame 0 painted | 9.22 rt | 8.10 rt | 47.8 / 89.4 / 173.6 | 27 of 30 |
| second | the dial's start | 1.01 rt | 1.02 rt | 4.5 / 6.8 / 1.5 | 24 of 30 |
| second | frame 0's last byte | 5.35 rt | 5.25 rt | 2.2 / 3.1 / 8.0 | 22 of 30 |
| second | frame 0 painted | 5.36 rt | 5.21 rt | 2.0 / 6.2 / 5.1 | 17 of 30 |

The page's resource timing lists the manifest once in both arms: the preloaded response was the one `fetch()` used.
Rows: [`manifest-preload-1206.jsonl`](../../../lab/page-open/rows/manifest-preload-1206.jsonl), summary
[`.txt`](../../../lab/page-open/rows/manifest-preload-1206.txt).

**The mutant, 2026-12-06 14:34–14:39 UTC** (`MUTANT=1`, the preload without `crossorigin`, 8 rounds; 0 of 48 `VOID`,
8 paired at each delay): it **did not tie**, as registered it must. Cold, it saved as much as the real preload (slopes
3.07 against 1.97 to the dial, 9.27 against 8.26 to the last byte, 9.13 against 8.37 to the paint; earlier in 23 of 24
rounds), while its page listed the manifest **twice**, the preload unused and `fetch()` asking again; the second visit
tied. So the mutant removed the preload's match, not its early start: *derived*, the unmatched preload's response still
lands in the HTTP cache, heuristically fresh (the copy is aged two hours), and the later `fetch()` reads it there
without a round trip. The control was ill-chosen; it shows that `crossorigin` saves a second request here, not a round
trip. Rows: [`-mutant.jsonl`](../../../lab/page-open/rows/manifest-preload-1206-mutant.jsonl),
[`.txt`](../../../lab/page-open/rows/manifest-preload-1206-mutant.txt).

**Run 2, registered here after the mutant and before it ran: an A/A.** `AA=1` serves both arms today's page (the
preload arm's copy gains an empty line), 8 rounds, the same cell otherwise. It must tie on every milestone by the rule;
if it does, the two `server` blocks favour neither arm and run 1's saving is the page's difference, the early request.

**Run 2, the A/A, 2026-12-06 14:41–14:46 UTC, `9e2489efa`** (8 rounds; 1 of 48 visits `VOID`, 8, 8 and 7 paired): it
**ties** on every milestone of both visits, slopes within 0.20 rt (cold: 2.92 against 3.01 to the dial, 9.18 against
9.31 to the last byte, 9.00 against 9.20 to the paint), the paired sign at 40 ms under 80 % (3 to 6 of 7–8). The two
`server` blocks favour neither arm. Rows: [`-aa.jsonl`](../../../lab/page-open/rows/manifest-preload-1206-aa.jsonl),
[`.txt`](../../../lab/page-open/rows/manifest-preload-1206-aa.txt).

**Verdict, by the rule.** On a cold direct open of a dialling link the preload **saves round trips**: 0.96 to the dial's
start, 0.98 to frame 0's last byte and 1.11 to its paint (threshold 0.5), and a fixed time at 40 ms (one sign in 10 of
10 rounds to the dial, 9 of 10 to the last byte; 7 of 10 to the paint, under 80 %). Theory said one round trip (§2). On
the second visit it **ties** (slopes within 0.15), so no cost; the dial's start leans 2–7 ms its way, which the A/A
shows too. The mutant's miss (above) places the saving in the request's early start, which an unmatched preload keeps
while the file is fresh; the A/A places it in the page. So the line is in `index.html`, adopted with no regression,
and `list.test.mjs` pins it with its `crossorigin` (killed by dropping the attribute). **Scope**: headless Chromium in a
4-core cloud container; one synthetic study, 24 frames of 512×512 at Q 8 in groups of 8; the deploy's nginx, TLS and
HTTP/2, a certificate trusted by key; 100 Mbit/s with no loss at 40–160 ms; a dialling link opened directly, the lab
hook's 14 modules warm (seven of them the client's), the code aged two hours; the downloader's cache off. Not measured:
a phone, a lossy or slow link, a link that is not a dialling link (theory: the same round trip), an open from the list
(theory: a tie, the list having fetched the manifest), code fetched for the first time with no hook warm (theory: the
same round trip, the graph's levels before it unchanged), a CA-issued chain.
