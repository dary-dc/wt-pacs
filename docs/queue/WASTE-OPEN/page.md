# WASTE-OPEN: from the link to the first picture, counted

2026-12-22, by the session that took the row. Area OPEN of §The waste brief (`docs/queue-measure-2026-12-22.md`): requests,
round trips, bytes of scripts and WASM, what is fetched and not used, the images' size and start. Ingest left out.
Method pushed as the status file's `## Plan` at `19e251635` (15:43 UTC) before the first count (15:46 UTC); the counts are
deterministic (the three rounds' host logs are identical), so nothing here was chosen among runs.

**What decides.** Each ratio above 1.2 is either needed (why) or waste with a fix row. Outcome: two fix rows (the web
image's base, the HTJ2K decoder's glue); everything else needed or already carried by a row.

## Fixtures and limits

* **Page and server:** `claude/release-v0` `822bfd511`; the product's page `client/viewer/index.html` unmodified, no lab
  parameter, the TypeScript client (the deploy's default, `deploy/server-start.sh` `CLIENT:=ts`); the WASM client is not
  counted (`wasm-pack` absent in this container).
* **Series:** the contract's grey frame `client/contract/frames/grey-16.j2c` (38 331 B, 16-bit HTJ2K, with its XXH3 digest)
  ×24, packed by `pack-series`. One codec (HTJ2K): the AV1 open is read from the code and cited, not counted (no AV1
  fixture here).
* **Host:** `server/dev-server.py` over HTTP/1.0, loopback, no TLS: it serves the same files as the image's nginx
  (`deploy/web-files.sh`) and logs every GET, which is what "at the host" means below. Bytes "gz" are each file at gzip -6
  where nginx would compress it (`gzip_min_length 1024`), raw under 1 KB: **derived**, not read off an nginx.
* **Browser:** headless Chromium 1243 (Playwright's), software WebGL, 4-core cloud container; cold = a fresh profile, warm
  = the same profile reopened. Files aged two hours first (`rig-limits.md` §6).
* **Counted, not timed.** No time here is a reader's. Coverage is V8's precise block coverage in every realm (page and
  each worker, attached paused from their first line) up to the status line's "first picture"; to the fill's end it is not
  claimed (`takePreciseCoverage` resets the counts at the first snapshot). The script's server datagram counts (strace)
  undercount the series' bytes (541–820 KB sent for a 920 KB fill) and are **not used**: the sender's bytes are
  SENT-BYTES' and WASTE-TRANSPORT's.
* **Images:** sizes are the registry's manifests of the release's last green image run (`aa8e4958e`, linux/amd64),
  compressed layer bytes; the base alternative's from Docker Hub's manifest. **Start not timed**: no Docker daemon in
  this container and a worker starts none (procedure step 6).
* **Not counted** (corrected in place by WASTE-OPEN-REVIEW): the Plan's third variant, the list page first.
* Rows: `claude/waste-open` `f70997681` `lab/page-open/rows/open-counts-2026-12-22.json`; script
  `lab/page-open/open-counts.mjs` (`NODE_PATH=$(npm root -g) node lab/page-open/open-counts.mjs OUT 3`).

## The table

| resource | floor (theory) | counted | ratio | verdict |
| --- | ---: | ---: | ---: | --- |
| requests at the host, cold | 10: page, metadata, transport file, one script per realm (page, view, downloader, decoder, paint), decoder WASM, hasher WASM | 35 (36 with the offer, after the picture) | 3.5 | needed (1), but see the open's depth there |
| requests in the browser, cold | 36 | 74 | 2.1 | needed: the 38 more are realms importing shared modules from the HTTP cache, none on the wire |
| files fetched twice on the wire | 0 | 0 | — | none (the worker preloads land; Chromium's "preloaded but not used" warnings are false for worker-consumed preloads) |
| requests at the host, warm | 3: page (no-cache), metadata, transport file | 3 (4 with the offer, after the picture) | 1.0 | needed (2) |
| cold bytes, gz | ~135 KB: the JS run before the first picture, the decoder, the hasher, the page | 174.1 KB (541.2 KB raw) | 1.29 | needed (3), but for the glue: fix B |
| decoder glue `openjph.js` | ~3.4 KB gz, the size of `dav1d.js`'s glue on a C ABI | 14.6 KB gz (55.6 KB raw), in 4 realms | 4.3 | **waste: fix B** |
| JS run before the first picture | — | 122.1 of 202.0 KB raw (60 %; 59–63 % over the visits) | 1.65 | needed (4) |
| round trips, cold | — | not redone: `lab/page-open/README.md` §The count (measured) | — | cited |
| web image, compressed | ~6.31 MB: nginx alpine-slim 5.74 MB + the product's layers 0.57 MB | 26.56 MB | 4.2 | **waste: fix A** |
| server image, compressed | ~4.1 MB: the two binaries | 36.06 MB | 8.9 | needed for now (5) |

**Explained from the code** (each counted at `822bfd511`):

1. Unbundled modules: each `client/` file is served as written, the realms' imports flattened by the page's preloads and
   `head.js`'s codec preloads. Measured: "a bundle or a blob alone moves nothing on HTTP/2" (`docs/ARCHITECTURE.md:1433`);
   the cost left is request headers on one connection. An HTTP/1.1 host pays more (`client/README.md` §The viewer,
   *Opening*); the image serves HTTP/2 when it holds a certificate (`deploy/nginx/entrypoint.sh:19`), HTTP/1.1 on its
   plain port. *Corrected in place by WASTE-OPEN-REVIEW:* the same line measures the page carrying the worker graph
   and the consumer at −1.14 round trips to the first frame on HTTP/2 (−1.3 / −1.4 on HTTP/3; `lab/page-open/README.md`
   §The worker graph's boot, the lab's downloader page), opt-in: the count is free, the open's depth is not, and taking
   that row is the owner's open call (`docs/ARCHITECTURE.md` §Open).
2. `GET /visit-report` (404 where the host keeps no reports): `telemetry.js` `offered()`, called by `viewer.js` `askOnce()`
   from the `shown` handler, so **after** the first picture, `cache: "no-store"`. One ~0.6 KB answer on the open
   connection, off the path; folding the offer into the transport file changes the host contract for less than one
   request. Nothing to do.
3. Of the 174.1 KB: decoder and hasher 96.6 KB (`openjph.wasm` 78.6, `openjph.js` 14.6, `xxh3.wasm` 3.4), JS 73.3 KB, the
   manifest 0.5, the page 3.7 KB. The WASM is the decoder itself; whether its build is the fastest is DECODER-REPIN's.
4. The 40 % not run before the first picture is the session's later code (step, cine, lossless, errors, the report).
   The lowest-use files on a desktop open with no pair and no dial: `dial-link.js` 1 346/4 358 B, `pair.js` 1 597/4 536,
   `touch.js` 2 174/5 245 (module top level only). Splitting them out (dynamic import) saves ~5.6 KB gz (3 % of the cold
   bytes, derived) and adds a round trip on every open that does dial, pair or touch. Nothing to do.
5. `deploy/Containerfile` server stage: `debian:bookworm-slim` (29.17 MB) + `openssl` (2.82 MB), which
   `deploy/server-start.sh` needs to make the self-signed certificate WebTransport pins by hash. A smaller base means the
   certificate made by the server itself: structural, and a deploy re-pulls only the changed layers (the binaries,
   2.55 + 1.51 MB), so a reader gains nothing. Decides: the owner, if a host's first pull or its disk matters.

**AV1, from the code, not counted:** `head.js` `preloadCodec` fetches six AV1 modules and dav1d (`dav1d.wasm` 623 KB raw)
on every AV1 open; dav1d unused where WebCodecs decodes is DAV1D-ON-NEED's (queued), not repeated here.
**The dial's name lookup** (+1.00 round trip, `docs/ARCHITECTURE.md:1467-1474`, measured) stays with
FINDINGS-WITHOUT-ACTION's list; not repeated.

**Corrected in place by WASTE-OPEN-REVIEW** (`docs/queue/WASTE-OPEN-REVIEW/findings.md`): cold bytes 174.1 KB gz, not
176.0; `/visit-report` sits inside every "to the first picture" count, so 35 / 3 host requests to the picture; the
request floor counts the hasher. No verdict moves but (1)'s, which now names the open's depth.

## The fixes

**A. The web image on nginx's `alpine-slim` base.** `deploy/Containerfile` `web` stage: `nginx:1.29-alpine@sha256:5616878…`
carries a 20.25 MB layer of dynamic modules and their libraries (njs, acme, xslt, image-filter with libaom, libdav1d,
libX11; listed from the layer's tar) that `wt-pacs.conf.template` never loads (no `load_module` in `deploy/nginx/`).
`nginx:1.29-alpine-slim` (1.29.8, index `sha256:c9366b8c560169b101ca0e5422ed063b20779e6454c2326b9c9704225c9b0c08`) is
5.74 MB against 25.99 MB and keeps `envsubst`, which `deploy/nginx/entrypoint.sh` uses (its history names it). Gives:
20.2 MB less on a host's first pull and at each base re-pin, executable code the page never uses out of the web
container; nil for a reader (start unchanged in theory: no module is loaded either way). Risk: a tool the entrypoint or
the image's `RUN` needs missing (`sha256sum`, `install` are busybox in both). Row WEB-IMAGE-SLIM.

**B. The HTJ2K decoder's glue on a C ABI.** `client/decode/wasm/build/inside.sh:44-49` links
`client/decode/wasm/openjph/htj2k_decoder.cpp` with `--bind` (embind, `EMSCRIPTEN_BINDINGS` at line 198); the glue is
55 574 B raw, 14 645 gz, against dav1d's 10 779 / 3 446 on plain exports (`dav1d_wrap.c`). It is fetched once and
evaluated in the page's preload realm and in each decoder realm (4 at the default 3 decoders, `openjph.js` asks = 4).
Gives (theory): ~11 KB gz less on every cold HTJ2K open (6 % of 176 KB), and a smaller glue to evaluate in each
decoder's start. Risk: the decoder's interface rewritten (`htj2k.js`), the frame check must stay bit-exact. After
DECODER-REPIN, which rebuilds the same decoder. Row OPENJPH-C-ABI.

## For the owner, in plain words

A first visit to the viewer makes 35 requests and downloads about 174 KB compressed before the first picture; a
returning visit makes 3 small ones. Nothing is downloaded twice, and nothing downloaded goes unused, except a small
check for whether this host keeps visit reports, which comes after the picture. The many small requests are by design
and were measured to cost nothing extra on HTTP/2; but putting the first scripts inside the page itself was
measured to show the picture about one round trip sooner, and whether to do that is your open decision. The two real wastes are off the reader's path or small: the web
server's container image carries 20 MB of nginx add-ons it never loads (a one-line change of base image), and the
image decoder's JavaScript wrapper is four times the size it needs to be (about 11 KB per first visit). Both are queued
as fix rows with reviews; neither makes the picture appear sooner by a measurable amount on a fast link.
