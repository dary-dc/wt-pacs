# What a page open costs, in round trips

Navigation → the transport config → the session → the first frame, for the lab's downloader page and
the product page, each on both clients, through [`../scripts/link_impair.py`](../scripts/link_impair.py), cold and
warm profile. Every figure is the **slope** of the milestone against the link's round trip, fitted
over the delays, so the relay's floor, the crypto and the decode fall out as an intercept rather
than inflating a ratio. What the harness itself cannot show is
[`../../docs/rig-limits.md`](../../docs/rig-limits.md) §3. What each lever is worth and whether it
is on is one table in [`../../docs/ARCHITECTURE.md`](../../docs/ARCHITECTURE.md) §The session open;
this file runs the cells and keeps their tables.

```bash
NODE_PATH=$(npm root -g) node lab/page-open/run.mjs 3
HOST=h2 NODE_PATH=$(npm root -g) node lab/page-open/run.mjs 3   # nginx over TLS with HTTP/2; h1 without; dev is the default
# HOST=dns: every host behind a name, HTTP/2 against HTTP/3 — §The static plane
```

`run.mjs` takes `RTTS=` (default `0,40,80`), `STAGES=` (the first-byte ladder's rungs in place of
the default variants, cold only), `THROTTLE=N` (every browser thread N× slower,
[`../scripts/cpu_throttle.mjs`](../scripts/cpu_throttle.mjs)), `RELAY_ARGS=` (shapes each relay
beyond its delay), `ONLY=`, `SERVERS=`, `NETLOG=`, `ROWS=`, `PORT_BASE=`, `OWN_HOST=` and `RELAY_CPU=` (§The page
without the transport file). `HOST=dns` runs as root.

A HOST run trusts its certificate through an NSS store of the browser's own (`certutil`, from
libnss3-tools), not `--ignore-certificate-errors`. Chrome caches nothing whose certificate had
an error, so ignoring it puts every worker script back on the wire and on the page's path —
two round trips of the dial, until 2026-09-24 (PO1).

Every file a visit fetches must be at least an hour old: one written seconds before gets no
heuristic freshness and revalidates on the wire (`rig-limits.md` §6). `run.mjs` and `host.mjs` age
what they write; three corrections below are this trap.

## The count, before and after

**R2, 2026-09-19, `852ae4f`.** Round trips of 0, 40 and 80 ms, three rounds. `config` is the
transport endpoint in hand, `session` the client connected, `frame` the first frame used by the page.

| variant | milestone | before | after | cut |
| --- | --- | ---: | ---: | ---: |
| TypeScript | config | 4.62 | 3.60 | −1.0 |
| | session | 9.69 | 6.64 | **−3.1** |
| | frame | 16.19 | 13.07 | −3.1 |
| WASM | config | 4.77 | 3.68 | −1.1 |
| | session | 11.86 | 6.72 | **−5.1** |
| | frame | 18.33 | 13.15 | −5.2 |
| downloader | config | 4.83 | 3.71 | −1.1 |
| | session | 12.53 | 6.37 | **−6.2** |
| | frame | 19.04 | 12.86 | −6.2 |

**Verdict: the preloads cut 3.1 / 5.1 / 6.2 round trips to the session, and the variants converge on
~6.5**, ~3.6 for the connection, the page and the config, and the 3.0 the dial cost then. A warm
profile spent none of this (`config` 0.0, `session` 2.6–3.1, the dial alone) before or after. The
6.4 from `session` to `frame` is the 428 KB frame's slow start out of a 12 KB window, not the page
(S7, `rig-limits.md` §3). *Corrected 2026-10-01 (DL0):* this table and the ladder below ran with a
config written seconds before the visit, so the page revalidated it; the cuts stand, the absolute
cold `config` and `session` counts are high by one to two round trips.

## The cuts, one at a time

| # | Change | Cold session, ts / wasm / downloader |
| --- | --- | --- |
| 0 | baseline | 9.69 / 11.86 / 12.53 |
| 1 | `preload` the transport config | 8.89 / 10.86 / 11.81 |
| 2 | `modulepreload` the shell and each variant's client | 6.70 / 6.70 / 11.84 |
| 3 | `preload` the worker, decoder and decoder WASM | 6.64 / 6.72 / **6.37** |

Cut 3 is the downloader's alone: its chain is page → consumer → downloader worker → decoder worker →
decoder glue → decoder WASM, each link found only once the previous one ran. A module worker has its
own module map, so a `modulepreload` there does nothing; the worker and decoder are `preload`ed as
scripts, which warms the HTTP cache the worker reads. `lab/harness/index.html` carries none
of the three cuts; the lab's [`downloader.html`](downloader.html) does.

## The first byte on a fill

**R1/R3/R4, 2026-09-20, `d65f959`.** The first frame of a 12-frame fill, with
[`first-byte.html`](first-byte.html), one rung per `?stage=`, cold only, seven rounds a delay, the
variants interleaved in every round against one server. `today` sets `openingAsk: false`: it is the page as
served before 2026-10-02, when the opening ask became the default.

```bash
RTTS=40,80,160 STAGES=today,no-r4,r3,r1,all NODE_PATH=$(npm root -g) node lab/page-open/run.mjs 7
```

| variant | what it is | `frame` | ms at 40 / 80 / 160 | `session` | `config` |
| --- | --- | ---: | --- | ---: | ---: |
| `today` | the load path, no opening ask | 14.57 | 718 / 1303 / 2467 | 8.36 | 4.35 |
| `no-r4` | minus the `preload` of `dist/session.js` | 15.73 | 792 / 1432 / 2681 | 9.54 | 4.36 |
| `r3` | `connect()` handed promises: the worker graph stops waiting for the config | 14.51 | 725 / 1295 / 2463 | 8.30 | 4.40 |
| `r1` | the opening fill rides the session URL (`?ask=fill:0-11`) | **13.44** | **677 / 1213 / 2289** | 8.28 | 4.42 |
| `all` | `r3` and `r1` together | 13.34 | 720 / 1219 / 2314 | 8.44 | 4.46 |

No variant moves `config` and only `no-r4` moves `session`, so their spread, **±0.2 round trips**, is the
fit's variant-to-variant noise; `run.mjs` kept no per-round range for this ladder. **Verdict: R1 −1.13 round
trips to the first frame, all of it between `session` and `frame`; R4 (already in cut 3) +1.16 when
removed; R3 −0.06, inside the noise** — cut 3 already preloads what un-gating would start early. A
device whose worker boot is slower than its dial would decide R3; this box is not one. Comparable
down the column only: a fill, a 40/80/160 fit and a loaded box make `today` unlike R2's downloader row.

## The dial before the config

**DL0, 2026-10-01, `5896c08`.** `inline` is `r1` with the transport URL written into the page
(`?wt=&hash=`) and no config fetch or preload. `dial0` opens a `WebTransport` in a head script and is
timed to `ready` only: **Chromium 141 neither clones nor transfers a `WebTransport`
(`DataCloneError`), so a session dialled in the page cannot reach the downloader's worker** — `dial0`
is a ceiling, not a shape the page can ship. A missing URL fails either rung.

```bash
RELAY_ARGS="--rate-kbit 100000 --queue-pkts 1000" RTTS=40,80,160 STAGES=today,r1,inline,dial0 \
  THROTTLE=4 NODE_PATH=$(npm root -g) node lab/page-open/run.mjs 9
```

Nine rounds in Williams order, a self-timed relay per visit, `VOID` visits dropped (31 and 21 of 108),
so a cell holds 3–9 rounds. 100 Mbit, because unshaped the relay was `VOID` in most visits
(`rig-limits.md` §6); comparable down these columns only.

| rung | `session` 1× | `frame` 1× | `session` 4× | `frame` 4× |
| --- | ---: | ---: | ---: | ---: |
| `today` | 6.93 | 13.39 | 6.13 | 12.41 |
| `r1` | 6.94 | 12.28 | 6.29 | 11.60 |
| `inline` | 5.99 | **11.04** | 5.67 | **10.87** |
| `dial0` | **3.92** | — | **3.96** | — |

**Verdict: the URL in the page is −1.24 round trips to the first frame at 1×, −0.73 at 4×, over
`r1`** (paired at 80 ms −51 ms, 4/4, and −31, 5/6; a tie at 40), less than the config's own ~2
because the preloaded worker graph lands about when the config did. **A head dial is ~2 more to the
session** (−167 ms at 80, every paired round) on this HTTP/1.1 page — the worker graph's boot,
which §The worker graph's boot prices on HTTP/2 and HTTP/3.

## The worker graph's boot

**BOOT, 2026-10-02, `89c8184`.** Four rungs on `inline`, built by [`boot.mjs`](boot.mjs), which
`run.mjs` calls; none moves a chunk through the page thread:

* `bundle` — the downloader worker and its transport as one esbuild file, preloaded where the worker was;
* `blob` — the worker's script carried in the page and started from a blob URL;
* `both` — the bundle carried in the page as a blob;
* `page` — `both` plus the consumer module inlined, so nothing is fetched between the HTML and the dial.

Every visit is held to two checks, each watched to fail on a mutant: the rung fetched none of what it
carries, and all 12 frames hash as the first `inline` visit's (359/359 bit-exact).

```bash
HOST=h2 RELAY_ARGS="--rate-kbit 100000 --queue-pkts 1000" RTTS=40,80,160 \
  STAGES=inline,dial0,bundle,blob,both,page THROTTLE=4 NODE_PATH=$(npm root -g) node lab/page-open/run.mjs 12
sudo HOST=dns RELAY_ARGS="--rate-kbit 100000 --queue-pkts 1000" RTTS=40,80,160 \
  STAGES=inline,dial0,bundle,both,page NODE_PATH=$(npm root -g) node lab/page-open/run.mjs 12
```

nginx on the deploy template over TLS and HTTP/2, 12 rounds Williams-ordered, 26 and 36 of 216
visits `VOID` (8–12 rounds a cell); the lab's HTTP/3 host (`HOST=dns`, `h3.test`, full Chromium),
55 and 44 of 180 `VOID` (3–11 paired rounds). The HTTP/3 host gzips HTML as nginx does; a run before
it did put the bundle pages 0.5–0.9 round trips late and was dropped.

| rung | HTTP/2 `session` 1× / 4× | HTTP/2 `frame` 1× / 4× | HTTP/3 `session` 1× / 4× | HTTP/3 `frame` 1× / 4× |
| --- | --- | --- | --- | --- |
| `inline` | 5.86 / 5.42 | 11.22 / 10.69 | 7.96 / 7.65 | 13.20 / 12.10 |
| `bundle` | 5.88 / 5.26 | 11.22 / 10.39 | 7.09 / 6.67 | 12.27 / 11.00 |
| `blob` | 5.99 / 5.25 | 11.08 / 10.32 | — | — |
| `both` | 5.89 / 5.15 | 11.10 / 10.36 | 5.83 / 5.31 | 11.00 / 9.91 |
| `page` | **4.84 / 4.58** | **10.08 / 9.60** | **4.73 / 4.48** | **9.94 / 8.67** |
| `dial0` | 4.98 / 4.93 | — | 4.97 / 4.67 | — |

**Verdict: on HTTP/2 only `page` moves round trips, −1.02 to the session and −1.14 to the first frame
at 1×, −0.84 and −1.09 at 4×** (at 80 ms −58 ms, 10/10, at 1×; a tie at 40 ms and 4×, where its
145 ms fixed cost eats the round trip). Over one connection the worker's script and its transport
land in the flight that brings `consumer.js`, so `bundle`, `blob` and `both` are within 0.13 of
`inline` at 1×; `bundle` and `both` save 32–70 ms of CPU at 4×, a constant, not a slope. **On the
HTTP/3 host every rung pays: `bundle` −0.9 to −1.1, `both` −2.1 to −2.3, `page` −3.2 to −3.4**, and
`page` reaches `dial0`'s slope — a reading of that host's interleaved slow start, not isolated, and
today's nginx serves no HTTP/3. No default changed; `consumer.js` then took `opts.worker`, the seam the
rungs need (removed 2026-12-09 with the consumer's own Worker, decision 1 of `docs/design/api-v0.md`).

| rung | bytes (gzip) | asks of a deployment |
| --- | --- | --- |
| `bundle` | worker + transport 33 130 (9 300) in one file | a build step; away from `decoder.js` the page names `decoderWorker` |
| `blob` | page 5 985 → 20 484 (2 379 → 7 087) | `worker-src blob:`; `transport` and `decoderWorker` as absolute URLs; the worker re-sent with every HTML |
| `both` | page → 39 092 (11 300) | the two above |
| `page` | page → 46 684 (13 469) | the two above, a CSP hash or nonce for the page's module, and a page templated from each client build |

The HTML lands at 2.94–3.01 round trips in every rung on both hosts.

## The push in a browser, at 4×

**PUSH, 2026-10-02, `fa694ee`.** Row 93's rungs with enough rounds that every cell keeps nine or so
after the drops: `today` (no opening ask), `r1` (the push at session open, `openingAsk`), `inline` (the
push plus the URL in the page).

```bash
RELAY_ARGS="--rate-kbit 100000 --queue-pkts 1000" RTTS=40,80,160 STAGES=today,r1,inline \
  THROTTLE=4 NODE_PATH=$(npm root -g) node lab/page-open/run.mjs 14
```

14 rounds Williams-ordered, 24 and 31 of 126 visits `VOID` (7–13 rounds a cell). The first frame
against `today` at 80 ms is the median difference and the rounds won.

| rung | `frame` 1× | `frame` 4× | `session` 1× | `session` 4× | at 80 ms, 1× / 4× |
| --- | ---: | ---: | ---: | ---: | --- |
| `today` | 13.18 | 12.41 | 6.91 | 6.05 | |
| `r1`, the push | 12.12 | **10.89** | 6.92 | 5.84 | −84, 9/13 · −77, 8/12 |
| `inline`, the push + the URL | **11.25** | **10.61** | 5.97 | 5.32 | −137, 9/13 · −130, 8/11 |

**Verdict: the push is −1.06 round trips to the first frame at 1× and −1.52 at 4×, the session
untouched; −1.9 and −1.8 with the URL inlined.** At 40 ms and 4× it wins 3 of 9 rounds. The leads by
predecessor agree in sign at 80 and 160 ms though most cells are `UNBALANCED` after the drops. On by
default since 2026-10-02 (`8f09e2c`). What a rebind re-applies is native:
`../../docs/transport/transport-conclusions.md` §3 (PUSH).

## Two servers, and the dial alone

`SERVERS=a=BIN,b=BIN` runs every variant against each server binary, interleaved inside each round,
each behind its own relay, and prints median [min–max] and the rounds each beat the first in;
`NETLOG=DIR` keeps Chrome's net log per visit for
[`../scripts/netlog_dial.py`](../scripts/netlog_dial.py). [`dial-blink.mjs`](dial-blink.mjs) is a
bare `new WebTransport` dial with a relay blackout at a chosen offset into it, or, at the offset
`swallow`, with exactly the server's first flight dropped (row 61). Both were built for
early SETTINGS, the server's SETTINGS at 0.5 RTT, and its numbers are
[`../../docs/ARCHITECTURE.md`](../../docs/ARCHITECTURE.md) §Early SETTINGS — the dial
this file counts as 3.0 round trips is 2.1 with it.

```bash
SERVERS=unpatched=/path/a,patched=/path/b ONLY=downloader NODE_PATH=$(npm root -g) node lab/page-open/run.mjs 8
SERVERS=unpatched=/path/a,patched=/path/b NODE_PATH=$(npm root -g) node lab/page-open/dial-blink.mjs 5
```

## Compression and cache headers

Landed in [`../../deploy/nginx/wt-pacs.conf.template`](../../deploy/nginx/wt-pacs.conf.template)
and asserted by `deploy/check_equivalence.sh`, **verified 2026-09-19 on a host nginx** with `--local`:
the eight harness paths answer as `dev-server.py` does, a module comes back gzipped, a hashed name
carries the immutable rule and the three isolation headers, each assertion watched to fail on a
mutated template. The built image is still unrun in a container.

| asset | bytes | gzip | flights of 12 KB |
| --- | ---: | ---: | --- |
| `transport_wasm_bg.wasm` | 342 573 | 130 813 | 5 → 4 |
| `openjphjs.wasm` | 299 948 | 95 754 | 5 → 4 |
| `openjphjs.js` | 58 074 | 14 788 | 3 → 2 |
| `transport_wasm.js` | 31 412 | 6 537 | 2 → 1 |
| `dist/session.js` | 15 342 | 4 698 | 2 → 1 |
| everything else (6 files) | 31 408 | 12 255 | 1 → 1 each |
| **total** | **778 757** | **264 845** | |

**Verdict: 2.9× fewer bytes and no round trip** — after the cuts the bundles are fetched beside the
dial, off the critical path. The immutable rule matches nothing yet (no build emits a hashed name);
the check probes it on a 404, because an `add_header` inside a `location` replaces the server's and
would silently drop cross-origin isolation.

### What an encoding costs on loopback

**ENC, 2026-09-27, `badcf76`, corrected `2426b8f`.** The downloader page (`?transport=wasm`, a
synthetic 300-frame series's metadata by `?meta=`) from nginx 1.24 over TLS and HTTP/2, each file
precompressed once (gzip `-6`, brotli `-q 11`, zstd `-19`) and served by its own server block only to
a client that lists the token. Before a run a request without the token must get the file, and every
visit must receive that variant's bytes; both checks were watched to fail. Headless Chromium 141 on
loopback, a fresh context a visit, the four variants rotated in every round, at 1× and 4×.

```bash
TRACE=0 NODE_PATH=$(npm root -g) node lab/page-open/enc.mjs 20   # the headline; without TRACE=0 the trace's milestones
```

Bytes: identity 814 393, gzip 259 850 (−68 %), br 213 000 (−74 %), zstd 228 665 (−72 %). Median ms
from navigation [range] and the rounds the variant beat identity in, n = 20:

| | identity | gzip | br | zstd |
| --- | ---: | ---: | ---: | ---: |
| first frame, 1× | 177 [163–214] | 181 [148–206] 11/20 | 185 [157–219] 7/20 | 175 [155–226] 10/20 |
| first frame, 4× | 530 [451–587] | 537 [442–614] 8/20 | 554 [479–690] 6/20 | 529 [454–644] 8/20 |
| decoder WASM's response end, 1× | 56 [44–63] | 59 [45–69] 7/20 | 67 [52–85] **3/20** | 60 [46–80] 6/20 |
| decoder WASM's response end, 4× | 127 [99–158] | 153 [107–189] **1/20** | 175 [113–192] **1/20** | 158 [102–204] 5/20 |
| network-service CPU a visit, 4× (10 ms ticks) | 80 | 80, more in 11/20 | 90, more in 16/20 | 80, more in 11/20 |

**Verdict: no encoding is resolvably later to the first frame on loopback, at 1× or 4×; one mode,
always on, is right on any link under ~200 Mbit/s, and gzip is enough** — within noise, 92 % of
brotli's saving; brotli leans latest and costs the network service the most CPU; zstd ties gzip but
Safari decodes it only from 26.3. At face value gzip breaks even at 700 Mbit/s and brotli at 206 at
4×. The cost that shows is the decoder WASM's arrival (+26 to +48 ms at 4×, cause not isolated) and
the network service's CPU; streaming compile still overlaps in every variant (n = 10, with the trace).
The template still gzips per request, whose server CPU is not measured; a deploy serving br or zstd
picks by `Accept-Encoding`, falling back to gzip and then the file. *Corrected 2026-09-27, before any
decision rested on it:* the first two batches served copies written seconds before the run, so every
decoder worker's fetch revalidated in the compressed variants only (brotli +44 / +35 ms, zstd +42 / +14 at
4×); an earlier version read that as nginx's behaviour. Each copy now carries its source's time.

## The first frame on a real host, with early SETTINGS

**PO1, 2026-09-24, `e7211d6`.** The downloader variant from nginx over TLS: `HOST=h1` and `HOST=h2`
invocations alternated round by round, and inside each, early SETTINGS on and off (`SERVERS=on=…,off=…`, the
second this tree without `[patch.crates-io]`). 7 rounds at `RTTS=40,80`, cold and warm. Each stage is
timed from the previous one; round trips are the slope from 40 to 80 ms, cold, HTTP/2:

| stage | lever on | lever off |
| --- | --: | --: |
| TCP + TLS + HTML | 3.0 | 3.0 |
| scripts | 0.45 | 0.9 |
| config | 0.9 | 1.05 |
| **dial** | **1.85** | **3.0** |
| frame | 6.5 | 6.2 |
| **first frame on screen** | **12.65** (720 ms at 40, 1 226 at 80) | **14.35** (738, 1 312) |

**Verdict: early SETTINGS takes a round trip off the dial in all eight cells** (−77 to −86 ms at 80, 7/7) and
the first frame keeps it (−63 to −83 ms, 6/7 or 7/7). **HTTP/2 takes the config's round trip**: on
HTTP/1.1 the config is 2.15 cold against 0.9, the first frame 1 325 ms at 80 against 1 226; warm they
tie (alternated, not interleaved). *Corrected 2026-09-27 (H2):* the config's second request, read
first as the page's `fetch()` missing the preload, was the harness's freshly written file; aged an
hour it is answered from cache in 0–8 ms, 8/8. *Corrected before it was published:* a first run left
`--ignore-certificate-errors` in place and put the dial at 3.95 round trips with the lever.

## The worker graph over HTTP/1.1 and HTTP/2

**H2, 2026-09-27, `bde3e52`.** [`h2.mjs`](h2.mjs) serves the downloader page from nginx on the deploy
template (gzip on) over each protocol, three pages each: `bare` (no hints), `today` (cuts 1–3), and
`module` (`bare` plus a `modulepreload` of the worker graph). Six variants rotated, n = 10, cold, each
visit checked against its protocol. The page's TCP crosses `link_impair.py` at 40 ms each way,
20 Mbit/s, `--tcp-rate shared`, not DevTools emulation, which reached neither the decoder workers'
`fetch()` nor connection setup. The WebTransport session is not shaped.

```bash
NODE_PATH=$(npm root -g) node lab/page-open/h2.mjs 10    # LINK=20,80 (Mbit/s, round trip ms)
```

ms from navigation, median [range], and the rounds each variant beat HTTP/1.1 `bare` in:

| | h1 bare | h2 bare | h1 today | h2 today | h1 module | h2 module |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| config | 453 | 451, 6/10 | 454 | **367** | 609, 0/10 | 455 |
| downloader worker's script asked | 454 | 454 | 270 | 268 | 267 | 266 |
| its transport import: queued for a socket | **89** [1–91] | **1**, 10/10 | 1 | 2 | 0 | 0 |
| its transport import ends | 729 | 640, 10/10 | 530 | 368 | 524 | 361 |
| decoder WASM asked | 815 | 747, 10/10 | 274 | 270 | 731 | 578 |
| decoder WASM ends | 942 | 873, 10/10 | 573 | 412 | 857 | 703 |
| **first frame** | **994** [970–1027] | **930** [919–947], 10/10 | 632 | **481** [459–492] | 905 | 763 |

**Verdict: the serving change needs the page change — HTTP/2 alone −64 ms (the socket wait), the hints
alone −362, both −513; frame 0 at 481 ms against 632 with the hints on HTTP/1.1**, where each preload
opens its own connection and pays 163 ms of TCP and TLS. A `modulepreload` of the graph recovers the
module hops but not the decoder's glue or WASM. Not recorded: request priorities; the graph here is
smaller than a viewer's.

## The static plane

**S40, 2026-09-26, `c367f5e`.** `HOST=dns` puts every host behind a name: [`stub_dns.py`](stub_dns.py)
is the browser's resolver, answering one round trip after each query, and [`h3-host/`](h3-host/) is
the deploy template's static host (paths, isolation headers, gzip) on quic-go, HTTP/2 and HTTP/3 on
one port, **no Alt-Svc** — a cold browser finds HTTP/3 only through an HTTPS record. Downloader page,
cold, five variants interleaved, 7 rounds.

```bash
sudo HOST=dns RTTS=40,80,160 NODE_PATH=$(npm root -g) node lab/page-open/run.mjs 7
```

| variant | page | transport | config | dial | session | frame |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| `h2` — today's shape | `static.test`, HTTP/2 | same host, its own port | 6.03 | 5.01 | 11.04 | 17.39 |
| `h2+wt-ip` | same | an IP literal: no lookup | 6.00 | **4.04** | 10.04 | 16.33 |
| `h2+wt-host` | same | a second hostname | 6.01 | 5.03 | 11.04 | 17.34 |
| `h2+wt-hint` | same, `<link rel=dns-prefetch>` to the transport's origin | the second hostname | 6.05 | **4.02** | 10.07 | 16.40 |
| `h3` | `h3.test`, HTTPS record `alpn=h3` | same host, its own port | **5.00** | 5.05 | 10.05 | 16.33 |

Round trips, cumulative from navigation except `dial` (config → session).

**Verdict: an HTTPS record takes a round trip off every milestone** (TLS 7/7 at every delay, −1.06 to
the first frame); **the transport at the page's host on its own port pays a lookup after the config,
as a second hostname does, and a `dns-prefetch` naming its origin, port included, removes it** (the
dial −41 to −160 ms, 7/7). Chromium's host cache is keyed by port and a dial asks for
`_port._https.host`. Two traps, each run broken: only full Chromium, unproxied (`no_proxy` for
`.test`), asks for HTTPS records; and QUIC from an unknown root needs
`--origin-to-force-quic-on=h3.test:9`, a port nobody visits. *Corrected 2026-10-02 (BOOT):* `h3-host`
gzipped scripts but not HTML; these ~3.5 KB pages fit the first flight either way. **Not measured:**
the record with the hint together; the transport on UDP 443; a real resolver; nginx's own HTTP/3.

**On the release's nginx** (2026-12-23): `NGINX_ROOTFS=DIR` serves the page from the web image's base
(`deploy/Containerfile`'s `nginx:1.29-alpine` digest, its amd64 layers unpacked into DIR) on the deploy template, with six
arms in place of S40's five, the transport on UDP 443 among them; protocol, results and the commands:
[`../../docs/transport/evidence/first-visit-round-trips.md`](../../docs/transport/evidence/first-visit-round-trips.md).
`TUN=1` (with `NGINX_ROOTFS`, a `--rate-kbit` in `RELAY_ARGS`, inside `unshare -n`) moves that rig onto `link_impair.py
--tun`: per visit, a relay whose server namespace runs nginx (its TCP on CUBIC through `lab/stream-shape/tcp_cc.c`, built with
`musl-gcc`) and the server, so HTTP/2 pays its own slow start; four arms, `today` and `h3-record` with and without the
decoder WASM's preload. Same page, §Re-run. `VIEWER=1` opens the product viewer there instead, `today` against `h3-record`,
through its lab hook (`viewer-*`) and as a reader opens it (`reader-*`: no lab parameter, frame 0 and the fill read from the
viewer's bar); the hook adds three round trips before the config (same page, §On the product viewer).
`VIEWER=port` (with `PORT_BASE=4432`) keeps the reader's page on HTTP/2 and moves the transport instead: on 4433, on 4433
with a `dns-prefetch` to it in the viewer's HTML, and on UDP 443 of the page's name; the dial is read in the downloader's
worker and each visit's resolver questions go to its row (same page, §The port's lookup).

### The order the page's files leave in

**PORD, 2026-10-01, `37d2af7`.** Does a config asked after a large file land with its last byte? The
`+meta` variants add a synthetic series's metadata of ~120 KB gzipped ([`metadata.mjs`](metadata.mjs)):
`+meta` through the page's own `?meta=` preload, `+meta-first` through `meta-first.html`, which parses
a static preload one line ahead of the config's. `h2` crosses the relay's TCP plane, `h3` its UDP
plane with the host's own QUIC congestion control. 12 rounds, 61 of 180 visits `VOID`.

```bash
sudo HOST=dns RTTS=40,80,160 ONLY=h3,h2+meta,h2+meta-first,h3+meta,h3+meta-first NODE_PATH=$(npm root -g) node lab/page-open/run.mjs 12
```

| variant | config ms at 40 / 80 / 160 | metadata ms at 80 | `config` slope | `session` slope |
| --- | --- | --- | ---: | ---: |
| `h3` (no metadata) | 230 / 375 / 689 | — | 3.84 | 8.97 |
| `h3+meta` | 199 / 355 / 679 | 570 | 3.91 | 9.27 |
| `h3+meta-first` | 212 / 364 / 676 | 581 | 3.85 | 9.18 |
| `h2+meta` | 238 / 437 / 833 | 467 | 4.92 | 9.96 |
| `h2+meta-first` | 242 / 436 / 839 | 458 | 4.90 | 9.97 |

**Verdict: zero round trips — the config lands first in every visit on both protocols (112/112),
whichever was asked first.** A script-made preload leaves after every parsed one (the metadata asked
3–33 ms after the config, 63/63); the HTTP/3 host interleaves its streams. The metadata costs the dial
instead (+7 / +29 ms to `h3`'s session at 80 / 160). A server that sends in request order is where
order would matter.

## Cold round trips by codec

**COLDRTT, 2026-10-07, `cc47988`.** Navigation to the first *exact* frame on 100–300 ms links, an
HTJ2K series against an AV1 one, whose decoder module loaded only once the first payload had landed.
[`codec.html`](codec.html) opens the downloader with `?codec=`, an earlier `client/downloader` by
`?tree=` and the AV1 decoder's files preloaded by `?pre=1`; [`coldrtt.mjs`](coldrtt.mjs) runs the
variants interleaved against the deploy template's nginx (TLS, HTTP/2, gzip) behind a 100 Mbit relay.
Every variant is one 64×48 source — the writer's golden g10 and g12, regenerated and checked against
their `.sha256` by [`coldrtt_frames.py`](coldrtt_frames.py), coded as plain AV1 payloads and as HTJ2K
in the served profile — so the frame is one flight, and frame 0 must hash to the source's checksum
or the visit fails (watched to fail on a wrong checksum, every variant).

```bash
LD_LIBRARY_PATH=lab/.openjph-build/install/lib python3 lab/page-open/coldrtt_frames.py \
  lab/.openjph-build/install/bin/ojph_compress /tmp/coldrtt     # gen_htj2k_fixtures.sh builds the encoder; numpy
BEFORE=aeb038e RTTS=100,200,300 ROWS=a.json NODE_PATH=$(npm root -g) node lab/page-open/coldrtt.mjs /tmp/coldrtt 10
BEFORE=aeb038e RTTS=100,200,300 FIRST_ROUND=10 PRIOR=a.json NODE_PATH=$(npm root -g) node lab/page-open/coldrtt.mjs /tmp/coldrtt 14
BEFORE=aeb038e INIT=151c1d9 RTTS=0,40,100 NODE_PATH=$(npm root -g) node lab/page-open/coldrtt.mjs /tmp/coldrtt 10   # and RTTS=10,20
```

**The serial chain before.** HTJ2K's decoder glue and WASM are preloaded by the page and loaded by
each decoder at start, beside the dial. An AV1 decoder imported its module on the first payload:
WebCodecs is `av1-webcodecs.js` and its `av1-probe.js`, two hops; dav1d is `av1-dav1d.js`,
`wasm-glue.js`, the glue, then 238 KB of gzipped WASM — four hops and the WASM's slow start, all
after the frame's bytes were in hand. `-after` is today's client: the decoder imports both modules
and fetches dav1d's glue and WASM at start, and compiles on first use. `-pre` adds the page's
`preload` of the seven AV1 modules, the glue and the WASM.

Round trips to the frame are the slope over 100/200/300 ms; ms at 300 ms are median [range]; the
rounds a variant beat its path's `-before` in, of the rounds both kept. 24 rounds Williams-ordered,
15–22 visits kept a cell after the relay's `VOID`s, 0 failed, every frame exact:

| variant | cold frame | at 300 ms | won | warm frame | cold session |
| --- | ---: | ---: | --- | ---: | ---: |
| `htj2k` | **7.99** | 2 530 [2 500–2 556] | | 5.96 | 7.00 |
| WebCodecs `-before` | 10.02 | 3 139 [3 113–3 146] | | 5.99 | 7.00 |
| WebCodecs `-after` | 8.98 | 2 840 [2 830–3 073] | 33/33 | 5.95 | 7.01 |
| WebCodecs `-pre` | **7.98** | 2 551 [2 536–2 626] | 36/36 | 5.96 | 6.99 |
| dav1d `-before` | 11.93 | 3 777 [3 762–3 802] | | 5.94 | 6.94 |
| dav1d `-after` | 8.96 | 2 856 [2 841–2 900] | 29/29 | 5.98 | 6.97 |
| dav1d `-pre` | **7.96** | 2 571 [2 549–2 590] | 38/38 | 5.94 | 6.96 |

**Verdict: the AV1 decoder's load was 2.0 serial round trips through WebCodecs and 3.9 through
dav1d-WASM, all after the first payload; fetched at the decoder's start it is −1.0 and −3.0 (every
paired round at 100–300 ms), and with the page's preloads AV1 reaches HTJ2K's 8.0.** Warm, nothing
moves (5.9–6.0 round trips in every variant): the HTTP cache already held what the cold page waited
for. The preloads cost the session +27 to +41 ms, a constant (its slope unchanged), and won 0 of 74
pairs to it — bytes on the page's connection while it dials, paid back by the first frame from
100 ms.

**On a short link.** The same variants at 0, 10, 20 and 40 ms (n = 4–10 paired a cell): `-after`
against `-before`, cold, median ms to the frame —

| path | 0 ms | 10 ms | 20 ms | 40 ms |
| --- | --- | --- | --- | --- |
| WebCodecs | +67, 0/10 | +26, 1/6 | +9, 3/6 | −20, 6/8 |
| dav1d | +15, 2/9 | −25, 3/4 | −67, 8/8 | −129, 8/8 |

Warm, +33 to +36 ms at 0 ms and a tie from 20 ms. The cost is the dav1d WASM's 238 KB arriving
while the first frame does; a WebCodecs payload that probes exact never uses it (it is the fallback).
Config and session are unmoved at every delay. A variant that initialised dav1d at start
(`-init`, `151c1d9`) saved less — 10.56 round trips over 0–100 ms on the dav1d path against
`-after`'s 8.28, 1.29 against 1.55 through WebCodecs — and cost the same at 0 ms; it was replaced.
**Not built** (*the depth hint was built since: §A depth hint below*): a depth hint in the decoder config that would skip dav1d's WASM on a ≤ 10-bit series;
one bundle per worker, which the `-pre` preloads make unnecessary here (every hop already starts at
the HTML). **Not measured:** a large first frame, 4× CPU, HTTP/3, a real phone.

### A depth hint

**COLDRTT's hint, 2026-10-28.** *Protocol, predictions and rule committed before any timed run.* The cost is
still there on `claude/av1-unified-mainbase` (`ea581ac`): `client/viewer/head.js` preloads `dav1d.js` and
`dav1d.wasm` for every AV1 series and `av1.js`'s `init` fetches them again, whatever the depth; open PRs #136
(transport) and #138 (decode order) do not touch either line.

**The hint.** The series' metadata (`/series/metadata`, which the page already fetches before the decoders
start, so no round trip) carries `depth`, the payload header's depth of the top stream, written by
`ingest.py`'s `metadata`. At `depth` ≤ 10 the page and each decoder run WebCodecs' probe of `g{depth}` first
and preload or fetch dav1d's glue and WASM only if it fails; a payload WebCodecs then fails on still loads
dav1d on demand. A series without `depth` (every one ingested before) loads both as today.

**Arms.** [`codec.html`](codec.html) `?pre=1` is the product page's preloads (`head.js`); `?hint=1` adds the
hint. `wc-pre` (A, hint off), `wc-pre2` (A′, the same page again) and `wc-hint` (B), the g10 series (10-bit
grey, WebCodecs on Chromium), Williams-ordered in each round, 8 rounds, at 10 and then 40 ms, cold profile
(a fresh one a visit) and warm, headless Chromium, 100 Mbit relay, the dav1d build `client/decode/wasm/build`
makes, every frame 0 checked against the source's checksum:

```bash
BEFORE=aeb038e ONLY=wc-pre,wc-pre2,wc-hint RTTS=10,40 ROWS=hint.json NODE_PATH=$(npm root -g) \
  node lab/page-open/coldrtt.mjs /tmp/coldrtt 8
# then FIRST_ROUND=8 PRIOR=hint.json ROWS=hint2.json …, 8 more, until every cell keeps ≥ 7 rounds
```

Each visit records whether `dav1d.wasm` was asked for (the page's or a decoder's request): every A and A′
visit must ask, no B visit may.

**What is quoted: latency** — ms from navigation to the first exact frame, cold, as the paired B − A and
A′ − A per round, median, and the rounds B was earlier in.

**Predictions.** At 10 ms B − A is −15 to −40 ms (row 79's +26 ms was this WASM beside the frame) and B is
earlier in ≥ 6 of 8 rounds; at 40 ms −10 to −60 ms (more of the WASM's slow start overlaps the frame);
warm a tie (the cache holds the WASM); the session and config unmoved.

**The rule.** A cell is `VOID` — decides nothing — when |median A′ − A| > 10 ms or fewer than 7 rounds kept
after the relay's `VOID`s. Otherwise B **wins** a cell when the median B − A < −10 ms and B is earlier in
≥ 80 % of the rounds kept, **loses** with the same thresholds the other way, and **ties** otherwise. The hint
goes on by default only if it wins at least one cold cell and loses none, and the fallback test (below)
passes with its mutations caught; otherwise it stays behind the metadata key's absence, as a flag.

**The fallback.** `av1.test.mjs`: a ≤ 10-bit series whose probe fails fetches the WASM at `init` and
decodes through dav1d; one whose probe passes never fetches it.

**Where the host saturates.** Not measured here past one visit at a time on one 4-core container; the relay
voids a visit it was late for. Nothing is claimed for Firefox (its probe of `g10` and `g8` fails, so it
loads the WASM as today, a probe later — not timed), a large first frame, 4× CPU or a device.

**Run 2026-10-28, `34417ca` + the rig's `7f4a749`**, headless Chromium 153, 16 rounds (8, then the 8 the rule's
top-up asks for: the 10 ms cell had kept 6), 7 of 96 relays `VOID` and dropped, 0 failed, every frame 0 exact;
`dav1d.wasm` asked in every A and A′ visit (58 cold, 58 warm) and in none of B's (31, 31). The frames are the golden g10
payload and its `.sha256` copied as `coldrtt_frames.py` copies them (its HTJ2K half needs an encoder this
container lacks; no HTJ2K arm ran). Rows: [`rows-coldrtt-hint.json`](rows-coldrtt-hint.json). Cold, ms to
the first exact frame, median [range], and paired against A: rounds earlier / paired, median difference —

| RTT | A `wc-pre` | A′ − A | B `wc-hint` | B − A | cell |
| --- | ---: | ---: | ---: | ---: | --- |
| 10 ms | 262 [220–305] | 4/12, +4 | 225 [188–256] | 13/13, **−41** | B wins |
| 40 ms | 417 [393–448] | 6/14, +8 | 393 [382–419] | 12/14, **−24** | B wins |

Warm, B − A −10.4 (12/13) at 10 ms and −7 (9/14) at 40, A′ − A +5 and +3: by the rule's thresholds a B win at
10 ms and a tie at 40 (*corrected:* first written as two ties; −10.4 is past the −10 threshold). The spread, cold:
per round A′ − A runs −22 to +39 ms at 10 and −40 to +26 at 40 (SD ≈ 20); a bootstrap 95 % interval of the median
B − A is −48 to −25 ms at 10 and −35 to −3 at 40; B − A′ is −44 (15/15) and −15 (13/14). The 40 ms win holds, its
size is loose.

**Verdict: the hint wins both cold cells and loses none, so it is on by default** — ingest writes `depth`,
the viewer passes it, a series ingested before keeps today's loads. The predictions: 40 ms inside its
−10 to −60; 10 ms just past its −15 to −40; warm a tie at 40 ms, and at 10 ms a win the prediction missed. The fallback test holds with 4/4
mutations caught (the fetch on a failed probe dropped, the hint ignored, the fetch made on a pass, the probe
of the wrong layout). After the first 8 rounds the 10 ms cell was `VOID` (A′ − A +23, 6 kept) and the 40 ms
one already won (−26, 6/7); the top-up is the rule's, not a second look chosen after the fact. **Not
measured:** Firefox, a series whose probe fails (dav1d then loads as before the hint, a probe later), the
product page itself (`codec.html` mirrors `head.js`'s preloads), HTTP/3, 4× CPU, a device, and a series whose
first layout is not `g{depth}` — the hint probes `g10` for an RCT colour series' `c10` and `g8` for a 4:2:0 grey's
`g8f`, and not a split's low `g8`: a wrong guess changes only whether the WASM is fetched ahead, never the decoder.
*The hint's product code (`av1.js`, `head.js`, `viewer.js`, `ingest.py`) stays on `claude/coldrtt-hint` (PR 208): the
owner's decision in `docs/av1/queue.md` row 79 is open, so the unified client does not carry it (MERGE-A-CLIENT).*

## The WASM client's load

**WASMLOAD, queue row 279, [`../../docs/CLIENTS.md`](../../docs/CLIENTS.md) W10 and W11.** *Protocol and rule
committed before any timed run.* Does the WASM client cost a page its open, and does its `console_error` default
cost bytes or compile time worth dropping?

**The page open.** `run.mjs`'s default variants, two pages on each client:

* `downloader`, `downloader-wasm` — [`downloader.html`](downloader.html); `?transport=wasm` preloads the WASM
  client's adapter, glue and `.wasm` beside cut 3's preloads, the shape row 277 (WASMSELECT) gives the product page;
* `viewer`, `viewer-wasm` — the product page at `/`, a fill of the whole series. The page cannot yet select the
  WASM client (W1, row 277 is building it), so `viewer-wasm` picks it through the page's lab hook,
  `?opts={"transport":"/client/transport/wasm/session-adapter.js"}`, with nothing preloaded (W2 as it stands); the
  TS arm carries `?opts={}`, so both pay the hook's import of `lab/viewer/levers.js` before the metadata.

Every visit is checked, each check watched to fail: a `-wasm` variant fetched `transport_wasm_bg.wasm` and a TS one
never did; on the product page all 12 frames arrived, none failed, and each hashes as the first visit's did.

```bash
RELAY_ARGS="--rate-kbit 100000 --queue-pkts 1000" RTTS=40,80,160 ROWS=r1.json \
  NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/page-open/run.mjs 12
RELAY_ARGS="--rate-kbit 100000 --queue-pkts 1000" RTTS=40,80,160 ROWS=r4.json THROTTLE=4 \
  NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/page-open/run.mjs 12
```

12 rounds, the four variants Williams-ordered in each, at 1× and then at 4× (the throttles are two runs, not
interleaved with each other; nothing is compared across them). The dev host: HTTP/1.1, plaintext, **no gzip**, so
the WASM client crosses the link at 247 KB where the image's nginx would send 106 KB. 100 Mbit, as DL0, BOOT and
PUSH ran. Cold and warm profile. Off core 3, where other rows' builds may run at nice 19.

**What is quoted: latency.** `frame` is ms from navigation to frame 0 in the page; on the product page `fill` is to
the last of the 12. Each as the slope over 40/80/160 ms (round trips) and as the paired wasm − ts at each delay.

**The console_error default.** The product build (`client/transport/wasm/build.sh`) against the same with
`-- --no-default-features`, both through wasm-pack 0.15.0 and binaryen `version_117`: bytes, and
`WebAssembly.compile` in Node 22's V8, a fresh process a sample, 30 rounds interleaved. The bytes were counted at
the build, before this rule; they are not timed.

```bash
node lab/page-open/wasm-compile.mjs 30 product=client/transport/wasm/pkg no-console-error=DIR
```

**The rule.** For each page, profile and throttle, on `frame` (and on `fill` on the product page), the WASM client
**costs round trips** when its slope exceeds TS's by 0.5 or more (the fit's variant-to-variant noise was ±0.2,
§The first byte on a fill), and **costs a fixed time** when its paired difference at 40 ms has one sign in at least
80 % of the rounds kept and at least 8 of them; otherwise it **ties**. The same thresholds the other way are a saving.
`console_error` is **worth dropping** if it saves a 12 KB flight gzipped or its compile time differs by 10 % or more
in at least 80 % of the rounds; otherwise it stays.

**Where the host saturates.** A relay that could not keep time voids its visit (§6 of
[`../../docs/rig-limits.md`](../../docs/rig-limits.md)); the void count is reported per run and nothing is claimed
for a cell left with fewer than 8 paired rounds. Nothing is claimed for a link faster than 100 Mbit, a delay
under 40 ms, gzip, HTTP/2, the image, or a device.

**Run 2026-10-16, `8a0ac2bd`**, 21:26–21:58 UTC, one pilot round per throttle dropped. 24 and 29 of 144 visits'
relays `VOID` at 1× and 4×, 0 failed; all 144 kept product-page visits bit-exact, every frame. A build of another row
ran on core 3 at nice 19 during the run. `frame` and `fill` round trips, and the paired wasm − ts in ms at 40 / 80 /
160 with the rounds the WASM client was later in:

| page | profile | × | `frame` ts → wasm | wasm − ts, `frame` | `fill` ts → wasm |
| --- | --- | --- | --- | --- | --- |
| product | cold | 1 | 16.94 → **23.01** | +286 6/6 · +513 9/9 · +982 9/9 | 19.91 → **25.81** |
| | warm | 1 | 10.63 → 10.65 | +24 3/6 · +48 9/9 · +15 6/9 | 13.49 → 13.32 |
| | cold | 4 | 16.94 → **22.81** | +226 5/5 · +501 9/9 · +959 11/11 | 19.89 → **25.06** |
| | warm | 4 | 10.09 → 9.89 | +73 4/5 · +99 9/9 · +119 10/11 | 12.78 → 12.88 |
| downloader, preloaded | cold | 1 | 14.18 → 14.13 | **+42 9/9** · +19 9/9 · +27 8/8 | — |
| | warm | 1 | 12.97 → 13.07 | +45 7/9 · +31 9/9 · +54 8/8 | — |
| | cold | 4 | 13.82 → 13.93 | +73 6/7 · +86 6/6 · +61 7/8 | — |
| | warm | 4 | 12.75 → 12.20 | +68 6/7 · +164 6/6 · +59 7/8 | — |

**Verdict by the rule.** Claimed: **on the downloader page, preloaded, cold at 1×, the WASM client costs a fixed
+42 ms to the first frame (9/9) and no round trip** (−0.05); +46 ms to the session. Warm at 1× it ties (7 of 9 rounds
is under 80 %). Every other cell rests on a 40 ms delay left with 5–7 pairs, so the rule claims nothing there,
including the product page's: the 40 ms visits voided most. **Outside the rule**, over 80 and 160 ms alone, where
every cell holds 9–11 pairs: on the product page as it stands, with nothing preloaded and nothing gzipped, **the WASM
client costs a cold open 5.9 round trips to the first frame at 1× and 5.7 at 4×**, later in all 38 pairs; the
adapter, glue and `.wasm` are found one after another in the worker, and 247 KB leave in slow start. Warm, it costs
no round trip, +15 to +119 ms. The preloaded page shows what is left once the fetches start at the HTML: no round
trip, a fixed 20–160 ms. Row 277's selection (draft #98) preloads the WASM client once the transport file lands,
about 4 round trips into the page rather than at the HTML: not measured, and between the two. (*Corrected 2026-10-19:* the
page's HTML preloads it now, as the preloaded page above does.) The TS default keeps
the HTML's preload (*corrected 2026-10-17*: #99 had moved it after the transport file too; the owner ruled it back).

**`console_error` stays.** Without it the `.wasm` is 244 662 B against 247 214 (105 209 against 106 296 with
`gzip -6`) and the glue 32 682 against 33 577: 1.1 KB gzipped of a 12 KB flight. `WebAssembly.compile` takes 1.83 ms
[1.48–4.50] with it and 1.77 [1.44–6.01] without, faster in 20 of 30 rounds: 3 %. Node's V8 compiles the functions
lazily, so that is the decode and validation; the functions' compile on first call is inside the fixed cost above.
**Not measured:** the linear memory's peak; the image (gzip, HTTP/2); #98's WASM preload.

## The page without the transport file

**2026-10-19, [`../../docs/ARCHITECTURE.md`](../../docs/ARCHITECTURE.md) §A page with nothing to follow.** *Protocol
and rule committed before any timed run.* A deployment whose certificate the browser trusts now serves a page that
dials its own host and reads no transport file. The claim to test: **that page opens no slower than the one reading
the file** — the file was preloaded beside the metadata, so in theory it cost no round trip.

**The page open.** `OWN_HOST=1` swaps `run.mjs`'s variants for two renderings of the product page, TS, written by
`client/viewer/page.sh` into this directory for the run and removed after it, an hour old as every file a visit
fetches:

* `viewer-file` — `--transport-file /wt/dev-transport.json`: the file preloaded and read, its hash pinned;
* `viewer-own-host` — `--wt-port` the relay's port: `https://127.0.0.1:PORT/`, nothing pinned, nothing read.

Both are opened with the lab hook's `?opts={}&post=…&origin=navigation`, so both pay the import of
`lab/viewer/levers.js`, and under the same browser flags: the server's certificate trusted by its key and QUIC forced
to the relay's origin, so the file's page dials by its pin and the other's by that trust. A visit fails if
`viewer-own-host` asks for the file or `viewer-file` does not.

```bash
OWN_HOST=1 RELAY_ARGS="--rate-kbit 100000 --queue-pkts 1000" RTTS=40,80,160 ROWS=own.json \
  NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/page-open/run.mjs 12
```

12 rounds, the two variants Williams-ordered in each, cold and warm profile, 1× only. The dev host: HTTP/1.1,
plaintext, no gzip. 100 Mbit, as WASMLOAD ran. Off core 3.

**What is quoted: latency.** `frame` is ms from navigation to frame 0 in the page and `fill` to the last of the 12,
each as the slope over 40/80/160 ms (round trips) and as the paired own-host − file at each delay.

**The rule** (WASMLOAD's). On `frame` and on `fill`, per profile, the page without the file **costs round trips**
when its slope exceeds the file's by 0.5 or more, and **costs a fixed time** when its paired difference at 40 ms has
one sign in at least 80 % of the rounds kept and at least 8 of them; the same thresholds the other way are a
**saving**; otherwise it **ties**. The claim holds where neither cost is found.

**Where the host saturates.** A relay that could not keep time voids its visit (§6 of
[`../../docs/rig-limits.md`](../../docs/rig-limits.md)); the void count is reported and nothing is claimed for a cell
left with fewer than 8 paired rounds. Nothing is claimed for a link faster than 100 Mbit, a delay under 40 ms, gzip,
HTTP/2, the image, a device, or a CA-issued certificate, whose chain the browser verifies where this rig's trust by
key does not.

**Run 1, 2026-10-19, `cf75ba64`**, 16:54–17:01 UTC, a 4-core cloud container, nothing else running. **The host
saturated: 45 of 72 visits' relays `VOID`** (16, 12 and 17 of 24 at 40, 80 and 160 ms), so 2, 3 and 0 rounds are
paired and **the rule claims nothing**. 0 failed; all 144 visits bit-exact, every frame. Outside the rule, from the
medians of the visits kept: cold, `frame` 17.08 round trips with the file and 16.95 without, `fill` 19.25 and 19.68;
warm, `frame` 10.71 and 9.95, `fill` 13.71 and 12.55; the file itself landed 3.9 round trips in, cold and warm.

**Run 2, registered after run 1 and before it ran.** The same, with `RELAY_CPU=3`: each relay alone on core 3, which
the browser, the server and the static host (`taskset -c 0-2`) never take, so the decoders cannot preempt it. Same
rule, same thresholds.

```bash
OWN_HOST=1 RELAY_CPU=3 RELAY_ARGS="--rate-kbit 100000 --queue-pkts 1000" RTTS=40,80,160 ROWS=own2.json \
  NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/page-open/run.mjs 12
```

**Run 2, 2026-10-19, `3522788e`**, 17:02–17:09 UTC, the same container. **Saturated again: 39 of 72 visits `VOID`**
(8, 16 and 15 of 24), the relay late on a core nothing else ran on, so the lateness is this host's, not the page's
threads'. 4, 0 and 1 rounds paired: **the rule claims nothing.** 0 failed; all 144 visits bit-exact. Outside the rule:
cold, `frame` 17.07 round trips with the file and 17.26 without, `fill` 19.85 and 19.93; warm, `frame` 11.09 and
9.89, `fill` 13.75 and 12.55.

**Verdict: not measured.** On this host the relay keeps time in about four visits of ten at any delay, and the claim
rests on none of them. What the kept visits show, below the rule, is no cold difference past 0.43 round trips either
way in two runs, and a warm page without the file earlier by 0.8–1.2 round trips to its first frame in both,
unconfirmed and not explained here. The protocol stands for a host whose relay keeps time.

## What this rig does not decide

The round trips are the container's userspace relay, not `netem` and not a real path; the
calibration `rig-limits.md` §3 still owes applies to every number here. The browser is headless
Chromium on loopback, so nothing here is a phone, and the fixed costs in the fit (47–160 ms) are
this box's CPU. The first table measures a single frame; the ladder measures the first frame of a
12-frame fill and stops there, so nothing here says what a fill costs to *finish*.
