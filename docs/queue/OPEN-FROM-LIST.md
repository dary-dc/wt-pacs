state: done
started: 2026-12-04 01:06 UTC
heartbeat: 2026-12-04 01:11 UTC
by: p4SDt9vr
outputs: docs/queue/OPEN-FROM-LIST.md (this file), at claude/work-ledger; docs/lines/client.md entry. Theory and a protocol, nothing built, no branch, no PR.
## Resume
Done. Nothing owed by this row; the cell below is owed to a row that builds R3, and the boot-CPU cell to a phone round.

## Result

**The question** (the owner's): the list already knows every series, so should a click need no metadata round trip, only the dial
with its first ask? Read at `claude/release-2026-12-03` `328ddf081`. Labels: *measured* (a run cited), *derived* (arithmetic on
measured parts), *theory* (no run), *source* (quoted). R is the link's round trip. Fixtures: none run; the sizes below are the tree's
own files (gzip -6) and a synthetic metadata file built as `ingest/coded-frames/ingest.py` `metadata()` writes one (random digests).

### 1. What the click does today (read from the code)

* `list.js` fetches `/series/index.json`, then **every** id's `/series/<id>/metadata` (`Promise.all`), to group views under their
  exact series (`exactOf` runs `checkPair` on both files). It fetches no transport file and no viewer code.
* A link is a new document, `/?series=<id>`. `index.html` and the JSON files are sent `Cache-Control: no-cache`
  (`deploy/nginx/wt-pacs.conf.template`, the `$revalidate` map), so the page and both JSON files are asked on every open
  (a 304 at best: one round trip each). Modules, workers and WASM carry no `Cache-Control` and are heuristically fresh
  (`docs/client/evidence/stale-client-code.md`).
* `head.js` (a blocking classic script) starts `/series/<id>/metadata` and `/wt/<id>/dev-transport.json` side by side. `viewer.js`
  then **awaits the metadata** (`served = await globalThis.viewerMetadata`), awaits the transport file (`lab`), and only then
  calls `view.connect` with the first want (`wantFrom(0, n, fillMode, memoryWindow(meta), meta.lossy?.g)`), the digests and
  the cache identity. The exact series' metadata and transport (`pairing`) are fetched beside the dial and hold only the paint.
* **Found, not on the path:** `index.html` preloads `/series/metadata` and `/wt/dev-transport.json` statically. Under `?series=<id>`
  those name the host's `SERIES` (`deploy/README.md` §Several series: "`SERIES` still names the series of `/series/metadata` and
  `/wt/dev-transport.json`, which the page preloads"), not `<id>`: two requests for another series' files on every open from the
  list, each unused. They run beside the right ones, so they cost bytes (about 1–11 KB), not a round trip.

### 2. The two time lines to the first byte of frame 0 (derived)

Parts: the dial **2.1–2.5 R** in a browser with early SETTINGS and the first byte **one R** after it with the opening ask in the
session URL (*measured*, `docs/ARCHITECTURE.md` §The session open; `lab/page-open/README.md` §The push in a browser); a request on
an open HTTP/2 connection one R; the list's TLS connection still open at the click (same origin, HTTP/2 in the deploy's TLS
listener, `deploy/nginx/entrypoint.sh`). After the first byte come the frame's bytes, its decode and the paint: the same in every
option, so left out.

| step (R from the click) | first visit (HTTP cache empty) | second visit (modules fresh) |
| --- | --- | --- |
| page `/?series=id` (no-cache) | 0 → 1 | 0 → 1 |
| `head.js` | 1 → 2 (fetched; it blocks the parser) | 1 (cached) |
| metadata ‖ transport file (no-cache) | 2 → 3 | 1 → 2 |
| modules, worker scripts (preloaded beside) | 1 → 2–3 | cached |
| decoder WASM (preloaded by `head.js` once the metadata names the codec; dav1d 238 808 B gz, openjph 77 846) | 3 → ~4–5, beside the dial | cached |
| dial | 3 → 5.1–5.5 | 2 → 4.1–4.5 |
| first byte of frame 0 | **6.1–6.5** | **5.1–5.5** |

The second-visit line agrees with the warm open *measured* before (5.9–6.0 R to the first exact frame, frame bytes included:
`docs/adr/viewer-metadata.md` §5). At R = 40 ms the second visit is 204–220 ms to the first byte (*derived*).

**What the code's own load hides.** The metadata and the transport file are fetched side by side and the dial waits for both: removing
one saves nothing (*derived*). That is why the lab's pinned transport (`?wt=`) alone would not move this page. The pair's fetch
already rides beside the dial (1 R against 2.1–2.5) and is not on the path.

### 3. The candidates, by arithmetic

| candidate | R saved from the click (derived) | bytes, memory, connections never used | what goes stale, and how it is found |
| --- | --- | --- | --- |
| **H** metadata and transport handed over from the list (sessionStorage or history state) | 1, both visits, **only if both files are handed over**; the list today fetches no transport file (N more requests) | none new for the metadata | the list's copy, as old as the list on screen; a re-ingested series is caught by the frame digests, a corrected window or rescale is not caught at all. No help to a direct link |
| **S** `stale-while-revalidate` on the JSON in place of `no-cache` | 1 on a second open of the same series, and on the first only where the list fetched both files | none | one open late for a correction; Chrome 75, Firefox 68, Safari 14 (*source*: MDN browser-compat-data `http/headers/Cache-Control.json`, read 2026-12-04) |
| **R3** dial before the metadata: the link carries what the dial needs (frame count, codec, group length, matrix, bits: under 60 B) and the page dials its own host (no transport file); the metadata is fetched beside the dial | **1, both visits, and on a direct link whose producer writes the fields** (as `?codec=` already, `docs/adr/viewer-metadata.md` §3); the metadata lands at 2 R, before the first byte at 4.1–4.5 | none | the link's fields against the metadata when it lands, before frame 0 is shown: a mismatch refuses with the reason. Digests and display values still come from the file, fresh |
| **W** the viewer's code fetched while the list is on screen (low-priority `fetch()` of the preloaded modules, worker scripts and the decoders the list's codecs name) | 1 on a **first** visit only (the `head.js` round and the WASM bytes); 0 on a second | about 72 KB gz of the preloaded scripts plus 239 KB (dav1d) and/or 78 KB (openjph) per list visit with an empty cache, used or not | none: the code is heuristically fresh as today (the stale-code rule stands) |
| **P** prerender by Speculation Rules at hover (desktop) or press | up to 2 (page + JSON + scripts) when the lead is long enough; never the dial: "the WebTransport session and the worker's first message both land ~20 ms after activation, never before" (*measured*, `docs/rig-limits.md` §8, Chromium 141) | up to 2 prerendered viewers at once in Chrome (*source*, below); their workers and preloads | as today, at prerender time; the visit report and the first-picture stamp must count from activation |
| **O** list and viewer one page, workers and decoders up before the click | 2 on a second visit (page and JSON) plus the boot's CPU (*not measured* on a phone) | the view and decoder workers and a decoder instance alive while the list is read; their teardown on the way back is new code (`docs/client/evidence/navigation-memory.md`: memory a navigation leaves behind was the page's, not the worker's, which "ends with the document") | as H or R3 |
| **O+dial at press/hover** | up to the dial (2.1–2.5) more, as far as the lead covers it; the lead from press to click is **not measured** | a QUIC connection and a server session per hover not followed; the opening ask in the session URL makes the server send frame 0 to a session nobody opens, unless the ask is held back, which gives back that lever's 1.06 R | — |
| **a list of thousands** | — | today: one metadata request a series, 0.8 KB gz at 50 frames, 3.3 KB at 280, 10.9 KB at 1 000 (*derived*, synthetic file): about 1–11 MB and 1 000 requests to draw a list of 1 000 | the list must carry its own fields: the index with each series' list fields and its pair (`docs/adr/viewer-metadata.md`: "List fields: the study index (#146) ... with each series' codec and frame count"), a page at a time. Then the list holds no full metadata to hand over, and H and S fall; R3 does not |

**Sources** (verbatim, read 2026-12-04):

* Chrome, *Prerender pages in Chrome* (developer.chrome.com/docs/web-platform/prerender-pages): "conservative : This speculates on pointer
  or touch down. moderate : On desktop, this performs speculations if you hold the pointer over a link for 200 milliseconds (or on the
  pointerdown event if that is sooner, and on mobile where there is no hover event). On mobile, we changed to base this on complex viewport
  heurisitics from August 2025." Its limits table: prerender "eager / moderate on mobile 6 (FIFO) 2 (FIFO)" (prefetch, prerender).
* MDN, *Speculation Rules API*: "Speculation rules using a <script> element need to be explicitly allowed in the Content-Security-Policy
  script-src directive if the site includes it. This is done by adding one of the 'inline-speculation-rules' source, a hash-source, or
  nonce-source." (The deploy's CSP is `script-src 'self' 'unsafe-eval'`: P needs that change or a `Speculation-Rules` header.) And on
  prefetch: it will "download the response body of the referenced pages, but none of the subresources referenced by the page."
  WebTransport is not in MDN's list of APIs deferred during prerender; the session's wait to activation is our own measurement.
* MDN browser-compat-data, `html/elements/script.json` and `link.json` (main, read 2026-12-04): speculation rules `prerender` Chrome 105,
  Firefox **no**, Safari **no**; `prefetch` rules Chrome 110, Safari 27.3, Firefox preview; `<link rel=prefetch>` Safari 13.1 **behind the
  `LinkPrefetch` preference**; `modulepreload` Chrome 66, Firefox 115, Safari 17.
* MDN, `rel=prefetch`: "certain Cache-Control headers could block prefetching (for example no-cache or no-store)". So W uses `fetch()`
  (the HTTP cache, every browser) rather than `<link rel=prefetch>`, and nothing can pre-fetch the no-cache page or JSON usefully.
* RFC 9111 §5.2.2.4 (as quoted in `stale-client-code.md`): no-cache "MUST NOT be used to satisfy any other request without forwarding it
  for validation".

### 4. Recommendation (theory; provisional until the cell below)

1. **R3 first**: dial on what the link carries, own-host, metadata beside the dial. One round trip off every open, first or second, from the
   list or from a link, and the only candidate that still holds with a list of thousands. It needs the deploy's certificate trusted by the
   browser (the box's domain: the own-host page, `docs/ARCHITECTURE.md` §A page with nothing to follow) and the digests handed to the view
   worker after the dial in place of at it.
2. **W** for the first visit, after the list is drawn; and the two static preloads in `index.html` replaced by `head.js`'s per-id ones
   (no round trip either way; two wrong requests fewer).
3. **The list paged from an index** that carries each series' list fields and its pair, so it never fetches a metadata file a row;
   PAIR-CHECK-PLACE (in flight) moves the pair check to where a pair is stored, which lets the index be trusted for grouping.
4. **Not now: O, P, dial at hover.** O buys one more round trip than R3 (the page's) plus a boot whose cost on a phone is not measured, for a
   new lifecycle and memory to free by hand; P is Chrome-only, cannot hide the dial (measured), and needs a CSP change. **What would
   refute this:** the cell finding R3 saves under 0.5 R (something else waits for the metadata), or the boot cell finding the view worker's
   and decoder's start on a phone at one R or more at the link's R (then O's saving is two R plus that, and it is worth its code).
   Bigger than all of these, and a wire change: **one session for the host**, the series chosen by the ask, not the session URL. In one
   page the click would then wait about one R for its first byte. Not evaluated here; named so it is not forgotten.

### 5. The smallest interleaved cell that would decide (pre-registered here, not run)

`lab/page-open/run.mjs`, the deploy template (nginx, TLS, HTTP/2), `RTTS=40,80,160`, warm profile, a host of two series, the list
opened first and the row clicked by the harness; two arms Williams-ordered in each of 12 rounds: today's page, and R3 (a page built to
it). Milestone: **the click's event time to the first byte of frame 0 and to frame 0 painted**, each a slope against R. Rule (WASMLOAD's):
R3 saves round trips when its slope is lower by 0.5 or more; a fixed time when the paired difference at 40 ms has one sign in 80 % of at
least 8 kept rounds. Where the host saturates: the relay's `VOID` rule; the own-host runs of 2026-10-19 voided 39–45 of 72 visits in a
4-core container, so this cell runs with `RELAY_CPU` on a host whose relay keeps time, and claims nothing for a cell under 8 paired
rounds. A mutant (R3 awaiting the metadata before the dial) must lose the saving. **The boot cell** for O, on one phone: `boot.viewWorker`
to the view worker's first message and to the decoder built, 10 opens, the median and the worst.

**For the owner, in plain words.** When you click a series in the list, the browser today asks for three small things one after another
before it can start the connection that brings pictures: the viewer page, then the series' description and the connection's address
together, then it dials. The description is small (under 4 KB for a DBT stack) but it costs a full trip to the server and back, because
the page is told never to reuse it without asking. The list already read it, as you said. Passing it along from the list would save that trip,
but only if the connection's address came along too, and it would not help a list of thousands, which cannot afford to read every series'
description anyway. The better shape is to let the link itself carry the five numbers the connection needs (how many frames, which codec,
group size, picture size, bit depth): the page then dials at once and reads the full description while the connection opens, where it
costs nothing. That saves one trip of the five or so before the first picture's bytes start (at a 40 ms link, about 40 of 210 ms, derived), on
every open, from the list or a link. Loading the viewer's code while the list is on screen helps only the very first visit. Making the list and viewer
one page would save one trip more, but adds a page lifecycle and memory we must free by hand, so it waits until a phone shows that
starting the viewer costs as much as a trip. Pre-rendering works only in Chrome and still cannot start the connection early. Nothing is
built; the cell above decides.
