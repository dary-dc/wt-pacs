# The dial before the metadata: a link that carries what the dial needs

**The question.** A click in the list opens `/?series=<id>`; the page then fetches the series' metadata and transport
file (one round trip, both sent `no-cache`) and only then dials. If the link carries the few numbers the dial needs,
does the page dial a round trip sooner, and does the first frame follow? Recommended by the study of the open from the
list (`claude/work-ledger:docs/queue/OPEN-FROM-LIST.md` §4, R3, *theory*, 2026-12-04), built and timed here.

## 1. What is built (2026-12-04, `claude/open-dial-first`)

A **dialling link** is an AV1 view's link with six more fields (`client/viewer/dial-link.js`):

| field | is | used for |
| --- | --- | --- |
| `port` | the transport's port on the page's own host | the session URL `https://<page host>:<port>/id/<id's bytes in hex>` |
| `n` | `frameCount` | the first want, the frame store |
| `size` | `width`x`height` | the memory window (`memoryWindow`) |
| `bits` | `bitsStored` | the memory window |
| `lossy` | `q.g.depth`, and `.bitsStored` under a depth cut | the groups, the cache's identity |
| `fp` | `sourceFingerprint` | the cache's identity |

About 70 bytes (`&port=4433&n=96&size=2457x1890&bits=12&lossy=8.8.10.12&fp=` and 16 hex). With them `head.js`
preloads the AV1 decoder at once and `viewer.js` starts the downloader and dials (`View.dial`) without awaiting the
metadata or the series' transport file; `head.js` still fetches both, side by side, and the view worker joins that
downloader once the view exists. When both have landed, the link is checked against them (`checkDial`) before
anything is drawn: the session URL it dialled must be the transport file's `wt_url`, with no `cert_sha256`, and every
metadata field the dial used must be the metadata's. A link that fails is refused by name ("open the series from the
list again") and its downloader is ended.

* **Only AV1 views.** A view carries no frame digests, so nothing the decoders check is owed after the dial. An exact
  series' digests (16 hex a frame) cannot ride a link; the exact and level deliveries keep today's open.
* **Only a trusted certificate.** The own-host dial pins no hash. `list.js` writes the fields only where
  `/wt/dev-transport.json` names the page's own host with no `cert_sha256`, as the deploy does with a supplied
  certificate. **The development host** pins its certificate by hash, so its list writes today's links and its pages open
  as before.
* **Only the TypeScript client.** A dialling page loads its client before the transport file lands, so it loads `ts`
  whatever the file names (`head.js`). *Added 2026-12-05* (the 12-07 release's review, B1: a host started with `CLIENT=wasm`
  and a supplied certificate got dialling links that loaded the TypeScript client): `list.js` writes the fields only where
  the file names `ts` or no client (`dialPort`), and the check refuses by name a link whose file names a client other than
  the one it dialled with, a link kept across a `CLIENT` switch. Probed in headless Chromium with no series server (the
  fix's probe and its rows are on the work ledger, *measured*): a file naming `wasm` now refuses the dialling link,
  `refused: the link dials with client ts, the transport file names "wasm"`; a file naming `ts` dials as before.
* **Old links still work.** A link without the fields is today's open; a link with some of them is refused by name.
* **The cache's identity** is now written with its objects' keys in a fixed order, so the link's `lossy` and the
  metadata's key the same cache; a view's frames kept under the old order are dropped once.
* **Stale, and how it is found.** A re-ingested series with the same id changes `fp` (and often `n`): the check refuses
  before frame 0 is shown. A series moved to another port is found by the transport file. The port is the one field
  the metadata cannot check, so the link's URL is compared with the file's `wt_url`, whether the old port is
  refused, silent or another server's. *Corrected 2026-12-04* (the review's B1): this line first read "answers the
  dial with nothing; the re-dial reads the series' transport file as today". It held for no port. *Corrected again
  2026-12-04* (the second review's N2): the first correction said it held for a silent port after the 5 s dial deadline,
  but in Chromium a silent port failed at 4.3 s with `Opening handshake failed`, which is not a `DialTimeoutError`, so it
  was not re-dialled either (*measured*, loopback). A refused port, the usual case, failed the first dial at once with
  `connect: …`, because `firstDial` retries only a timeout (*changed 2026-12-27*: a first dial unanswered is now dialled until it opens, and the page says "server full or out of reach, dialling again", [`../../transport/evidence/admission.md`](../../transport/evidence/admission.md) §2026-12-27). `lab/page-open/stale-port.mjs` opens a link to a refused port in headless
  Chromium: at `1693b4b1d` the page said `connect: the downloader failed to start`, and with the check it says
  `refused: the link dials https://127.0.0.1:4999/…, the transport file names "https://127.0.0.1:4433/…": open the
  series from the list again`. What the link does not carry (window, rescale, the exact series' name) comes from the
  metadata, fresh, as today.
* **What a stale link leaves on the device.** *Corrected 2026-12-04* (the second review's N1): this line first said a
  stale link empties the series' kept frames. The downloader opens the device's cache before it dials, so that a reopen
  asks nothing kept (`cache-plan.md` §11.6 item 3), under the link's identity and in a directory named by the session
  URL (`cacheOf`, `cache.js` `seriesDir`). A link older than a re-ingest at the same URL has another identity, so the
  series' directory is emptied before the check refuses it, and the next open from the list fetches every frame again.
  Opening the cache after the check would put the dial back behind the metadata, the round trip this link saves, so
  that cost is accepted. A link to a stale *port* opens a directory of its own and leaves the series' kept frames
  untouched; the directory is an orphan nothing removes (no eviction), and it holds frames only where another server
  answered at the old port, since the dial's first ask rides it and its decodes are kept before the check refuses. The
  URL is written as the browser spells it (`host`, not `host:443`), so a dialling link and an ordinary link to a
  transport file without `:443` file their frames under one directory. *Corrected 2026-12-05*: this line went on "a
  transport file with a capital in its host still files an ordinary link's apart"; since `7fb8182a8` both links key the
  cache by the parsed URL, so they share it (`cacheOf`, tested in `dial-link.test.mjs`).
* **The URL compared as a URL.** *Corrected 2026-12-04* (the second review's B1): the check first compared the
  link's URL with `wt_url` as text, while the list parses `wt_url` to write the link, so a transport file without
  `:443`, or with a capital in its host, got links the check refused every time. Both are now parsed (`new URL().href`)
  and a `wt_url` that is no URL is refused by name; `dial-link.test.mjs` goes from the list's link to the check for
  each spelling.

## 2. Theory (the study's §2, *derived*)

From the click, on a second visit: page 0→1 R, metadata ‖ transport file 1→2 R, dial 2→4.1–4.5 R, first byte 5.1–5.5 R.
With the dial at the module's start (about 1 R) the first byte comes at about 4.1–4.5 R, the metadata landing at 2 R,
before it: **one round trip saved, on every open whose link carries the fields.** The exact series' fetches ride
beside the dial in both. Frame 0 painted follows the first byte, so it should move by the same R.

## 3. The cell, pre-registered 2026-12-04 10:05 UTC, before any timed run

The study's §5, run as `lab/page-open/list-click.mjs` (this branch):

```bash
BUILD=<ingest/tools.sh build> PYTHON=<interpreter with ingest/requirements.txt> RELAY_CPU=3 RTTS=40,80,160 ROWS=rows.jsonl \
  NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/page-open/list-click.mjs 12
```

* **Fixtures.** One synthetic 12-bit set, 24 frames of 512×512 (made by the script), through the product's ingest as its
  exact series `s1` (HTJ2K) and its AV1 view `s1-q8-g8` (Q 8, groups of 8): a host of two series, one study row. No
  real study, no DBT or ultrasound frame sizes.
* **The host.** The deploy's nginx template, TLS and HTTP/2, `no-cache` on the HTML and JSON; one `series-server
  --root` laid out by `scripts/series-root.sh` with no hash, as the deploy with a supplied certificate. Both planes
  through one `lab/scripts/link_impair.py` per visit, 100 Mbit/s, queue 1 000 packets, at 40, 80 and 160 ms.
* **A visit.** A fresh Chromium profile, the certificate trusted (an NSS store for the page, its key for QUIC); one
  unmeasured open through today's link warms the HTTP cache (the warm profile); then the list is opened, its AV1 view's
  link given the arm's form (**today**: the dialling fields removed; **dialling**: as the list wrote it) and the lab's
  hook, and clicked. The downloader's cache is off in both arms (`opts={"cache":false}`), so frame 0 comes from the wire.
  Two arms, Williams-ordered in each of 12 rounds.
* **Milestones**, ms from the viewer document's navigation start (the click's navigation, within a frame of the click):
  frame 0's last byte at the page (`lastByte`; its first byte is not reported by the hook, and at 100 Mbit/s a view's
  frame of 512×512 lands within a millisecond of it), and frame 0 shown (`shown`).
* **The rule** (`lab/page-open/README.md`'s). Per milestone, the dialling link **saves round trips** when its slope over the three delays
  is lower than today's by 0.5 or more; **a fixed time** when its paired difference at 40 ms has one sign in 80 % of at
  least 8 kept rounds; otherwise it **ties**. The same the other way is a cost.
* **Where the host saturates.** A visit whose relay could not keep time is `VOID` and dropped (`docs/rig-limits.md` §6);
  nothing is claimed for a delay left with fewer than 8 paired rounds. In this 4-core container the 2026-10-19 own-host
  runs voided 39 to 45 of 72 visits (`lab/page-open/README.md` §The page without the transport file).
* **The mutant.** `MUTANT=1` serves a `viewer.js` whose dialling link awaits the metadata before its dial: it must tie
  today's arm, or the saving is the harness's.
* **Before any round** the script opens a dialling link with `n` one too many and requires the page to refuse it by
  name with nothing drawn (killed when `checkDial` is disabled).
* **What is not claimed**: a phone, a lossy link, a cold profile, the downloader's cache on (frames from disk: there the
  metadata wait is still on today's path, not timed), a CA-issued chain, a list of thousands.

## 4. Results

**Run 1, 2026-12-04 10:03–10:09 UTC, `341ce3e49`**, a 4-core cloud container, nothing else running, 12 rounds as
registered. 19 of 72 visits `VOID`, 0 failed; **6, 6 and 7 rounds paired at 40, 80 and 160 ms: under 8, so the rule
claims nothing.** *Measured*, outside the rule: frame 0's last byte, slope 6.10 round trips today and 5.07 with the
dialling link, **1.03 fewer**; the dialling link earlier in every one of the 19 paired rounds (medians 48, 95 and
171 ms at 40, 80 and 160 ms). **A defect of the harness:** its `shown` column read the page's first *exact* picture
stamp, which an AV1 view never sets, so it fell back to the dial's own start: what it shows is that the dial left
1.03 round trips sooner (slopes 1.96 and 0.93), not when frame 0 was painted. Rows:
[`../../../lab/page-open/rows/list-click-1204-run1.jsonl`](../../../lab/page-open/rows/list-click-1204-run1.jsonl).

**Run 2, registered here after run 1 and before it ran.** The same cell, with frame 0's paint read from the view's
ledger (`painted`, now sent by `lab/viewer/levers.js`) as `shown`, and **20 rounds** so that about 8 or more stay
paired at each delay at run 1's void rate; same rule, same thresholds. Then `MUTANT=1`, 12 rounds, which must tie.

**Run 2, 2026-12-04 10:10–10:22 UTC, `81bf3ba61`** (this cell's harness with the paint read), the same container,
nothing else running. 19 of 120 visits `VOID`, 0 failed; **16, 10 and 16 rounds paired** at 40, 80 and 160 ms, so the
rule applies at each delay. *Measured*:

| milestone, ms from the click's navigation | slope today | slope dialling | today − dialling, median at 40 / 80 / 160 ms | dialling earlier |
| --- | --- | --- | --- | --- |
| frame 0's last byte at the page | 6.26 rt | 5.29 rt | 50.3 / 99.2 / 165.2 | 42 of 42 paired rounds |
| frame 0 painted | 6.22 rt | 5.32 rt | 48.4 / 98.9 / 169.9 | 42 of 42 paired rounds |

**The mutant, 10:22–10:30 UTC** (`MUTANT=1`, 12 rounds; 8 of 72 `VOID`, 10, 8 and 11 paired): the dialling link that
awaits the metadata before its dial **ties** today's open, slopes 6.21 against 6.20 to the last byte and 6.15 against
5.98 to the paint, the paired sign under 80 % at 40 ms (7 and 6 of 10). The saving is the early dial's, not the
harness's. Rows: [`run 2`](../../../lab/page-open/rows/list-click-1204-run2.jsonl),
[`mutant`](../../../lab/page-open/rows/list-click-1204-mutant.jsonl).

**Verdict, by the rule: the dialling link saves round trips** — 0.97 to frame 0's last byte and 0.90 to its paint
(threshold 0.5), and a fixed time at 40 ms (one sign in 16 of 16 rounds). Theory said one (§2). So it is on wherever the
list knows its host's trusted port. **Scope**: headless Chromium in a 4-core cloud container, the relay on its own
core; one synthetic study, 24 frames of 512×512 at Q 8 in groups of 8; the deploy's nginx, TLS and HTTP/2, a certificate
trusted by key; 100 Mbit/s with no loss at 40–160 ms; a warm HTTP cache and the downloader's cache off. Not measured: a
phone, a lossy or slow link, a cold first visit, frames from the device's cache, a CA-issued chain, real DBT frame sizes.


**The metadata lands later on the dialling link** (the review's N2, from run 2's rows): paired medians −15.4, −11.6 and
−11.0 ms at 40, 80 and 160 ms. This is a fixed cost, about the time the page's thread takes to start the downloader
before it awaits the metadata. Here it is smaller than the round trip saved; on a phone's slower thread it could be
larger (*not measured*).

**The port's check, 2026-12-04, not timed.** The fix of B1 (§1, *Stale*) makes the dialling link fetch the series'
transport file again, beside the metadata as `head.js` does on today's link, and the check waits for both. The cell is
not run again: the dial still leaves before either lands. Theory says the file, about 100 B on the same HTTP/2
connection, sent at the same moment, lands with the metadata or before it (*theory*, not timed). Leaving the file out
saved a request, not a round trip (the review's N3), so these numbers stand. A rerun of `list-click.mjs` would settle
it; it is owed if the review asks for it.
