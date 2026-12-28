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
* **The product: the owner's call**, because both ways out cost something (*decided 2026-12-18*, the owner: no `no-cache` on the
  client's modules, a fresh deploy checked in a private tab; the build key, 2 below, a question for the next release):
  1. `no-cache` on every response in the nginx template (one line). Correct after every deploy. Costs the round
     trips above on every open.
  2. Versioned URLs: the page names its code under a build key (`/client/<key>/…`), served `immutable`. Correct
     after every deploy, and free once warm. A structural change: the 11 absolute `/client/` specifiers in 3
     product modules and the page's 15 `/client/` references move under the key, in both servers, and in the equivalence check.
  3. Neither: a deploy waits a tenth of the build's age, or users clear their cache.

## 2026-12-27: the client under its key, built on the release

*The owner, 2026-12-27:* a returning reader never runs an old module beside a new page. This replaces the 12-18 decision
above (no `no-cache`, a fresh deploy checked in a private tab) and today's heuristic lifetime of the code.

**Written again, not merged.** PR 502 (`claude/code-fresh` `e18f7b12b`, 2026-12-06) built option 2 on the 12-07 release,
2312 commits behind today's `claude/release-v0`. Its design is kept; its form changes in two places:

* **The pages are keyed at the image's build, not by nginx at each answer.** `deploy/nginx/client-key.sh` hashes `client/`
  (the first 16 hex digits of a SHA-256 over every file's digest, sorted by path), rewrites the two pages' `"/client/` to
  `"/client/<key>/` and writes the key to `client.key`. PR 502's `sub_filter` needed nginx's sub module and its own
  validator fix (§2026-12-06 above, B1); a page rewritten at build is a new file, so its `ETag` and `Last-Modified` move
  with it and nothing in the slim image is relied on.
* **The last build's files are kept** (the open tab, below): `deploy/nginx/keep-client.sh`, at the web container's start,
  copies the client to `kept/<key>/` on the `client-builds` volume and keeps the two latest. One location in the template
  serves any kept key with `expires max`; any other key answers 404.

The product's scripts name their code relative to themselves (`viewer.js`'s imports, `head.js`'s client and decoder
paths, the downloader's default client, the list's prefetch), so the page's key reaches every file the chain loads;
`deploy/web-files_test.sh` refuses a script naming `/client/`. The unkeyed paths answer as before: `server/dev-server.py`
and the lab's hosts are unchanged.

### Two builds on one profile (tested)

`deploy/nginx/client-key.test.mjs`, in the gate: the product's viewer from `deploy/web-files.sh`, served by nginx from the
deploy template, opened in one persistent Chromium profile. Each build marks its page, a module the page imports
(`screen.js`) and the downloader worker's module with a request nginx logs. Build 1 is stamped a month old (today's
headers then leave its modules fresh for three days), build 2 just made.

| | the second visit, after build 2 | a third visit, nothing deployed |
| --- | --- | --- |
| the key | page 2, module 2, worker 2 | asks for no code |
| today's headers (`--unkeyed`) | **page 2, module 1, worker 1** | asks for no code, and runs the same mix |

Mutants, each failing it: today's headers (above); the key held across builds (page 2 over modules 1, the kept copy of
the old build answering); `expires max` dropped (the third visit asks again, build 2 being young).

Fixtures: the tree's product files with a stub transport (port 9: the dial fails, so the WebSocket fallback is fetched
too), `fixtures/us_cine_smoke`'s metadata, nginx 1.24 from Ubuntu's package (here unpacked, not installed; CI's runner
installs it), headless Chromium 159 from Playwright, loopback. The image's nginx 1.29 (Alpine) not run: no container
runtime in this container.

### A tab left open over a deploy

What a tab loads after its open, read from the code at `2a0e8f7f2`, the HTJ2K fixture's open run (the files it did not
fetch, `client-key.test.mjs`'s first visit):

* the WebSocket client, `ts/dist/ws-session.js`, when WebTransport fails later (a network change);
* for an AV1 view, its exact series' decoder (`htj2k.js`, `openjph.js`, `openjph.wasm`, `xxh3` with digests), started by
  the downloader for the exact frames it asks (`downloader.js`, the view's exact frames on a decoder of their own);
* dav1d's module, glue and WASM (239 KB gzip) where WebCodecs fails after accepting the configuration;
* any file the browser has evicted from its HTTP cache, which a worker started later (a decoder, a cine clock's import
  in the view worker) fetches again.

Under the key alone each of these meets a 404 once its build is replaced. **Chosen: keep the last build's files.** The
other ways and why not:

* *Load it at the start*: every listed file fetched after the first picture, at low priority. About 98 KB gzip for an
  AV1 view without dav1d, 337 KB with it (*derived*: the files' gzip sizes at level 6), on every cold open, for code most
  opens never run; dav1d's is the cost `dav1d-fetched-on-need.md` removed; and an evicted file still meets a 404.
* *Reload the page on a failed late load*: every load site, in four workers, would catch and report it, and the reader
  loses the view's place.
* *Keep the last build*: no byte for the reader, every late load covered, eviction included; the cost is the server's,
  one copy of the client a build (about 1.4 MiB) on a volume, two kept.

**Tested**, the same test: a tab opened on build 1, build 2 deployed, then the tab imports the strip (`strip.js`, never
loaded by its open) and fetches dav1d's WASM: both 200, and the strip ran build 1. After build 3, the tab now on build 2
loads both again; build 1's key answers 404. Mutants, each failing it: only this build kept (both 404); three kept
(build 1 still answers); today's headers (the open tab runs build 2's strip beside build 1's page). Limit: a tab open
over two deploys meets the 404s again.

### Its cost at an open (protocol, pushed before the first counted run)

*The decision.* Whether the key costs the reader anything a warm open did not, and what the first open after a deploy
costs, against the two other policies: today's headers (heuristic lifetimes) and `no-cache` on every response.
*Outcomes:* the key's cold and warm opens equal today's (keep it as built); the key's warm open asks for code or its first
picture is later than today's by more than the noise between rounds (find why before the release); `no-cache` costs a
round trip a link of the chain on a warm open (confirms that option stays out).

*Predictions (theory).* Cold: the three policies alike, every file fetched. Warm, nothing deployed: the key and today's
ask for the page and the series' two JSON files alone (today's because the fixture's files are a day old, so fresh for
2.4 h); `no-cache` asks for every file again, answered 304, and its first picture waits about one round trip a link of
the chain (page → its modules → the downloader → its client module → the decoder worker → its glue → its WASM). After a
deploy that changes one module: the key fetches every file in full, as a cold open does; `no-cache` that file in full
and 304s; today's that file only if it was stale, else nothing (old code). *Refuted by:* the key's warm open asking for any
code, or its cold open more requests than today's.

*Run.* `lab/page-open/header-policy.mjs`: the product's viewer (dev web set, for its result hook) under three nginx
sites from the deploy template, one per policy, plaintext HTTP/1.1, through `lab/scripts/link_impair.py`'s TCP and UDP
relays at round trips 40 and 80 ms; the series server on a 12-frame HTJ2K series as `run.mjs` makes it. A cell is one
policy at one round trip in a fresh profile: a cold open, a warm open, then a deploy (one byte appended to `screen.js`)
and an open after it. Cells in `lab/order.mjs`'s seeded order, round by round. Each open: requests and bytes sent from
that site's nginx log, the first picture from the viewer's own report (frame 0 in the page, ms from navigation). Rows:
`lab/page-open/rows/header-policy.jsonl`.

### Its cost at an open (measured, 2026-12-27)

Run at `7f457117b` (protocol `a0a6c7423`), five rounds, 84 opens, two cells void (the relay late, dropped). Medians, n = 4
or 5 a row; the page and the series' two JSON files are in the requests and bytes, the code alone in *code*. Rows:
[`lab/page-open/rows/header-policy.jsonl`](../../../lab/page-open/rows/header-policy.jsonl), the table as printed beside it.

| round trip | policy | open | requests | code (304) | bytes sent | first picture, ms |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 40 | today's | cold | 34 | 31 (0) | 204 003 | 453 |
| | | warm | 3 | 0 | 1 745 | 131 |
| | | after a deploy | 3 | 0 | 5 725 | 129 — **build 1's code** |
| | `no-cache` | cold | 66 | 63 (32) | 224 217 | 450 |
| | | warm | 66 | 63 (63) | 40 096 | 363 |
| | | after a deploy | 66 | 63 (32) | 223 953 | 369 |
| | the key | cold | 34 | 31 (0) | 206 320 | 451 |
| | | warm | 3 | 0 | 1 745 | 132 |
| | | after a deploy | 34 | 31 (0) | 206 008 | 247 |
| 80 | today's | cold / warm / after a deploy | 34 / 3 / 3 | | 204 003 / 1 745 / 5 725 | 855 / 214 / 214 |
| | `no-cache` | cold / warm / after a deploy | 66 / 66 / 66 | | 224 217 / 40 096 / 223 953 | 856 / 685 / 689 |
| | the key | cold / warm / after a deploy | 34 / 3 / 34 | | 206 320 / 1 745 / 206 008 | 855 / 214 / 448 |

Every arm's spread is within 10 ms of its median but `no-cache`'s after a deploy at 40 ms (384). **Verdict, within
these fixtures:** the key costs a warm open nothing (3 requests, no code, the first picture as today's), and a cold one
1.01× today's bytes (2.3 KB more: the keyed names and the lifetime's two headers on 31 answers, *derived*). Its price is
the first open after a deploy: the whole client again, 206 KB where a one-module deploy changed 3.7 KB, about 25× the
bytes needed (page and module, 8.3 KB) and 2.9 round trips more than a warm open (115 ms at 40, 234 ms at 80); a deploy
that changes every file needs all of it, 1.0×. Today's sends 5.7 KB after the same deploy because it runs build 1's
modules. `no-cache` is confirmed out: every warm open asks all 63 again and waits 5.8 round trips more (231 ms at 40,
471 ms at 80), 23× the bytes a warm open needs; its cold open asks each preloaded file twice (the 32 304s).

*Nothing to do on the key's price:* a key a file, the one way under it, rewrites every import specifier at build (a
bundler step) for 198 KB once a deploy. *Lab only:* the result hook's modules import `clock.js` unkeyed, a second copy
beside the page's (left out of the counts; `now` holds no state).

Fixtures and limits: this container (4 cores), headless Chromium 159 from Playwright 1.63; nginx 1.24 (Ubuntu's
package, unpacked) on the deploy template, **plaintext HTTP/1.1, not the deploy's TLS and HTTP/2** (HTTP/2 would carry
`no-cache`'s 63 revalidations on one connection: *theory*, not run); `lab/scripts/link_impair.py`'s userspace relay,
delay only, no loss or rate limit; the series server's debug build on 12 HTJ2K frames of 512² (`decode_c512`); the dev
web set, its hook's requests left out; build 1 a day old, build 2 just made, one byte appended to `screen.js`. Times
are only between these interleaved arms on this machine, never a phone's.
