# Can a browser run older client code than the server serves?

STALE-CODE, 2026-11-23, on `claude/stale-code` from `claude/unified` `4a2b4277f`. Found in PHONE-ROUND-3D
(2026-11-22): Chrome on Android ran `lab/devices/beacon.js` from its HTTP cache, older than the tree the dev server
served (`f5252051`).

**Yes, on both servers, until a module's heuristic lifetime runs out.** The page and the metadata are sent
`Cache-Control: no-cache`. Modules, workers and WASM are sent no `Cache-Control` at all, only `Last-Modified` and a
validator (`deploy/nginx/wt-pacs.conf.template`'s `map`, `server/dev-server.py`'s `REVALIDATED`). So the browser
picks their freshness itself, and while a module is fresh it runs the cached copy without asking. The new page
then runs beside old modules, and beside any new ones the browser happened not to hold: a mix of two builds.

## The sources

* RFC 9111 §4.2.2 (<https://www.rfc-editor.org/rfc/rfc9111.txt>, June 2022): "If the response has a Last-Modified
  header field (Section 8.8.2 of [HTTP]), caches are encouraged to use a heuristic expiration value that is no more
  than some fraction of the interval since that time. A typical setting of this fraction might be 10%."
* Chromium, `net/http/http_response_headers.cc` at `1e61e2cd62e322942124abcaf255b1f3a3b0283d`,
  `GetFreshnessLifetimes`: `lifetimes.freshness = (date_value - last_modified_value.value()) / 10;`, for a 200, 203
  or 206 with no explicit lifetime and no `must-revalidate`.
* RFC 9111 §5.2.2.4: "The no-cache response directive, in its unqualified form (without an argument), indicates that
  the response MUST NOT be used to satisfy any other request without forwarding it for validation and receiving a
  successful response".

## How long, in the product (derived)

`deploy/web-files.sh` copies with `cp -R`, so every file of the web image is stamped with the image's build time.
A module fetched *d* days after the build stays fresh for *d*/10 days. A browser that fetched the client 10 days
after one deploy runs that client for up to a day after the next deploy, with the next deploy's page. A browser with
an emptied cache, or one that last fetched more than a tenth of the build's age ago, is not affected.

## Measured (headless Chromium, Playwright 1.63, this container; a scratch page, not the viewer)

A page imports one module, stamped 30 days old, through `server/dev-server.py`. After the first load the module's
text changes on disk and the tab opens the page again (`about:blank`, then the page: a navigation, not a reload).

| server | first load ran | second load ran | on disk |
| --- | --- | --- | --- |
| as today | old | **old** | new |
| `--revalidate` | old | new | new |

What revalidating everything costs, on a second scratch page that `preload`s a module worker and its one import as
scripts, as the viewer does (`lab/page-open/README.md` §The cuts, cut 3), files a day old, requests counted from
`--log-requests`, two runs each, identical:

| server | requests for the two scripts, cold open | warm open |
| --- | ---: | ---: |
| as today | 2 | 0 |
| `--revalidate` | 4 | 4 |

The worker's own fetch does not reuse a `no-cache` preload: it revalidates, so each link of the downloader's chain
(page → worker → decoder worker → glue → WASM) waits a round trip again, which is what cut 3 removed. A warm open,
which today asks for no module, asks again for every one. *Theory:* about one round trip per link of that chain on a
cold open, and one or more on a warm open. Not measured on the viewer: the cell that would decide it is
`lab/page-open/run.mjs`, cold and warm at `RTTS=40,80`, with the two header policies interleaved.

## What was changed, and what is the owner's

* **The harness:** `server/dev-server.py --revalidate` sends `no-cache` on every response, errors included. A device
  round, whose tree changes between commits and whose link is a LAN, should pass it. `round.py` lives on
  `claude/phone-run` (DEVICEKIT-TOOLS's branch), so passing it there, and recording which code each load ran, is
  that row's (its item 2 checks the page's running code against the served tree). The default is unchanged, so
  `deploy/check_equivalence.sh` still holds the two servers to the same headers.
* **The product: the owner's call**, because both ways out cost something:
  1. `no-cache` on every response in the nginx template (one line). Correct after every deploy. Costs the round
     trips above on every open.
  2. Versioned URLs: the page names its code under a build key (`/client/<key>/…`), served `immutable`. Correct
     after every deploy, and free once warm. A structural change: the 11 absolute `/client/` specifiers in 3
     product modules and the page's 15 `/client/` references move under the key, in both servers, and in the equivalence check.
  3. Neither: a deploy waits a tenth of the build's age, or users clear their cache.

## 2026-12-06: the options, and the build key built (on `claude/code-fresh`, not merged: the owner's choice)

From `claude/release-2026-12-07` `972b5fe3b`. Sources read 2026-12-06: RFC 9111 (above), RFC 8246, nginx's
`ngx_http_headers_module` and `ngx_http_sub_module` pages, `nginx/pkg-oss` at `2bd07c53` (`alpine/Makefile`).

**The sources, verbatim.**

* RFC 9111 §5.2.2.1: "The max-age response directive indicates that the response is to be considered stale after its
  age is greater than the specified number of seconds."
* RFC 8246 §2: "Clients SHOULD NOT issue a conditional request during the response's freshness lifetime (e.g., upon
  a reload) unless explicitly overridden by the user (e.g., a force reload)."
* nginx, `expires`: "The max parameter sets “Expires” to the value “Thu, 31 Dec 2037 23:55:55 GMT”, and
  “Cache-Control” to 10 years."
* nginx, `add_header`: "These directives are inherited from the previous configuration level if and only if there are
  no add_header directives defined on the current level."
* nginx, `sub_filter_last_modified`: "Allows preserving the “Last-Modified” header field from the original response
  during replacement to facilitate response caching."; the module "is not built by default, it should be enabled
  with the --with-http_sub_module configuration parameter". `pkg-oss`'s Alpine build passes `--with-http_sub_module`.
* No service worker exists in the product (none registered under `client/`), so none can serve old code.

**The options**, for a reader who opened the viewer before a deploy and opens it again after it. Round trips are
*theory*, counted on the page's chain (page → its modules and preloads → the downloader worker → its transport module
→ the decoder worker → its glue → its WASM; §Measured above: a worker's fetch revalidates a `no-cache` preload again).

| option | warm open after the deploy | warm open, nothing deployed | nginx | dev server, build | how it fails |
| --- | --- | --- | --- | --- | --- |
| as today (heuristic) | 1 RTT (the page); **old code** up to a tenth of the build's age | 1 RTT | — | — | silently: the new page over old or mixed modules |
| `no-cache` on everything | about 6 RTTs, changed files in full, the rest 304 | about 6 RTTs, all 304 | one line | `--revalidate` the default | never stale; every warm open pays the chain's round trips before the first picture |
| `stale-while-revalidate` (RFC 5861) | 1 RTT, **old code once** | 1 RTT | one line | — | the first open after each deploy runs the old build, or a mix |
| build key, kept for good | 1 RTT, then every file in full (a cold open's fetches, 1.4 MiB uncompressed) | 1 RTT | the key's lines, written at build | none | a tab open across the deploy that loads code late (the strip, the probe's reference, the WASM client) gets 404; loud |

**Recommended and built: the build key**, the only option correct after every deploy that adds no round trip to a
warm open; its price is the whole client fetched again after any deploy, as a first visit fetches it.

* `deploy/nginx/client-key.sh` writes, in the image's build, `/etc/nginx/client-key.conf`: `/client/<key>/` aliased
  to the code with `expires max`, and the page's `"/client/` rewritten to `"/client/<key>/` (`sub_filter`, HTML
  only). The key is the first 16 hex digits of a SHA-256 over every file under `client/`. `expires`, not
  `add_header`, so the server's isolation and CSP headers still reach the keyed files (the `add_header` quote above).
  `immutable` is not sent: without it a reload may revalidate (304s), never run old code.
* The product's scripts name their code relative to themselves (`viewer.js`'s imports, `head.js`'s transport and
  decoder paths, the downloader's default transport, the list's prefetch), so the key on the page reaches every file
  the chain loads.
* The unkeyed `/client/` paths answer as before. The dev server and every lab host that loads the template without
  that file are unchanged; a device round still passes `--revalidate`.

**Tested** (this container: nginx 1.24 from Ubuntu, Playwright's Chromium, headless; the image itself not built here,
no container runtime): `deploy/nginx/client-key.test.mjs` serves a page whose module starts a module worker whose
import names the build, every file a month old; opens it, deploys a changed import, reopens it (`about:blank`, then
the page) and reads the new build. Mutants, each failing it: the key not renewed by the deploy (reads the old build);
the template's `include` dropped, which is today's nginx (reads the old build, so the stale case is shown on nginx as
well as on the dev server). `deploy/check_equivalence.sh --local` compares the page without its key and checks a
keyed module and WASM (same bytes, isolated, `max-age=315360000`) and another key (404); `web-files_test.sh` refuses a
script naming `/client/` (mutant: one import made absolute again).

**Not measured**: the round trips in the table, on the viewer. The cell is `lab/page-open/run.mjs`, cold and warm at
`RTTS=40,80`, the three policies interleaved; the image's own `nginx -V`.

### 2026-12-06: the page carries no validator of its file (the review's B1, fixed)

CODE-FRESH-REVIEW (B1) found `client-key.sh` writing `sub_filter_last_modified on`. With it nginx keeps the page file's
`Last-Modified` and a weak `ETag` of its mtime and size, and its not-modified filter answers a revalidation from those
before the substitution runs. A deploy that changes the key but not the page file's bytes and mtime (an image that rebuilds
only the WASM, *derived* by the review from `Containerfile` and `web-files.sh`) answers `304`, and the browser keeps the page
naming the old key: the old code, the failure the key exists to prevent.

* nginx, `sub_filter_last_modified` (<https://nginx.org/en/docs/http/ngx_http_sub_module.html>, read 2026-12-06): "Allows
  preserving the “Last-Modified” header field from the original response during replacement to facilitate response
  caching." Default: `off`.
* **Chosen: `off`**, written explicitly. The other way, a validator that includes the key, needs an `ETag` set by hand
  (`add_header`, which would drop the server's isolation headers at that level, quoted above) and still meets the file's
  own `Last-Modified`; `off` is one word and nginx's default. With it the page is sent with neither `Last-Modified` nor
  `ETag` (*measured*, below), so the browser has nothing to revalidate with and fetches it whole on every open.
* **What a warm open's page now costs** (*measured*: this container's nginx 1.24, the release's real `client/` keyed by
  `client-key.sh`, every file stamped one date, `curl` with `Accept-Encoding: gzip`, then a revalidation carrying the first
  answer's validators):

| page | before (`on`): the revalidation | now (`off`): every open |
| --- | --- | --- |
| `/` (`client/viewer/index.html`, 11 030 B, 18 names keyed) | `304`, 0 B of body | `200`, 3 346 B gzip |
| `client/viewer/list.html` (1 793 B) | `304`, 0 B | `200`, 855 B gzip |

  One request either way, so no round trip is added (*theory*). 3.3 KB is three TCP segments, inside a 10-segment initial
  window (RFC 6928), so none on a new connection either (*derived*); at 1 Mbit/s it is about 27 ms of transfer, at
  20 Mbit/s about 1.3 ms (*derived*: bytes over rate, headers left out).
* **Tested**: `client-key.test.mjs` now stamps every file with one date across its two deploys, so the page file keeps its
  bytes and mtime and only the key moves. With `on` it fails (`actual: 'one', expected: 'two'`); with `off` it passes;
  with the line deleted (nginx's default) it passes; with the key held constant it fails. Fixtures: the test's scratch
  site (a page, a module, a module worker and its import), nginx 1.24 (Ubuntu), headless Chromium from Playwright; the
  image's nginx 1.29 (Alpine) not run, the viewer itself not opened.
